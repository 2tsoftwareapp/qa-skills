#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1", "pypdf>=4"]
# ///
"""Turn a test case table (xlsx, csv, tsv, json, md, docx) into testcases.md."""
import argparse
import re
import sys
from pathlib import Path

VERSION = "2.4.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from read_document import ReadError, read
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")

FIELDS = ["ID", "Title", "Priority", "Layer", "Preconditions and data", "Steps", "Expected result", "Status"]
ALIASES = {
    "ID": ["id", "tc id", "case id", "test case id", "testcase id", "no", "no.", "mã", "mã tc", "mã test case"],
    "Title": ["title", "summary", "name", "test case name", "test scenario", "description", "tiêu đề", "tên", "mô tả"],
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


def find_header(t, known):
    """First and last row of the header (merged headers take several rows) and the field of each column."""
    def fields_of(row):
        return [known.get(normal(c)) for c in row]

    for start, row in enumerate(t["rows"][:20]):
        fields = fields_of(row)
        if not ({"Steps", "Expected result"} & set(fields) and len(set(fields) - {None}) >= 2):
            continue
        end = start + 1
        while end < len(t["rows"]) and any(t["rows"][end]) and all(f for f, c in zip(fields_of(t["rows"][end]), t["rows"][end]) if c):
            fields = [f or g for f, g in zip(fields, fields_of(t["rows"][end]))]
            end += 1
        return start, end, fields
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


def convert(tables, mapping, feature=None):
    """Cases of every table that has a test case header, the unused columns, the ID changes and skipped rows."""
    known = {alias: field for field, aliases in ALIASES.items() for alias in aliases}
    known.update(mapping)
    cases, unused, skipped = [], [], []
    for t in tables:
        found = find_header(t, known)
        if not found:
            continue
        start, end, fields = found
        header = t["rows"][end - 1]
        for field in ("ID", "Priority", "Layer", "Status"):
            one_column(field, fields, header, t["rows"][end:])
        unused += [f"{t['name']}: {c}" for c, f in zip(header, fields) if c.strip() and not f]
        filled = {tuple(x) for x in t.get("filled", [])}
        current = None
        for number, row in enumerate(t["rows"][end:], end):
            merged = [c for c in range(len(row)) if (number, c) in filled]
            if len(merged) > 1 and len({c.strip() for c in row if c.strip()}) == 1:
                skipped.append(f"{t['name']} row {number + 1}: {row[0].strip()}")
                continue
            values, own = {}, {}
            for column, (field, raw) in enumerate(zip(fields, row)):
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
                append(current, "Preconditions and data", own.get("Preconditions and data"), repeat=False)
                append(current, "Steps", own.get("Steps"), repeat=True)
                append(current, "Expected result", own.get("Expected result"), repeat=True)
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
    return cases, unused, renamed, skipped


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


def markdown(cases, title):
    lines = [f"# {title} test cases", "", "| " + " | ".join(FIELDS) + " |", "|" + "---|" * len(FIELDS)]
    lines += ["| " + " | ".join(c.get(f, "").replace("|", "\\|") for f in FIELDS) + " |" for c in cases]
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
        cases, unused, renamed, skipped = convert(tables, mapping, a.feature)
        if not cases:
            raise ValueError("no table with Steps or Expected result columns; name them with --map")
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(markdown(cases, a.feature or Path(a.source).stem), encoding="utf-8")
    except (ReadError, ValueError, OSError) as e:
        sys.exit(str(e))
    print(f"{len(cases)} cases -> {a.out}")
    for line in ([f"not imported: {c}" for c in unused] + [f"skipped section row: {s}" for s in skipped]
                 + [f"renamed: {o} -> {n}" for o, n in renamed] + [f"note: {n}" for n in excel_notes(tables)]):
        print(line)


if __name__ == "__main__":
    main()
