# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1", "pypdf>=4"]
# ///
"""Read txt, md, json, csv, tsv, xlsx, docx or pdf and print the text and tables as Markdown or JSON.

Excel files also report sheets, hidden rows and columns, merged cells, comments, links, lists and formulas.
"""
import argparse
import csv
import io
import json
import re
import sys
from pathlib import Path

VERSION = "2.4.0"


class ReadError(Exception):
    pass


def decode(path, encoding=None):
    data = path.read_bytes()
    if not encoding:
        encoding = "utf-16" if data[:2] in (b"\xff\xfe", b"\xfe\xff") else "utf-8-sig"
    try:
        return data.decode(encoding)
    except (UnicodeDecodeError, LookupError) as e:
        raise ReadError(f"{path}: not {encoding} text, pass --encoding (for example cp932 or cp1258)") from e


def table(name, rows, filled=(), **meta):
    """filled: [row, column] of cells that only repeat a merged cell."""
    return {"name": name, "rows": rows, "meta": {k: v for k, v in meta.items() if v}, "filled": list(filled)}


def cell_text(value):
    if value is None:
        return ""
    if isinstance(value, (dict, list)):
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, float) and value.is_integer():
        return str(int(value))
    return str(value)


def markdown_tables(text):
    tables, block = [], []
    for line in [*text.splitlines(), ""]:
        if line.lstrip().startswith("|"):
            cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
            if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                block.append(cells)
        elif block:
            tables.append(table(f"table {len(tables) + 1}", block))
            block = []
    return tables


def read_json(text, path):
    try:
        lines = [x for x in text.splitlines() if x.strip()]
        data = [json.loads(x) for x in lines] if path.suffix.lower() == ".jsonl" else json.loads(text)
    except ValueError as e:
        raise ReadError(f"{path}: invalid JSON ({e})") from e
    if isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
        header = list(dict.fromkeys(k for x in data for k in x))
        return "", [table("json", [header] + [[cell_text(x.get(k)) for k in header] for x in data])]
    return json.dumps(data, indent=2, ensure_ascii=False), []


def read_delimited(text, path):
    delimiter = "\t"
    if path.suffix.lower() == ".csv":
        first = text.split("\n", 1)[0]
        delimiter = max(",;\t", key=first.count) if any(c in first for c in ",;\t") else ","
    return "", [table(path.stem, list(csv.reader(io.StringIO(text, newline=""), delimiter=delimiter)))]


def read_xlsx(path, only=None):
    from openpyxl import load_workbook

    formulas, values = load_workbook(path), load_workbook(path, data_only=True)
    if only and only not in formulas.sheetnames:
        raise ReadError(f"no sheet '{only}'; sheets: {', '.join(formulas.sheetnames)}")
    tables = []
    for sheet in formulas.worksheets:
        if only and sheet.title != only:
            continue
        cached = values[sheet.title]
        grid, comments, links, written = [], {}, {}, {}
        for row in sheet.iter_rows():
            line = []
            for cell in row:
                value = cached[cell.coordinate].value
                if cell.data_type == "f":
                    written[cell.coordinate] = str(cell.value)
                    value = cell.value if value is None else value
                line.append(cell_text(value))
                if cell.comment:
                    comments[cell.coordinate] = cell.comment.text
                if cell.hyperlink:
                    links[cell.coordinate] = cell.hyperlink.target or cell.hyperlink.location
            grid.append(line)
        filled = []
        for area in sheet.merged_cells.ranges:
            top, left = area.min_row - 1, area.min_col - 1
            for r in range(top, area.max_row):
                for c in range(left, area.max_col):
                    if (r, c) != (top, left):
                        grid[r][c] = grid[top][left]
                        filled.append([r, c])
        while grid and not any(grid[-1]):
            grid.pop()
        tables.append(table(
            sheet.title, grid, filled,
            state=None if sheet.sheet_state == "visible" else sheet.sheet_state,
            merged=[str(a) for a in sheet.merged_cells.ranges],
            hidden_rows=[i for i, d in sheet.row_dimensions.items() if d.hidden],
            hidden_columns=[k for k, d in sheet.column_dimensions.items() if d.hidden],
            comments=comments, links=links, formulas=written,
            lists={str(v.sqref): v.formula1 for v in sheet.data_validations.dataValidation if v.type == "list"}))
    return "", tables


def read_docx(path):
    from docx import Document
    from docx.table import Table

    text, tables = [], []
    document = Document(str(path))
    for block in document.iter_inner_content():
        if isinstance(block, Table):
            rows, filled, seen = [], [], set()
            for r, row in enumerate(block.rows):
                cells = row.cells
                filled += [[r, c] for c, cell in enumerate(cells) if cell._tc in seen or seen.add(cell._tc)]
                rows.append([c.text.strip() for c in cells])
            tables.append(table(f"table {len(tables) + 1}", rows, filled))
            text.append(f"[table {len(tables)}]")
        elif block.text.strip():
            level = re.match(r"Heading (\d)", block.style.name or "")
            text.append(("#" * int(level.group(1)) + " " if level else "") + block.text.strip())
    return "\n\n".join(text), tables


def read_pdf(path):
    from pypdf import PdfReader

    pages = [(p.extract_text() or "").strip() for p in PdfReader(str(path)).pages]
    if not any(pages):
        raise ReadError(f"{path}: no text in this PDF (scanned images); run OCR or ask for the source file")
    return "\n\n".join(f"## Page {i}\n\n{t}" for i, t in enumerate(pages, 1)), []


def read(path, sheet=None, encoding=None):
    """{"format", "text", "tables": [{"name", "rows", "meta"}]} of one file."""
    path = Path(path)
    kind = path.suffix.lower().lstrip(".")
    if kind in ("doc", "xls", "ppt"):
        raise ReadError(f"{path}: old Office format, save it as docx or xlsx first")
    if not path.is_file():
        raise ReadError(f"{path}: no such file")
    try:
        if kind in ("xlsx", "xlsm"):
            text, tables = read_xlsx(path, sheet)
        elif kind == "docx":
            text, tables = read_docx(path)
        elif kind == "pdf":
            text, tables = read_pdf(path)
        else:
            content = decode(path, encoding)
            if "\x00" in content:
                raise ReadError(f"{path}: binary file, not supported")
            if kind in ("json", "jsonl"):
                text, tables = read_json(content, path)
            elif kind in ("csv", "tsv"):
                text, tables = read_delimited(content, path)
            else:
                text, tables = content, markdown_tables(content) if kind == "md" else []
    except ImportError as e:
        raise ReadError(f"{kind} needs a library: run this script with uv run") from e
    except ReadError:
        raise
    except Exception as e:  # damaged files raise many library-specific errors
        raise ReadError(f"{path}: cannot read ({type(e).__name__}: {e})") from e
    return {"format": kind, "text": text, "tables": tables}


def to_markdown(result):
    parts = [result["text"]] if result["text"] else []
    if result["format"] == "md":
        return result["text"]
    for t in result["tables"]:
        parts.append(f"## {t['name']}")
        width = max((len(r) for r in t["rows"]), default=0)
        for i, row in enumerate(t["rows"]):
            cells = [c.replace("|", "\\|").replace("\r", "").replace("\n", "<br>") for c in row]
            parts.append("| " + " | ".join(cells + [""] * (width - len(cells))) + " |")
            if not i:
                parts.append("|" + "---|" * width)
        if t["meta"]:
            parts.append("Meta: " + json.dumps(t["meta"], ensure_ascii=False, default=str))
    return "\n".join(parts)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true", help="print JSON instead of Markdown")
    ap.add_argument("--sheet", help="only this Excel sheet")
    ap.add_argument("--encoding")
    a = ap.parse_args()
    try:
        result = read(a.file, a.sheet, a.encoding)
    except (ReadError, OSError) as e:
        sys.exit(str(e))
    print(json.dumps(result, ensure_ascii=False, indent=2) if a.json else to_markdown(result))


if __name__ == "__main__":
    main()
