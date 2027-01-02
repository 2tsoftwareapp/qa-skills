#!/usr/bin/env python3
"""Find rules without a test case and automated cases that no test file mentions. Exit 1 on a gap.

--matrix writes the requirement traceability matrix from the template.
"""
import argparse
import json
import re
import sys
from datetime import date
from pathlib import Path

VERSION = "2.10.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from read_document import markdown_tables
    from testcase_table import rows
    from report_stats import verdict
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


def matrix(feature):
    """The template filled with one row per requirement of the analysis and of the Requirement column."""
    feature = Path(feature).resolve()
    cases = [c for c in rows(feature / "2-process/testcases.md") if not c.get("Status", "").startswith("retired")]
    by_id = {c["ID"]: c for c in cases}
    described, linked = {}, {}
    analysis = feature / "2-process/analysis.md"
    if analysis.is_file():
        for t in markdown_tables(analysis.read_text(encoding="utf-8")):
            head, body = t["rows"][0], [r for r in t["rows"][1:] if len(r) > 1 and r[0] and r[1]]
            if head[:2] == ["Rule", "Description"]:
                described.update((r[0], r[1]) for r in body)
            elif head == ["Rule", "Cases"]:
                for rule, cell, *_ in body:
                    linked.setdefault(rule, set()).update(i for i in CASE_ID.findall(cell) if i in by_id)
    for case in cases:
        for rule in re.split(r"[,;]|<br>", case.get("Requirement", "")):
            if rule.strip():
                linked.setdefault(rule.strip(), set()).add(case["ID"])
    bugs = {}
    for path in sorted(feature.glob("3-output/bugs/*.md")):
        if not path.stem.endswith("-retest"):
            for cid in set(CASE_ID.findall(path.read_text(encoding="utf-8"))):
                bugs.setdefault(cid, []).append(path.name)
    lines, covered, passed = [], 0, 0
    rules = list(dict.fromkeys([*described, *linked]))
    for rule in rules:
        ids = sorted(linked.get(rule, ()))
        results = {verdict(by_id[i].get("Status", "")) for i in ids}
        result = next((v for v in ("fail", "flaky", "blocked", "not run", "pass") if v in results), "no case")
        covered += bool(ids)
        passed += result == "pass"
        defects = sorted({b for i in ids for b in bugs.get(i, [])})
        cells = [rule, described.get(rule, ""), ", ".join(ids) or "none", result, ", ".join(defects) or "none"]
        lines.append("| " + " | ".join(c.replace("|", "\\|") for c in cells) + " |")
    if not rules:
        raise ValueError("no requirements: add rules to analysis.md or fill the Requirement column")
    template = feature.parents[1] / "templates" / "traceability.md"
    if not template.is_file():
        template = Path(__file__).resolve().parent.parent / "assets" / "traceability.md"
    text = template.read_text(encoding="utf-8")
    for mark, value in (("| <requirement> | | | | |", "\n".join(lines)), ("<Feature>", feature.name),
                        ("<yyyy-mm-dd>", date.today().isoformat()), ("<covered>", f"{covered}/{len(rules)}"),
                        ("<passed>", f"{passed}/{len(rules)}")):
        text = text.replace(mark, value)
    return text


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("feature_folder", help="qa/features/<feature>")
    ap.add_argument("--tests", nargs="+", default=[], help="test folders of the repository")
    ap.add_argument("--matrix", metavar="OUT", help="write the traceability matrix, for example traceability.md")
    a = ap.parse_args()
    try:
        result = trace(a.feature_folder, a.tests)
        if a.matrix:
            Path(a.matrix).parent.mkdir(parents=True, exist_ok=True)
            Path(a.matrix).write_text(matrix(a.feature_folder), encoding="utf-8")
            result["matrix"] = a.matrix
    except (ValueError, OSError) as e:
        sys.exit(str(e))
    print(json.dumps(result, indent=2, ensure_ascii=False))
    sys.exit(bool(result["rules_without_case"] or result.get("automated_without_test")))


if __name__ == "__main__":
    main()
