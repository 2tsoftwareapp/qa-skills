# /// script
# requires-python = ">=3.9"
# dependencies = ["psycopg[binary]>=3.1", "pymysql[rsa]>=1.1", "openpyxl>=3.1", "python-docx>=1.1", "fpdf2>=2.7"]
# ///
"""Run one read-only query and print the rows as JSON, or save them as csv, tsv, json, md, xlsx or docx.

PostgreSQL, MySQL, MariaDB and SQLite run with "uv run". SQL Server and Oracle need their driver:
"uv run --with pymssql" or "uv run --with oracledb". MongoDB: "uv run --with pymongo", with a JSON query.
"""
import argparse
import json
import os
import re
import sys
from urllib.parse import unquote, urlsplit

from write_table import check_drop, redact, write

VERSION = "2.10.0"
READ_WORDS = ("select", "with", "show", "explain", "describe")


def first_word(sql):
    rest = sql.lstrip()
    while rest.startswith(("--", "/*")):
        if rest.startswith("--"):
            rest = rest.partition("\n")[2].lstrip()
        else:
            rest = rest.partition("*/")[2].lstrip()
    return rest.split(None, 1)[0].lower().rstrip("(") if rest else ""


LITERALS = re.compile(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"|\[(?:[^\]]|\]\])*\]|--[^\n]*|/\*.*?\*/", re.S)
WRITE_WORDS = re.compile(
    r"\b(insert|update|delete|merge|upsert|drop|alter|create|truncate|rename|grant|revoke|deny|exec|execute|call|into|"
    r"begin|commit|rollback|declare|shutdown|backup|restore|use|kill|dbcc|lock|openrowset|opendatasource|openquery)\b",
    re.I)


def check_read_only(sql):
    """Guard for SQL Server and Oracle. T-SQL runs a second statement without any ";" between them."""
    if re.search(r"\bn?q'", sql, re.I):
        raise ValueError("q'...' literals are not allowed")
    code = LITERALS.sub(" ", sql).strip().rstrip(";")
    word = WRITE_WORDS.search(code)
    if ";" in code or word or "'" in code or '"' in code or "/*" in code:
        raise ValueError("only one read statement is allowed" + (f", found '{word.group(1)}'" if word else ""))


def driver(name):
    try:
        return __import__(name)
    except ImportError:
        raise ValueError(f"driver missing: run with uv run --with {name}") from None


def login(url):
    u = urlsplit(url)
    return u.hostname, u.port, unquote(u.username or ""), unquote(u.password or ""), u.path.lstrip("/")


FORBIDDEN_MONGO = {"$out", "$merge", "$where", "$function", "$accumulator"}


def check_mongo(node):
    """These operators write data or run code on the server, at any depth."""
    if isinstance(node, dict):
        bad = FORBIDDEN_MONGO & set(node)
        if bad:
            raise ValueError(f"{sorted(bad)[0]} is not allowed: read queries only")
        node = list(node.values())
    if isinstance(node, list):
        for item in node:
            check_mongo(item)


def mongo(url, text, limit):
    """{"collection": name, "find": filter, "projection", "sort"} or {"collection": name, "aggregate": [stages]}."""
    # json_util turns {"$oid": "..."} and {"$date": "..."} into the types MongoDB stores.
    driver("pymongo")
    from bson import json_util

    query = json_util.loads(text)
    extra = set(query) - {"collection", "find", "projection", "sort", "aggregate"}
    if extra or not query.get("collection") or ("find" in query) == ("aggregate" in query):
        raise ValueError("give collection and either find or aggregate")
    check_mongo(query)
    if not urlsplit(url).path.strip("/"):
        raise ValueError("add the database name to the URL: mongodb+srv://user:pass@host/<database>")
    client = driver("pymongo").MongoClient(url, serverSelectionTimeoutMS=10000)
    try:
        collection = client.get_default_database()[query["collection"]]
        if "aggregate" in query:
            cursor = collection.aggregate([*query["aggregate"], {"$limit": limit + 1}])
        else:
            cursor = collection.find(query["find"], query.get("projection"), limit=limit + 1,
                                     sort=list(query["sort"].items()) if query.get("sort") else None)
        documents = list(cursor)
    finally:
        client.close()
    names = list(dict.fromkeys(k for d in documents for k in d))
    rows = [{n: d.get(n) for n in names} for d in documents[:limit]]
    return {"columns": names, "rows": rows, "truncated": len(documents) > limit}


def run(url, sql, params, limit):
    scheme = url.split(":", 1)[0].split("+")[0]
    if scheme in ("postgres", "postgresql"):
        import psycopg

        with psycopg.connect("postgresql:" + url.split(":", 1)[1]) as conn:
            conn.read_only = True
            cur = conn.cursor()
            # A prepared statement cannot contain a second command such as "; COMMIT".
            cur.execute(sql, params or None, prepare=True)
            return fetch(cur, limit)
    if scheme in ("mysql", "mariadb"):
        import pymysql

        u = urlsplit(url)
        conn = pymysql.connect(host=u.hostname, port=u.port or 3306, user=unquote(u.username or ""),
                               password=unquote(u.password or ""), database=u.path.lstrip("/"))
        try:
            cur = conn.cursor()
            cur.execute("SET SESSION TRANSACTION READ ONLY")
            cur.execute(sql, params or None)
            return fetch(cur, limit)
        finally:
            conn.close()
    if scheme == "sqlite":
        import sqlite3
        from pathlib import Path

        path = Path(url.split("sqlite:///", 1)[1]).resolve()
        conn = sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)
        try:
            return fetch(conn.execute(sql, params), limit)
        finally:
            conn.close()
    if scheme in ("mssql", "sqlserver"):
        check_read_only(sql)
        host, port, user, password, database = login(url)
        conn = driver("pymssql").connect(server=host, port=str(port or 1433), user=user, password=password,
                                         database=database, autocommit=False)
        try:
            cur = conn.cursor()
            cur.execute(sql, tuple(params) if params else None)
            return fetch(cur, limit)
        finally:
            conn.rollback()
            conn.close()
    if scheme == "oracle":
        check_read_only(sql)
        host, port, user, password, service = login(url)
        conn = driver("oracledb").connect(user=user, password=password, dsn=f"{host}:{port or 1521}/{service}")
        try:
            cur = conn.cursor()
            cur.execute("SET TRANSACTION READ ONLY")
            cur.execute(sql.strip().rstrip(";"), params)
            return fetch(cur, limit)
        finally:
            conn.rollback()
            conn.close()
    raise ValueError("unsupported database URL scheme; use postgresql, mysql, mariadb, sqlite, mssql or oracle")


def fetch(cur, limit):
    names = [c[0] for c in cur.description or []]
    if len(set(names)) != len(names):
        raise ValueError(f"duplicate column names {names}: give them aliases")
    rows = cur.fetchmany(limit + 1)
    return {"columns": names, "rows": [dict(zip(names, r)) for r in rows[:limit]], "truncated": len(rows) > limit}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("sql", nargs="?")
    ap.add_argument("--file")
    ap.add_argument("--url-env", required=True)
    ap.add_argument("--params", default="[]", help="JSON array")
    ap.add_argument("--limit", type=int, default=100)
    ap.add_argument("--out", help="save the rows as csv, tsv, json, md, xlsx or docx")
    ap.add_argument("--drop", action="append", default=[], metavar="COLUMN", help="leave this column out of --out")
    ap.add_argument("--no-mask", action="store_true", help="keep secrets and personal data in --out")
    a = ap.parse_args()
    try:
        if bool(a.sql) == bool(a.file):
            raise ValueError("give SQL or --file, not both")
        if a.file:
            with open(a.file, encoding="utf-8") as f:
                sql = f.read()
        else:
            sql = a.sql
        url = os.environ.get(a.url_env)
        if not url:
            raise ValueError("environment variable %s is not set" % a.url_env)
        if url.startswith(("mongodb:", "mongodb+srv:")):
            result = mongo(url, sql, a.limit)
        elif first_word(sql) not in READ_WORDS:
            raise ValueError("only read queries are allowed: " + ", ".join(READ_WORDS))
        else:
            result = run(url, sql, json.loads(a.params), a.limit)
        if a.out:
            header = result["columns"]
            check_drop(a.drop, [header])
            header, rows, hidden = redact(header, [[r[h] for h in header] for r in result["rows"]], a.drop,
                                          not a.no_mask)
            write(a.out, header, rows, "Query result")
            result = {"saved": a.out, "rows": len(rows), "masked": hidden, "truncated": result["truncated"]}
        print(json.dumps(result, default=str, ensure_ascii=False))
    except Exception as e:  # CLI boundary: report as JSON, without the connection URL
        msg = str(e)
        url = os.environ.get(a.url_env)
        if url:
            msg = msg.replace(url, "<url>")
        print(json.dumps({"error": type(e).__name__ + ": " + msg}))
        sys.exit(1)


if __name__ == "__main__":
    main()
