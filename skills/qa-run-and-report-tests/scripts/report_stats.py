#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1", "fpdf2>=2.7"]
# ///
"""Count cases, results of one day and bugs, for daily and release reports. Prints JSON or writes a table."""
import argparse
import datetime
import json
import re
import sys
from collections import Counter
from pathlib import Path

from update_status import log_results

VERSION = "2.10.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from testcase_table import rows
    from write_table import write
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")


VERDICTS = ["pass", "fail", "flaky", "blocked", "not run"]


def verdict(status):
    """The result part of a status: "automated (fail 2026-12-31)" is a fail."""
    if status.startswith("blocked"):
        return "blocked"
    automated = re.match(r"automated \((pass|fail|flaky|blocked)", status)
    if automated:
        return automated.group(1)
    if re.match(r"fail \(flaky", status):
        return "flaky"
    word = re.match(r"(pass|fail)\b", status)
    return word.group(1) if word else "not run"


def feature_stats(folder, date):
    cases = list(rows(folder / "2-process/testcases.md")) if (folder / "2-process/testcases.md").is_file() else []
    live = [c for c in cases if not c.get("Status", "").startswith("retired")]
    # Results of the day: statuses stamped with the date, then the manual logs of that date.
    day = {c["ID"]: verdict(c.get("Status", "")) for c in live if f"{date})" in c.get("Status", "")}
    for log in sorted(folder.glob(f"3-output/reports/{date}-*.md")):
        day.update(log_results(log))
    bugs = []
    for path in sorted(folder.glob("3-output/bugs/*.md")):
        if path.stem.endswith("-retest"):
            continue
        severity = re.search(r"^- Severity:\s*(\w+)\s*$", path.read_text(encoding="utf-8"), re.M)
        bugs.append({"file": path.name, "severity": severity.group(1).lower() if severity else "unknown",
                     "new_on_date": path.name.startswith(date)})
    counted = Counter(verdict(c.get("Status", "")) for c in live)
    return {"total": len(live),
            "status": {v: counted[v] for v in VERDICTS},
            "automated": sum(c.get("Status", "").startswith("automated") for c in live),
            "layer": dict(Counter(c.get("Layer", "") for c in live)),
            "run_on_date": dict(Counter(day.values())),
            "bugs": bugs}


def stats(qa, date):
    folders = sorted(p for p in Path(qa).glob("features/*") if p.is_dir())
    return {"date": date, "features": {p.name: feature_stats(p, date) for p in folders}}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("qa_folder", nargs="?", default="qa")
    ap.add_argument("--date", default=datetime.date.today().isoformat())
    ap.add_argument("--out", help="status table as csv, tsv, json, md, xlsx or docx")
    a = ap.parse_args()
    try:
        result = stats(a.qa_folder, a.date)
        if not result["features"]:
            raise ValueError(f"no feature folders in {a.qa_folder}/features")
        if a.out:
            table = [[name, f["total"], *(f["status"][v] for v in VERDICTS), f["automated"]]
                     for name, f in result["features"].items()]
            write(a.out, ["Feature", "total", *VERDICTS, "automated"], table, f"Test status {a.date}")
    except (ValueError, OSError) as e:
        sys.exit(str(e))
    except ImportError:
        sys.exit("xlsx and docx need libraries: run this script with uv run")
    print(json.dumps(result, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
