"""Write one table as csv, tsv, json, md, xlsx or docx. Shared by the export and query scripts."""
import csv
import json
from pathlib import Path

VERSION = "2.4.0"
FORMATS = (".csv", ".tsv", ".json", ".md", ".xlsx", ".docx")


def plain(value):
    """Database values such as UUID, datetime with time zone or JSON become text."""
    if value is None or isinstance(value, (str, int, float)):
        return value
    return json.dumps(value, ensure_ascii=False, default=str) if isinstance(value, (dict, list)) else str(value)


def safe(value):
    value = plain(value)
    # A leading =, +, - or @ would be run as a formula by spreadsheet programs.
    return "'" + value if isinstance(value, str) and value.startswith(("=", "+", "-", "@")) else value


def text(value):
    return "" if value is None else str(plain(value))


def write(target, header, rows, title="Data"):
    target = Path(target)
    kind = target.suffix.lower()
    if kind not in FORMATS:
        raise ValueError("output must end with " + ", ".join(FORMATS))
    target.parent.mkdir(parents=True, exist_ok=True)
    if kind in (".csv", ".tsv"):
        # utf-8-sig so that Excel shows Vietnamese text correctly.
        with target.open("w", encoding="utf-8-sig", newline="") as f:
            writer = csv.writer(f, delimiter="\t" if kind == ".tsv" else ",")
            writer.writerows([safe(v) for v in row] for row in [header, *rows])
    elif kind == ".json":
        data = [dict(zip(header, row)) for row in rows]
        target.write_text(json.dumps(data, ensure_ascii=False, indent=2, default=str), encoding="utf-8")
    elif kind == ".md":
        lines = ["| " + " | ".join(text(v).replace("|", "\\|").replace("\n", "<br>") for v in row) + " |"
                 for row in [header, *rows]]
        lines.insert(1, "|" + "---|" * len(header))
        target.write_text(f"# {title}\n\n" + "\n".join(lines) + "\n", encoding="utf-8")
    elif kind == ".xlsx":
        write_xlsx(target, header, rows, title)
    else:
        write_docx(target, header, rows, title)


def write_xlsx(target, header, rows, title):
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter

    book = Workbook()
    sheet = book.active
    sheet.title = title[:31]
    for row in [header, *rows]:
        sheet.append([safe(v) for v in row])
    for i, name in enumerate(header, 1):
        longest = max(len(text(row[i - 1])) for row in [header, *rows])
        sheet.column_dimensions[get_column_letter(i)].width = max(len(name) + 2, min(longest + 2, 45))
    for row in sheet.iter_rows():
        for cell in row:
            cell.alignment = Alignment(wrap_text=True, vertical="top")
            cell.font = Font(bold=cell.row == 1)
    sheet.freeze_panes = "B2"
    book.save(target)


def write_docx(target, header, rows, title):
    from docx import Document
    from docx.enum.section import WD_ORIENT

    document = Document()
    page = document.sections[0]
    page.orientation = WD_ORIENT.LANDSCAPE
    page.page_width, page.page_height = page.page_height, page.page_width
    document.add_heading(title, 1)
    grid = document.add_table(rows=0, cols=len(header))
    grid.style = "Table Grid"
    for row in [header, *rows]:
        for cell, value in zip(grid.add_row().cells, row):
            cell.text = text(value)
    document.save(str(target))
