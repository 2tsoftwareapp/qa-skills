#!/usr/bin/env python3
"""Copy the shared parts of common/ into the skills, so that each skill stays self-contained.

Edit common/, then run: python3 evals/sync_common.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# source in common/: (first text of the block, last text of the block or None for end of file, targets)
BLOCKS = {
    "workspace-rules.md": ("## Workspace rules", None, sorted(ROOT.glob("skills/*/SKILL.md"))),
    "masking.py": ("SECRET_KEY = ", "    return text\n", [
        ROOT / "skills/qa-report-bug/scripts/mask_evidence.py",
        ROOT / "skills/qa-test-api-database/scripts/api_check.py"]),
    "testcase_table.py": ("def rows(path):", "yield dict(zip(header, cells + [\"\"] * len(header)))\n", [
        ROOT / "skills/qa-write-test-cases/scripts/check_testcases.py",
        ROOT / "skills/qa-write-test-cases/scripts/export_testcases.py",
        ROOT / "skills/qa-learn-automation/scripts/scan_automation.py"]),
}


def synced():
    """Yield (path, current text, expected text) for every copy."""
    for source, (first, last, targets) in BLOCKS.items():
        block = (ROOT / "common" / source).read_text(encoding="utf-8")
        for path in targets:
            text = path.read_text(encoding="utf-8")
            start = text.index(first)
            stop = len(text) if last is None else text.index(last, start) + len(last)
            yield path, text, text[:start] + block + text[stop:]


def main():
    changed = 0
    for path, text, expected in synced():
        if text != expected:
            path.write_bytes(expected.encode("utf-8"))
            changed += 1
            print(f"updated {path.relative_to(ROOT)}")
    print(f"{changed} file(s) updated")


if __name__ == "__main__":
    main()
