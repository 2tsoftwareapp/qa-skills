#!/usr/bin/env python3
"""Count automated and manual test cases per feature and list the next candidates."""
import argparse
import json
import sys
from pathlib import Path


VERSION = "2.10.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from testcase_table import rows
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")


def scan(qa):
    features, candidates = {}, []
    order = {"high": 0, "medium": 1, "low": 2}
    for path in sorted(Path(qa).glob("features/*/2-process/testcases.md")):
        name = path.parts[-3]
        cases = [c for c in rows(path) if not c.get("Status", "").startswith("retired")]
        features[name] = {
            "total": len(cases),
            "automated": sum(c.get("Status", "").startswith("automated") for c in cases),
            "manual_only": sum(c.get("Layer") == "manual" for c in cases),
        }
        candidates += [{"id": c["ID"], "title": c.get("Title"), "layer": c.get("Layer"),
                        "priority": c.get("Priority"), "feature": name}
                       for c in cases if c.get("Layer") in ("api", "ui")
                       and not c.get("Status", "").startswith("automated") and not c.get("Status", "").startswith("blocked")]
    candidates.sort(key=lambda c: (order.get(c["priority"], 3), c["layer"] != "api", c["id"]))
    return {"features": features, "next_candidates": candidates[:10]}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("qa_folder", nargs="?", default="qa")
    print(json.dumps(scan(ap.parse_args().qa_folder), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
