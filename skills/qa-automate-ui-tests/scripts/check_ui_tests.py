#!/usr/bin/env python3
"""Find common UI test problems: fixed sleeps, locators in tests, missing case IDs, fragile selectors."""
import argparse
import re
import sys
from pathlib import Path

VERSION = "2.10.0"
TEST_FILE = re.compile(r"(^test_.*\.py$|_test\.py$|\.(spec|test|cy)\.[jt]sx?$|Tests?\.(java|kt|cs)$)")
CODE = {".py", ".js", ".ts", ".jsx", ".tsx", ".java", ".kt", ".cs"}
EVERYWHERE = [
    ("fixed sleep", re.compile(r"waitForTimeout\(|\bcy\.wait\(\s*\d|\b(time\.sleep|Thread\.sleep|asyncio\.sleep)\(|\bsleep\(\s*\d")),
    ("positional XPath", re.compile(r"""["'](//|xpath=)[^"']*\[\d+\]""")),
    ("focused test left in", re.compile(r"\b(test|it|describe)\.only\(")),
    ("skipped test", re.compile(r"\b(test|it|describe)\.skip\(|@pytest\.mark\.skip|@Disabled\b")),
]
IN_TESTS = [("locator inside a test", re.compile(r"\bpage\.(locator|\$\$?|getBy\w+|get_by_\w+)\(|\bcy\.get\(|By\.(cssSelector|xpath|id|XPATH|CSS_SELECTOR|ID)\b"))]
TITLE = re.compile(r"""^\s*(?:test|it)(?:\.\w+)?\(\s*(["'`])(.*?)\1|^\s*(?:async\s+)?def (test_\w+)""")
CASE_ID = re.compile(r"TC[-_][A-Za-z0-9_-]*?\d{3}")


def check(root):
    problems, seen = [], 0
    root = Path(root)
    paths = [root] if root.is_file() else sorted(root.rglob("*"))
    for path in paths:
        if path.suffix not in CODE or not path.is_file() or "node_modules" in path.parts:
            continue
        seen += 1
        is_test = bool(TEST_FILE.search(path.name))
        for number, line in enumerate(path.read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if line.lstrip().startswith(("//", "#", "*")):
                continue
            for label, pattern in EVERYWHERE + (IN_TESTS if is_test else []):
                if pattern.search(line):
                    problems.append(f"{path}:{number}: {label}")
            title = TITLE.match(line) if is_test else None
            if title and not CASE_ID.search(title.group(2) or title.group(3)):
                problems.append(f"{path}:{number}: test name has no case ID")
    return seen, problems


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("path")
    seen, problems = check(ap.parse_args().path)
    if not seen:
        sys.exit("no code files found")
    print("\n".join(problems) or f"ok: {seen} files")
    sys.exit(bool(problems))


if __name__ == "__main__":
    main()
