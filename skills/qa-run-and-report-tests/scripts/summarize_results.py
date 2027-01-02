#!/usr/bin/env python3
"""Summarize JUnit XML results: counts, failures with case IDs, and flaky tests between two runs."""
import argparse
import json
import re
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

VERSION = "2.11.0"
CASE_ID = re.compile(r"TC(?:[-_][A-Z0-9]+)*?[-_]\d{3}")


def load(paths):
    tests, seen = {}, set()
    for path in paths:
        root = ET.parse(path).getroot()
        hosts = {c: s.get("hostname") for s in root.iter("testsuite") for c in s.findall("testcase")}
        for case in root.iter("testcase"):
            name = f"{case.get('classname', '')}::{case.get('name', '')}"
            if name in seen and hosts.get(case):
                name = f"{name} [{hosts[case]}]"
            # The same test can appear twice in one file (parameters, projects): keep both.
            base, n = name, 2
            while name in seen:
                name, n = f"{base} #{n}", n + 1
            seen.add(name)
            node = next((case.find(t) for t in ("failure", "error", "skipped") if case.find(t) is not None), None)
            status = {"failure": "failed", "error": "error", "skipped": "skipped"}[node.tag] if node is not None else "passed"
            if status == "passed" and case.find("flakyFailure") is not None:
                status = "flaky"
            message = "" if node is None else (node.get("message") or node.text or "").strip().splitlines()[:1]
            ids = sorted({i.replace("_", "-") for i in CASE_ID.findall(name)})
            tests[name] = {"status": status, "case_ids": ids, "message": message[0][:200] if message else ""}
    return tests


def summarize(first, rerun=None):
    tests = load(first)
    if rerun:
        for name, again in load(rerun).items():
            old = tests.get(name)
            if old is None:
                tests[name] = again
            elif (old["status"] == "passed") != (again["status"] == "passed") and "skipped" not in (old["status"], again["status"]):
                old["status"] = "flaky"
                old["message"] = old["message"] or again["message"]
    counts = {s: 0 for s in ("passed", "failed", "error", "flaky", "skipped")}
    for t in tests.values():
        counts[t["status"]] += 1
    problems = [{"test": n, **t} for n, t in sorted(tests.items()) if t["status"] in ("failed", "error", "flaky")]
    worst = ("passed", "flaky", "failed", "error")
    case_results = {}
    for t in tests.values():
        for case_id in t["case_ids"] if t["status"] != "skipped" else []:
            old = case_results.get(case_id, "passed")
            case_results[case_id] = max(old, t["status"], key=worst.index)
    return {"total": len(tests), **counts, "problems": problems, "case_results": case_results,
            "case_ids_run": sorted({i for t in tests.values() if t["status"] != "skipped" for i in t["case_ids"]})}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("junit_xml", nargs="+")
    ap.add_argument("--rerun", nargs="+", help="JUnit files of a second run of the same tests")
    a = ap.parse_args()
    try:
        summary = summarize([Path(p) for p in a.junit_xml], a.rerun)
    except (OSError, ET.ParseError) as e:
        sys.exit(f"cannot read results: {e}")
    if not summary["total"]:
        sys.exit("no test cases in the results")
    print(json.dumps(summary, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
