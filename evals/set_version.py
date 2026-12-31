#!/usr/bin/env python3
"""Stamp one release version on manifests, skills, scripts, templates and references.

Usage: python3 evals/set_version.py 2.2.0   (then add the CHANGELOG.md entry)
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEMVER = r"\d+\.\d+\.\d+"


def stamped():
    """Files that carry a header comment. JSON has no comments and gitignore lines are copied to users."""
    for path in sorted(ROOT.glob("skills/*/*/*")):
        if path.parts[-2] in ("assets", "references") and path.suffix in (".md", ".sql"):
            yield path


def programs():
    return sorted([*ROOT.glob("skills/*/scripts/*.py"), *ROOT.glob("tools/qa/*.py")])


def header(path, version):
    text = f"qa-skills {path.stem} {version}"
    return f"-- {text}" if path.suffix == ".sql" else f"<!-- {text} -->"


def apply(path, pattern, replacement):
    text, count = re.subn(pattern, replacement, path.read_text(encoding="utf-8"), count=1, flags=re.M)
    if not count:
        sys.exit(f"no version to replace in {path.relative_to(ROOT)}")
    path.write_bytes(text.encode("utf-8"))


def main():
    if len(sys.argv) != 2 or not re.fullmatch(SEMVER, sys.argv[1]):
        sys.exit(__doc__)
    version = sys.argv[1]
    for name in ("plugin.json", ".claude-plugin/plugin.json"):
        apply(ROOT / name, f'("version": ")({SEMVER})', rf"\g<1>{version}")
    apply(ROOT / "README.md", f"(current version )({SEMVER})", rf"\g<1>{version}")
    for skill in ROOT.glob("skills/*/SKILL.md"):
        apply(skill, f'^(  version: ")({SEMVER})', rf"\g<1>{version}")
    for script in programs():
        apply(script, f'^(VERSION = ")({SEMVER})', rf"\g<1>{version}")
    for path in stamped():
        lines = path.read_text(encoding="utf-8").split("\n")
        if re.match(r"(<!--|--) qa-skills ", lines[0]):
            lines = lines[1:]
        path.write_bytes("\n".join([header(path, version), *lines]).encode("utf-8"))
    print(f"set {version}")


if __name__ == "__main__":
    main()
