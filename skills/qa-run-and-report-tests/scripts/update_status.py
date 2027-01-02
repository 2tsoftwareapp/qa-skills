#!/usr/bin/env python3
"""Write run results (JUnit, manual execution log, api_check transcript) into testcases.md by case ID."""
import argparse
import datetime
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

from summarize_results import CASE_ID, summarize

VERSION = "2.10.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from read_document import markdown_tables
    from testcase_table import rows
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")

CELL_BREAK = re.compile(r"(?<!\\)\|")


RANK = ("not run", "pass", "flaky", "blocked", "fail")


def results(junit=(), rerun=None, logs=(), api=()):
    """Case ID -> (verdict, from automated tests). The worst result of a case wins; skipped tests say nothing."""
    found = {}

    def add(case_id, verdict, automated):
        old, was = found.get(case_id, ("not run", False))
        found[case_id] = (max(old, verdict, key=RANK.index), was or automated)

    if junit:
        names = {"passed": "pass", "flaky": "flaky", "failed": "fail", "error": "fail"}
        for case_id, status in summarize([Path(p) for p in junit], rerun)["case_results"].items():
            add(case_id, names[status], True)
    for path in logs:
        for case_id, verdict in log_results(path).items():
            add(case_id, verdict, False)
    for path in api:
        for check in json.loads(Path(path).read_text(encoding="utf-8")):
            for case_id in CASE_ID.findall(check["id"]):
                add(case_id.replace("_", "-"), "pass" if check["passed"] else "fail", False)
    return found


def log_results(path):
    """Case -> pass, fail or blocked from the tables of a manual execution log; "not run" rows are left out."""
    found = {}
    for t in markdown_tables(Path(path).read_text(encoding="utf-8")):
        header = [c.lower() for c in t["rows"][0]]
        if len(header) > 1 and header[0] == "case" and header[1].startswith("result"):
            for row in t["rows"][1:]:
                verdict = row[1].strip().lower() if len(row) > 1 else ""
                if verdict in ("pass", "fail", "blocked"):
                    found[row[0]] = verdict
    return found


def new_status(old, verdict, automated, date):
    # "blocked: Q1" waits for an answer; "blocked: run" came from an earlier run and may change.
    if old.startswith("retired") or (old.startswith("blocked") and not old.startswith("blocked: run")):
        return old
    if verdict == "blocked":
        return f"blocked: run ({date})"
    detail = f"flaky {date}" if verdict == "flaky" else date
    if automated or old.startswith("automated"):
        return f"automated ({verdict} {date})"
    return f"{'pass' if verdict == 'pass' else 'fail'} ({detail})"


def update(path, found, date):
    """Change Status cells only; return (changed, IDs that have results but no row)."""
    list(rows(path))  # refuses a file whose rows have too many cells
    text = Path(path).read_bytes().decode("utf-8")
    lines, header, changed, seen = text.splitlines(keepends=True), None, [], set()
    for number, line in enumerate(lines):
        if not line.lstrip().startswith("|"):
            header = None
            continue
        parts = CELL_BREAK.split(line)
        cells = [c.strip() for c in parts[1:-1]]
        if cells and cells[0] == "ID":
            header = cells
        elif header and "Status" in header and cells and cells[0] in found:
            seen.add(cells[0])
            at = header.index("Status")
            if at >= len(cells):
                continue
            status = new_status(cells[at], *found[cells[0]], date)
            if status != cells[at]:
                parts[at + 1] = f" {status} "
                lines[number] = "|".join(parts)
                changed.append(f"{cells[0]}: {cells[at] or '-'} -> {status}")
    if changed:
        Path(path).write_bytes("".join(lines).encode("utf-8"))
    return changed, seen


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("testcases", nargs="+")
    ap.add_argument("--junit", nargs="+", default=[])
    ap.add_argument("--log", nargs="+", default=[], help="manual execution logs")
    ap.add_argument("--api", nargs="+", default=[], help="api_check.py transcripts")
    ap.add_argument("--rerun", nargs="+")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    a = ap.parse_args()
    if not (a.junit or a.log or a.api):
        ap.error("give --junit, --log or --api")
    try:
        found = results(a.junit, a.rerun, a.log, a.api)
        seen = set()
        for path in a.testcases:
            changed, here = update(path, found, a.date)
            seen |= here
            print("\n".join([f"{path}: {len(changed)} changed", *changed]))
    except (OSError, ValueError, KeyError, TypeError, ET.ParseError) as e:
        sys.exit(str(e))
    missing = sorted(set(found) - seen)
    if missing:
        print("results without a test case: " + ", ".join(missing))


if __name__ == "__main__":
    main()
