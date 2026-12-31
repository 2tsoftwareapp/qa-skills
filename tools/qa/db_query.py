# /// script
# requires-python = ">=3.9"
# dependencies = ["psycopg[binary]>=3.1", "pymysql>=1.1"]
# ///
"""Run one read-only query and print the rows as JSON."""
import argparse
import json
import os
import sys
from urllib.parse import unquote, urlsplit

VERSION = "2.3.1"
READ_WORDS = ("select", "with", "show", "explain", "describe")


def first_word(sql):
    rest = sql.lstrip()
    while rest.startswith(("--", "/*")):
        if rest.startswith("--"):
            rest = rest.partition("\n")[2].lstrip()
        else:
            rest = rest.partition("*/")[2].lstrip()
    return rest.split(None, 1)[0].lower().rstrip("(") if rest else ""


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
    if scheme == "mysql":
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
    raise ValueError("unsupported database URL scheme; use postgresql, mysql or sqlite")


def fetch(cur, limit):
    names = [c[0] for c in cur.description or []]
    rows = cur.fetchmany(limit + 1)
    return {"rows": [dict(zip(names, r)) for r in rows[:limit]], "truncated": len(rows) > limit}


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
    a = ap.parse_args()
    try:
        if bool(a.sql) == bool(a.file):
            raise ValueError("give SQL or --file, not both")
        if a.file:
            with open(a.file, encoding="utf-8") as f:
                sql = f.read()
        else:
            sql = a.sql
        if first_word(sql) not in READ_WORDS:
            raise ValueError("only read queries are allowed: " + ", ".join(READ_WORDS))
        url = os.environ.get(a.url_env)
        if not url:
            raise ValueError("environment variable %s is not set" % a.url_env)
        print(json.dumps(run(url, sql, json.loads(a.params), a.limit), default=str, ensure_ascii=False))
    except Exception as e:  # CLI boundary: report as JSON, without the connection URL
        msg = str(e)
        url = os.environ.get(a.url_env)
        if url:
            msg = msg.replace(url, "<url>")
        print(json.dumps({"error": type(e).__name__ + ": " + msg}))
        sys.exit(1)


if __name__ == "__main__":
    main()
