# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1", "fpdf2>=2.7"]
# ///
"""Convert the tables of a Markdown, JSON, CSV or TSV file to xlsx, docx or pdf (uv run), or csv, tsv, json, md."""
import argparse
import csv
import json
import re
import sys
from pathlib import Path

from masking import mask
from write_table import FORMATS, check_drop, redact, write, write_sheets

VERSION = "2.10.0"


def markdown_tables(source, name):
    """(title, header, rows) of every pipe table. The title is the heading above it."""
    tables, block, title, fenced = [], [], name, False
    for line in [*source.splitlines(), ""]:
        line = line.strip()
        if line.startswith(("```", "~~~")):
            fenced = not fenced
        if line.startswith("|") and not fenced:
            block.append([c.strip().replace("\\|", "|").replace("<br>", "\n")
                          for c in re.split(r"(?<!\\)\|", line.removesuffix("|"))[1:]])
            continue
        # The second line of a table is its |---| separator.
        if len(block) > 1 and all(re.fullmatch(r":?-+:?", c) for c in block[1]):
            header, rows = block[0], block[2:]
            if any(len(row) > len(header) for row in rows):
                raise ValueError(f"table '{title}': a row has too many cells, write | inside a cell as \\|")
            tables.append((title, header, [row + [""] * (len(header) - len(row)) for row in rows]))
        block = []
        if line.startswith("#") and not fenced:
            title = line.lstrip("#").strip() or name
    return tables


def json_tables(source, name):
    """A list of objects or of lists (first one is the header), also as the only list inside an object."""
    data = json.loads(source)
    if isinstance(data, dict):
        lists = [v for v in data.values() if isinstance(v, list)]
        data = lists[0] if len(lists) == 1 else [data]
    if data and isinstance(data, list) and all(isinstance(row, dict) for row in data):
        header = list(dict.fromkeys(key for row in data for key in row))
        return [(name, header, [[row.get(key, "") for key in header] for row in data])]
    if data and isinstance(data, list) and all(isinstance(row, list) for row in data):
        width = max(len(row) for row in data)
        header, *rows = [row + [""] * (width - len(row)) for row in data]
        return [(name, header, rows)]
    raise ValueError("JSON must hold a list of objects or a list of rows")


def tables_of(path):
    path = Path(path)
    kind = path.suffix.lower()
    if kind not in (".md", ".json", ".csv", ".tsv"):
        raise ValueError("input must end with .md, .json, .csv or .tsv")
    source = path.read_text(encoding="utf-8-sig")
    if kind == ".md":
        tables = markdown_tables(source, path.stem)
    elif kind == ".json":
        tables = json_tables(source, path.stem)
    else:
        data = list(csv.reader(source.splitlines(keepends=True), delimiter="\t" if kind == ".tsv" else ","))
        width = max(map(len, data), default=0)
        data = [row + [""] * (width - len(row)) for row in data]
        tables = [(path.stem, data[0], data[1:])] if data else []
    if not tables:
        raise ValueError(f"{path}: no table found")
    return tables


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("file")
    ap.add_argument("--out", required=True)
    ap.add_argument("--table", type=int, help="number of the table to take, from 1")
    ap.add_argument("--drop", action="append", default=[], metavar="COLUMN", help="leave this column out")
    ap.add_argument("--no-mask", action="store_true", help="keep passwords, tokens, emails, phones and cards")
    a = ap.parse_args()
    try:
        tables = tables_of(a.file)
        if a.table is not None:
            if not 1 <= a.table <= len(tables):
                raise ValueError(f"--table must be 1 to {len(tables)}")
            tables = [tables[a.table - 1]]
        check_drop(a.drop, [t[1] for t in tables])
        hidden, safe_tables = 0, []
        for title, header, rows in tables:
            header, rows, count = redact(header, rows, a.drop, not a.no_mask)
            hidden += count
            safe_tables.append((title if a.no_mask else mask(title), header, rows))
        tables = safe_tables
        kind = Path(a.out).suffix.lower()
        if kind == ".xlsx":
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            write_sheets(a.out, tables)
        elif kind in FORMATS and len(tables) > 1:
            names = ", ".join(f"{i} {t[0]}" for i, t in enumerate(tables, 1))
            raise ValueError(f"only .xlsx holds several tables, choose one with --table: {names}")
        else:
            title, header, rows = tables[0]
            write(a.out, header, rows, title)
        print(f"{len(tables)} table(s), {sum(len(t[2]) for t in tables)} rows, {hidden} values masked -> {a.out}")
    except (ValueError, OSError, csv.Error) as e:
        sys.exit(str(e))
    except ImportError:
        sys.exit("xlsx, docx and pdf need libraries: run this script with uv run")


if __name__ == "__main__":
    main()
