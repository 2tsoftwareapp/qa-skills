"""Write one table as csv, tsv, json, md, xlsx or docx. Shared by the export, query and convert scripts."""
import csv
import json
import os
import re
from pathlib import Path

from masking import mask

VERSION = "2.11.0"
FORMATS = (".csv", ".tsv", ".json", ".md", ".xlsx", ".docx", ".pdf")
# PDF needs a font file with the letters of the text. QA_PDF_FONT overrides the search.
FONTS = ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
         "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf", "C:/Windows/Fonts/arial.ttf",
         "/System/Library/Fonts/Supplemental/Arial Unicode.ttf")
# TrueType first: text in the CFF outlines of Noto CJK is not extracted by every PDF reader.
FALLBACK_FONTS = ("/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
                  "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc", "C:/Windows/Fonts/msgothic.ttc")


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


# A column with one of these names is hidden whole: a bare value like "hunter2" matches no text pattern.
SECRET_COLUMN = re.compile(r"(password|passwd|pwd|mật khẩu|secret|token|api[_ -]?key|authorization|cookie|"
                           r"session[_ -]?id|cvv|otp|card[_ -]?number|ssn|cccd|cmnd)([_ -]?hash)?$", re.I)


def redact(header, rows, drop=(), masked=True):
    """Remove the columns named in drop and mask sensitive values. Returns (header, rows, cells masked)."""
    unwanted = {name.strip().casefold() for name in drop}
    keep = [i for i, name in enumerate(header) if text(name).strip().casefold() not in unwanted]
    count, result = 0, []
    for row in rows:
        cells = [row[i] for i in keep]
        for j, i in enumerate(keep if masked else []):
            value = text(cells[j])
            hidden = "***" if value and SECRET_COLUMN.search(text(header[i]).strip()) else mask(value)
            if hidden != value:
                cells[j], count = hidden, count + 1
        result.append(cells)
    return [header[i] for i in keep], result, count


def check_drop(drop, headers):
    """A mistyped column name must not leave the column in the file."""
    names = {text(name).strip().casefold() for header in headers for name in header}
    unknown = [name for name in drop if name.strip().casefold() not in names]
    if unknown:
        raise ValueError(f"--drop: no column {', '.join(unknown)}")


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
    elif kind == ".docx":
        write_docx(target, header, rows, title)
    else:
        write_pdf(target, header, rows, title)


def write_xlsx(target, header, rows, title):
    write_sheets(target, [(title, header, rows)])


def write_sheets(target, tables):
    """One sheet per (title, header, rows)."""
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Font
    from openpyxl.utils import get_column_letter

    book = Workbook()
    book.remove(book.active)
    for title, header, rows in tables:
        # Excel sheet names: 31 characters, none of []:*?/\\ and room for openpyxl's duplicate number.
        sheet = book.create_sheet(re.sub(r"[\[\]:*?/\\]", " ", title)[:28])
        for row in [header, *rows]:
            sheet.append([safe(v) for v in row])
        for i, name in enumerate(header, 1):
            longest = max(len(text(row[i - 1])) for row in [header, *rows])
            sheet.column_dimensions[get_column_letter(i)].width = max(len(text(name)) + 2, min(longest + 2, 45))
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


def write_pdf(target, header, rows, title):
    from fontTools.ttLib import TTFont
    from fpdf import FPDF

    chosen = os.environ.get("QA_PDF_FONT")
    font = chosen or next((f for f in FONTS if Path(f).is_file()), None)
    if not font or not Path(font).is_file():
        raise ValueError("no font for PDF: set QA_PDF_FONT to a .ttf file")
    fonts = [font, *[f for f in FALLBACK_FONTS if Path(f).is_file()][:1]]
    data = [[text(v) for v in row] for row in [header, *rows]]
    have = set().union(*(TTFont(f, fontNumber=0).getBestCmap() for f in fonts))
    missing = sorted({c for row in data for cell in [*row, title] for c in cell if c > " " and ord(c) not in have})
    if missing:
        raise ValueError(f"the PDF font has no {''.join(missing[:10])}: set QA_PDF_FONT to a font that has them")
    pdf = FPDF(orientation="landscape", format="A4")
    for i, path in enumerate(fonts):
        pdf.add_font(f"f{i}", "", path)
    pdf.set_fallback_fonts([f"f{i}" for i in range(1, len(fonts))])
    pdf.add_page()
    pdf.set_font("f0", size=13)
    pdf.multi_cell(0, 8, title, new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("f0", size=7)
    widths = [max(6, min(40, max(len(row[i]) for row in data))) for i in range(len(header))]
    # The default heading style asks for a bold font, which may not exist.
    from fpdf.fonts import FontFace

    with pdf.table(col_widths=tuple(widths), text_align="LEFT", line_height=4,
                   headings_style=FontFace(fill_color=(220, 230, 240))) as table:
        for row in data:
            cells = table.row()
            for value in row:
                cells.cell(value)
    pdf.output(str(target))
