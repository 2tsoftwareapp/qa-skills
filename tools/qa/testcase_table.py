"""Read the test case tables of testcases.md. Shared by the test case and automation scripts."""
import re
import sys
from pathlib import Path

VERSION = "2.10.0"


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
        elif header and any(c.strip(":-") for c in cells):
            # A test case table keeps every row, so a mistyped ID reaches the checker.
            if "Steps" not in header and not cells[0].startswith("TC-"):
                continue
            if len(cells) > len(header):
                sys.exit(f"{path}: {cells[0]}: too many cells, write | inside a cell as \\|")
            yield dict(zip(header, cells + [""] * len(header)))
