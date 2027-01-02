# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1", "fpdf2>=2.7", "pdfplumber>=0.11", "xlrd>=2"]
# ///
"""Export test case tables to csv, tsv, json, md (plain Python), xlsx, docx or pdf (run with uv)."""
import argparse
import sys
import zipfile
from pathlib import Path

from import_testcases import ALIASES, find_header, normal, one_column


VERSION = "2.10.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from read_document import ReadError, read
    from testcase_table import rows
    from write_table import check_drop, redact, safe, write
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")


def load(sources, drop=(), masked=False):
    cases = [c for s in sources for c in rows(s)]
    if not cases:
        raise ValueError("no test case rows found")
    header = list(dict.fromkeys(name for c in cases for name in c))
    check_drop(drop, [header])
    values = [[c.get(h, "").replace("<br>", "\n") for h in header] for c in cases]
    header, values, _ = redact(header, values, drop, masked)
    return header, [dict(zip(header, row)) for row in values]


def export(sources, target, drop=(), masked=False):
    header, cases = load(sources, drop, masked)
    write(target, header, [[c[h] for h in header] for c in cases], "Test cases")
    return len(cases)


def fill_template(sources, template, target, sheet_name=None, mapping=None, drop=(), masked=False):
    """Write the cases into a copy of the team's workbook, under its own header. Returns notes."""
    from copy import copy

    from openpyxl import load_workbook

    template, target = Path(template), Path(target)
    if target.resolve() == template.resolve():
        raise ValueError("the output must not replace the template")
    if target.suffix.lower() != template.suffix.lower() or target.suffix.lower() not in (".xlsx", ".xlsm"):
        raise ValueError("template and output must both be .xlsx or both .xlsm")
    header, cases = load(sources, drop, masked)
    known = {alias: field for field, aliases in ALIASES.items() for alias in aliases}
    known.update(mapping or {})
    for table in read(template, sheet_name)["tables"]:
        found = find_header(table, known)
        if found:
            break
    else:
        raise ValueError("no header with Steps or Expected result in the template; name columns with --map")
    _, end, fields, names = found
    for field in ("ID", "Priority", "Layer", "Status"):
        one_column(field, fields, names, [])
    by_name = {normal(h): h for h in header}
    columns = {i: fields[i] if fields[i] in header else by_name.get(normal(name)) for i, name in enumerate(names)}

    book = load_workbook(template, keep_vba=target.suffix.lower() == ".xlsm")
    sheet = book[table["name"]]
    first = end + 1
    # The body is the sample rows under the header. Text or a formula after an empty row is a footer: keep it.
    last, footer = first - 1, None
    for number in range(first, sheet.max_row + 1):
        if not any(sheet.cell(number, c + 1).value not in (None, "") for c in columns):
            below = [r for r in range(number + 1, sheet.max_row + 1) if any(c.value not in (None, "") for c in sheet[r])]
            footer = below[0] if below else None
            break
        last = number
    if footer and first + len(cases) > footer - 1:
        raise ValueError(f"{len(cases)} cases do not fit above row {footer} of the template: add empty rows before it")
    for area in [a for a in sheet.merged_cells.ranges if a.max_row >= first and (not footer or a.min_row < footer)]:
        sheet.unmerge_cells(str(area))
    styles = [copy(cell._style) for cell in sheet[first]]
    for offset in range(max(len(cases), last - first + 1)):
        for column, name in columns.items():
            cell = sheet.cell(first + offset, column + 1)
            if name:
                cell.value = safe(cases[offset][name]) if offset < len(cases) else None
            if offset < len(cases) and column < len(styles):
                cell._style = copy(styles[column])
    target.parent.mkdir(parents=True, exist_ok=True)
    book.save(target)
    used = {name for name in columns.values() if name}
    with zipfile.ZipFile(template) as parts:
        drawn = any(n.startswith(("xl/drawings/", "xl/media/")) and not n.endswith(".vml") for n in parts.namelist())
    notes = ["the template has drawings or images: check them, shapes and text boxes are not kept"] if drawn else []
    return notes + [f"template column left as it was: {names[i]}" for i, name in columns.items() if names[i] and not name] + [
        f"not in the template: {name}" for name in header if name not in used]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    ap.add_argument("--template", help="team workbook (.xlsx, .xlsm) to fill")
    ap.add_argument("--sheet", help="sheet of the template")
    ap.add_argument("--map", action="append", default=[], metavar="COLUMN=FIELD")
    ap.add_argument("--mask", action="store_true", help="hide passwords, tokens, emails, phones and cards")
    ap.add_argument("--drop", action="append", default=[], metavar="COLUMN", help="leave this column out")
    a = ap.parse_args()
    try:
        if a.template:
            mapping = {normal(k): v for k, _, v in (m.partition("=") for m in a.map)}
            notes = fill_template(a.files, a.template, a.out, a.sheet, mapping, a.drop, a.mask)
            print("\n".join([f"template filled -> {a.out}", *notes]))
        else:
            print(f"{export(a.files, a.out, a.drop, a.mask)} cases -> {a.out}")
    except (ValueError, OSError, ReadError) as e:
        sys.exit(str(e))
    except ImportError:
        sys.exit("xlsx, docx and pdf need libraries: run this script with uv run")


if __name__ == "__main__":
    main()
