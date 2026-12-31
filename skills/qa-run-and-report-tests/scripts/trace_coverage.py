#!/usr/bin/env python3
"""Find rules without a test case and automated cases that no test file mentions. Exit 1 on a gap."""
import argparse
import json
import re
import sys
from pathlib import Path

VERSION = "2.7.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from read_document import markdown_tables
    from testcase_table import rows
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")

CASE_ID = re.compile(r"TC(?:[-_][A-Z0-9]+)*?[-_]\d{3}")
CODE = (".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".kt", ".cs", ".go", ".rb", ".php", ".feature", ".robot", ".json")
SKIP = {"node_modules", ".git", ".venv", "venv", "target", "build", "dist"}


def ids_in_tests(folders):
    found = set()
    for folder in map(Path, folders):
        if not folder.exists():
            raise ValueError(f"no such test folder: {folder}")
        for path in [folder] if folder.is_file() else folder.rglob("*"):
            if path.suffix in CODE and not SKIP & set(path.parts) and path.is_file():
                text = path.read_text(encoding="utf-8", errors="replace")
                found |= {i.replace("_", "-") for i in CASE_ID.findall(text)}
    return found


def trace(feature, tests):
    feature = Path(feature)
    cases = [c for c in rows(feature / "2-process/testcases.md") if not c.get("Status", "").startswith("retired")]
    known = {c["ID"] for c in cases}
    analysis = feature / "2-process/analysis.md"
    uncovered = []
    if analysis.is_file():
        tables = [t["rows"] for t in markdown_tables(analysis.read_text(encoding="utf-8"))]
        rules = [r[0] for t in tables if t[0][:2] == ["Rule", "Description"] for r in t[1:] if len(r) > 1 and r[1]]
        cover = {r[0]: r[1] for t in tables if t[0] == ["Rule", "Cases"] for r in t[1:] if len(r) > 1}
        uncovered = [rule for rule in rules
                     if not (set(CASE_ID.findall(cover.get(rule, ""))) & known or re.search(r"\bQ\d+", cover.get(rule, "")))]
    automated = {c["ID"] for c in cases if c.get("Status", "").startswith("automated")}
    result = {"rules_checked": analysis.is_file(), "rules_without_case": uncovered}
    if tests:
        in_code = ids_in_tests(tests)
        result["automated_without_test"] = sorted(automated - in_code)
        result["tested_but_not_marked_automated"] = sorted(known & in_code - automated)
    return result


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("feature_folder", help="qa/features/<feature>")
    ap.add_argument("--tests", nargs="+", default=[], help="test folders of the repository")
    a = ap.parse_args()
    try:
        result = trace(a.feature_folder, a.tests)
    except (ValueError, OSError) as e:
        sys.exit(str(e))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    sys.exit(bool(result["rules_without_case"] or result.get("automated_without_test")))


if __name__ == "__main__":
    main()
