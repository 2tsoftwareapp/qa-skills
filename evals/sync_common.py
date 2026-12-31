#!/usr/bin/env python3
"""Copy the instructions of common/ into every SKILL.md, so that the agent reads them with the skill.
Shared programs live in tools/qa/ and are not copied.

Edit common/, then run: python3 evals/sync_common.py
"""
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# source in common/: (first text of the block, last text of the block or None for end of file, targets)
BLOCKS = {
    "workspace-rules.md": ("## Workspace rules", None, sorted(ROOT.glob("skills/*/SKILL.md"))),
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
