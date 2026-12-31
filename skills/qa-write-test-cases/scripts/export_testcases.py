# /// script
# requires-python = ">=3.9"
# dependencies = ["openpyxl>=3.1", "python-docx>=1.1"]
# ///
"""Export test case tables to csv, tsv, json, md (plain Python), xlsx or docx (run with uv)."""
import argparse
import sys
from pathlib import Path


VERSION = "2.4.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from testcase_table import rows
    from write_table import write
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")


def export(sources, target):
    cases = [c for s in sources for c in rows(s)]
    if not cases:
        raise ValueError("no test case rows found")
    header = list(cases[0])
    write(target, header, [[c.get(h, "").replace("<br>", "\n") for h in header] for c in cases], "Test cases")
    return len(cases)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    try:
        print(f"{export(a.files, a.out)} cases -> {a.out}")
    except (ValueError, OSError) as e:
        sys.exit(str(e))
    except ImportError:
        sys.exit("xlsx and docx need libraries: run this script with uv run")


if __name__ == "__main__":
    main()
