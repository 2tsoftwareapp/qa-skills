#!/usr/bin/env python3
"""Check test case files: IDs, required cells, allowed values. Exit 1 when something is wrong."""
import argparse
import re
import sys
from collections import Counter
from pathlib import Path

VERSION = "2.10.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from testcase_table import rows
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")

ALLOWED = {"Priority": {"high", "medium", "low"}, "Layer": {"manual", "api", "ui"}}
STATUS = re.compile(r"(new|pass|fail|automated|retired|not run|blocked: Q\d+|blocked: .+)( \(.*\))?$")
VAGUE = re.compile(r"\b(works?( correctly| well| properly)?|as expected|successfully)\.?$", re.I)


def check(path):
    cases = list(rows(path))
    problems = [] if cases else [f"{path}: no test case rows found"]
    for cid, n in Counter(c["ID"] for c in cases).items():
        if n > 1:
            problems.append(f"{cid}: duplicate ID")
    for c in cases:
        cid, status = c["ID"], c.get("Status", "")
        if not re.fullmatch(r"TC-[A-Z0-9]+(-[A-Z0-9]+)*-\d{3}", cid):
            problems.append(f"{cid}: ID must look like TC-LOGIN-001")
        for column, allowed in ALLOWED.items():
            if c.get(column) not in allowed:
                problems.append(f"{cid}: {column} must be one of {sorted(allowed)}")
        if not STATUS.match(status):
            problems.append(f"{cid}: unknown status '{status}'")
        if status.startswith(("blocked", "retired")):
            continue
        for column in ("Title", "Steps", "Expected result"):
            if c.get(column, "") in ("", "1.", "unknown"):
                problems.append(f"{cid}: empty {column}")
        if VAGUE.search(c.get("Expected result", "")):
            problems.append(f"{cid}: expected result is not observable")
    return cases, problems


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+")
    total, problems = 0, []
    for f in ap.parse_args().files:
        cases, found = check(f)
        total += len(cases)
        problems += found
    print("\n".join(problems) or f"ok: {total} cases")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
