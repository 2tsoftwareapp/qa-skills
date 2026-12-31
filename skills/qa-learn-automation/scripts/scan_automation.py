#!/usr/bin/env python3
"""Count automated and manual test cases per feature and list the next candidates."""
import argparse
import json
import re
import sys
from pathlib import Path


VERSION = "2.1.0"


def rows(path):
    """Test case rows of the Markdown tables, keyed by column header."""
    header = None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if not line.lstrip().startswith("|"):
            header = None
            continue
        cells = [c.strip().replace("\\|", "|") for c in re.split(r"(?<!\\)\|", line.strip())[1:-1]]
        if cells and cells[0] == "ID":
            header = cells
        elif header and cells and cells[0].startswith("TC-"):
            yield dict(zip(header, cells + [""] * len(header)))


def scan(qa):
    features, candidates = {}, []
    order = {"high": 0, "medium": 1, "low": 2}
    for path in sorted(Path(qa).glob("features/*/2-process/testcases.md")):
        name = path.parts[-3]
        cases = [c for c in rows(path) if not c.get("Status", "").startswith("retired")]
        features[name] = {
            "total": len(cases),
            "automated": sum(c.get("Status") == "automated" for c in cases),
            "manual_only": sum(c.get("Layer") == "manual" for c in cases),
        }
        candidates += [{"id": c["ID"], "title": c.get("Title"), "layer": c.get("Layer"),
                        "priority": c.get("Priority"), "feature": name}
                       for c in cases if c.get("Layer") in ("api", "ui")
                       and c.get("Status") != "automated" and not c.get("Status", "").startswith("blocked")]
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
