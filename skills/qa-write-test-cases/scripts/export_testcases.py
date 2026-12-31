# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1"]
# ///
"""Export test case tables to .csv (plain Python) or .xlsx (run with uv)."""
import argparse
import csv
import re
import sys
from pathlib import Path


VERSION = "2.2.0"


def rows(path):
    """Test case rows of the Markdown tables, keyed by column header."""
    header = None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("|"):
            header = None
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if cells and cells[0] == "ID":
            header = cells
        elif header and cells and cells[0].startswith("TC-"):
            yield dict(zip(header, cells + [""] * len(header)))


def safe(value):
    # A leading =, +, - or @ would be run as a formula by spreadsheet programs.
    return "'" + value if value.startswith(("=", "+", "-", "@")) else value


def export(sources, target):
    cases = [c for s in sources for c in rows(s)]
    if not cases:
        raise ValueError("no test case rows found")
    header = list(cases[0])
    table = [header] + [[safe(c.get(h, "").replace("<br>", "\n")) for h in header] for c in cases]
    target = Path(target)
    if target.suffix == ".csv":
        # utf-8-sig so that Excel shows Vietnamese text correctly.
        with target.open("w", encoding="utf-8-sig", newline="") as f:
            csv.writer(f).writerows(table)
    elif target.suffix == ".xlsx":
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font

        book = Workbook()
        sheet = book.active
        sheet.title = "Test cases"
        for row in table:
            sheet.append(row)
        for cell in sheet[1]:
            cell.font = Font(bold=True)
        for i, width in enumerate([18, 40, 10, 8, 30, 45, 45, 14][: len(header)]):
            sheet.column_dimensions[chr(65 + i)].width = width
        for row in sheet.iter_rows():
            for cell in row:
                cell.alignment = Alignment(wrap_text=True, vertical="top")
        sheet.freeze_panes = "B2"
        book.save(target)
    else:
        raise ValueError("output must end with .csv or .xlsx")
    return len(cases)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        print(f"{export(a.files, a.out)} cases -> {a.out}")
    except (ValueError, OSError) as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
