#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1", "pdfplumber>=0.11", "xlrd>=2"]
# ///
"""Turn a test case table (xlsx, csv, tsv, json, md, docx) into testcases.md."""
import argparse
import re
import sys
from pathlib import Path

VERSION = "2.11.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from read_document import ReadError, read
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")

FIELDS = ["ID", "Title", "Requirement", "Type", "Priority", "Layer", "Preconditions and data", "Steps", "Expected result", "Status"]
ALIASES = {
    "ID": ["id", "tc id", "case id", "test case id", "testcase id", "no", "no.", "mã", "mã tc", "mã test case"],
    "Title": ["title", "summary", "name", "test case name", "test scenario", "description", "tiêu đề", "tên", "mô tả"],
    "Requirement": ["requirement", "requirement id", "req id", "yêu cầu", "mã yêu cầu", "要件"],
    "Type": ["type", "test type", "loại test", "loại kiểm thử", "テスト種別"],
    "Priority": ["priority", "ưu tiên", "độ ưu tiên", "優先度"],
    "Layer": ["layer", "tầng"],
    "Preconditions and data": ["preconditions and data", "precondition", "preconditions", "pre-condition",
                               "test data", "data", "điều kiện", "tiền điều kiện", "dữ liệu", "前提条件"],
    "Steps": ["steps", "step", "test steps", "các bước", "bước thực hiện", "thao tác", "手順"],
    "Expected result": ["expected result", "expected results", "expected", "kết quả mong đợi",
                        "kết quả mong muốn", "期待結果"],
    "Status": ["status", "result", "trạng thái", "kết quả"],
}
VALUES = {
    "Priority": {"cao": "high", "trung bình": "medium", "thấp": "low", "高": "high", "中": "medium", "低": "low"},
    "Status": {"passed": "pass", "ok": "pass", "failed": "fail", "ng": "fail", "untested": "not run"},
}
CASE_ID = re.compile(r"TC-[A-Z0-9]+(-[A-Z0-9]+)*-\d{3}")


def normal(name):
    return " ".join(name.lower().replace("\n", " ").split())


def clean(field, value):
    value = value.strip()
    if value[:2] in ("'=", "'+", "'-", "'@"):
        value = value[1:]
    value = value.replace("\r\n", "\n").replace("\n", "<br>")
    if field == "Status":
        # Lower the state word only: "blocked: Q1" keeps its question ID.
        state, separator, rest = value.partition(":")
        value = VALUES["Status"].get(state.lower(), state.lower()) + separator + rest
    elif field in ("Priority", "Layer"):
        value = VALUES.get(field, {}).get(value.lower(), value.lower())
    return value


MULTI = ("Preconditions and data", "Steps", "Expected result")


def find_header(t, known):
    """(first row, first body row, field of each column, name of each column) of the header, or None.

    A header can take several rows: cells merged downwards, or a group title over sub columns.
    """
    rows, filled = t["rows"], {tuple(x) for x in t.get("filled", [])}

    def alias(cell):
        return known.get(normal(cell))

    def merged_down(number):
        return any((number, c) in filled and cell and cell == rows[number - 1][c] for c, cell in enumerate(rows[number]))

    for start, row in enumerate(rows[:20]):
        fields = {alias(c) for c in row} - {None}
        if not ({"Steps", "Expected result"} & fields and len(fields) >= 2):
            continue
        end = start + 1
        while end < len(rows) and any(rows[end]) and (merged_down(end) or all(alias(c) for c in rows[end] if c)):
            end += 1
        parts = [list(dict.fromkeys(" ".join(rows[r][c].split()) for r in range(start, end) if rows[r][c].strip()))
                 for c in range(len(row))]
        fields = []
        for column in parts:
            field = alias(column[-1]) if column else None
            if not field and len(column) > 1:
                parent = alias(column[0])
                if parent in MULTI or sum(p[:1] == column[:1] for p in parts) == 1:
                    field = parent
            fields.append(field)
        return start, end, fields, [" / ".join(p) for p in parts]
    return None


def one_column(field, fields, header, body):
    """"No" and "ID" both mean ID: keep the column with real case IDs, else the best known name."""
    columns = [i for i, f in enumerate(fields) if f == field]
    if len(columns) < 2:
        return
    names = ALIASES[field]

    def score(i):
        valid = sum(bool(CASE_ID.fullmatch(row[i].strip())) for row in body if i < len(row))
        name = normal(header[i])
        return valid, name not in ("no", "no."), -names.index(name) if name in names else 1

    best = max(columns, key=score)
    for i in columns:
        if i != best:
            fields[i] = None


def append(case, field, value, repeat):
    old = case.get(field, "")
    if value and (repeat or f"<br>{value}<br>" not in f"<br>{old}<br>"):
        case[field] = f"{old}<br>{value}" if old else value


def extra_names(header, fields):
    """Column number -> name of the columns that have no field; they are kept as extra columns."""
    names, used = {}, {normal(f) for f in FIELDS}
    for column, (name, field) in enumerate(zip(header, fields)):
        if field or not name:
            continue
        unique, n = name, 2
        while normal(unique) in used:
            unique, n = f"{name} ({n})", n + 1
        used.add(normal(unique))
        names[column] = unique
    return names


def convert(tables, mapping, feature=None):
    """Cases of every table that has a test case header, the extra columns, the ID changes and skipped rows."""
    known = {alias: field for field, aliases in ALIASES.items() for alias in aliases}
    known.update(mapping)
    cases, extras, skipped, ignored, previous = [], [], [], [], None
    for t in tables:
        found = find_header(t, known)
        if found:
            _, end, fields, header = found
            for field in ("ID", "Priority", "Layer", "Status"):
                one_column(field, fields, header, t["rows"][end:])
            extra = extra_names(header, fields)
            previous = (len(header), fields, extra) if t["name"].startswith("page ") else None
        elif previous and t["name"].startswith("page ") and t["rows"] and len(t["rows"][0]) == previous[0]:
            # A PDF table that continues on the next page without repeating its header.
            end, (_, fields, extra) = 0, previous
        else:
            previous = None
            if any(any(row) for row in t["rows"]):
                ignored.append(f"{t['name']} ({len(t['rows'])} rows): no test case header")
            continue
        extras += [name for name in extra.values() if name not in extras]
        filled = {tuple(x) for x in t.get("filled", [])}
        current = None
        for number, row in enumerate(t["rows"][end:], end):
            merged = [c for c in range(len(row)) if (number, c) in filled]
            if len(merged) > 1 and len({c.strip() for c in row if c.strip()}) == 1:
                skipped.append(f"{t['name']} row {number + 1}: {row[0].strip()}")
                continue
            values, own = {}, {}
            for column, raw in enumerate(row):
                field = fields[column] or extra.get(column)
                value = field and clean(field, raw)
                if not value:
                    continue
                append(values, field, value, repeat=True)
                if column not in merged:
                    append(own, field, value, repeat=True)
            if not values:
                continue
            if current and values.get("ID", "") in ("", current["ID"]) and values.get("Title", "") in ("", current.get("Title", "")):
                # One case written over several rows or merged cells. Repeated steps are real.
                append(current, "Steps", own.get("Steps"), repeat=True)
                append(current, "Expected result", own.get("Expected result"), repeat=True)
                for name in ("Preconditions and data", *extra.values()):
                    append(current, name, own.get(name), repeat=False)
                continue
            current = {"ID": "", **values}
            cases.append(current)
    renamed, number = [], 0
    taken = {c["ID"] for c in cases}
    for case in cases:
        case.setdefault("Status", "new")
        if CASE_ID.fullmatch(case["ID"]):
            continue
        if not feature:
            if not case["ID"]:
                raise ValueError("some rows have no ID: pass --feature to number them")
            continue
        number += 1
        while f"TC-{feature}-{number:03}" in taken:
            number += 1
        if case["ID"]:
            renamed.append((case["ID"], f"TC-{feature}-{number:03}"))
        case["ID"] = f"TC-{feature}-{number:03}"
    return cases, extras, renamed, skipped, ignored


def excel_notes(tables):
    """What a spreadsheet says outside its cells."""
    notes = []
    for t in tables:
        meta = t["meta"]
        for key in ("state", "hidden_rows", "hidden_columns"):
            if meta.get(key):
                notes.append(f"{t['name']}: {key.replace('_', ' ')} {meta[key]}")
        notes += [f"{t['name']} {cell} comment: {text}" for cell, text in meta.get("comments", {}).items()]
    return notes


def markdown(cases, title, extras=()):
    def line(values):
        return "| " + " | ".join(v.replace("|", "\\|") for v in values) + " |"

    # Optional columns appear only when the source has them, so an old file keeps its layout.
    fields = [f for f in FIELDS if f not in ("Requirement", "Type") or any(f in c for c in cases)] + extras
    lines = [f"# {title} test cases", "", line(fields), "|" + "---|" * len(fields)]
    lines += [line(c.get(f, "") for f in fields) for c in cases]
    return "\n".join(lines) + "\n"


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("source")
    ap.add_argument("--out", required=True, help="testcases.md to create")
    ap.add_argument("--sheet")
    ap.add_argument("--encoding")
    ap.add_argument("--feature", help="numbers rows without a TC- ID, for example LOGIN")
    ap.add_argument("--map", action="append", default=[], metavar="COLUMN=FIELD")
    a = ap.parse_args()
    try:
        mapping = {}
        for item in a.map:
            column, _, field = item.partition("=")
            if field not in FIELDS:
                raise ValueError(f"--map field must be one of: {', '.join(FIELDS)}")
            mapping[normal(column)] = field
        if Path(a.out).exists():
            raise ValueError(f"{a.out} exists; import into a new file and merge by hand")
        tables = read(a.source, a.sheet, a.encoding)["tables"]
        cases, extras, renamed, skipped, ignored = convert(tables, mapping, a.feature)
        if not cases:
            raise ValueError("no table with Steps or Expected result columns; name them with --map")
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(markdown(cases, a.feature or Path(a.source).stem, extras), encoding="utf-8")
    except (ReadError, ValueError, OSError) as e:
        sys.exit(str(e))
    print(f"{len(cases)} cases -> {a.out}")
    for line in ([f"not imported: {t}" for t in ignored] + [f"extra column: {c}" for c in extras] + [f"skipped section row: {s}" for s in skipped]
                 + [f"renamed: {o} -> {n}" for o, n in renamed] + [f"note: {n}" for n in excel_notes(tables)]):
        print(line)


if __name__ == "__main__":
    main()
