#!/usr/bin/env python3
"""Create the QA folders, the profile, the shared files and ignore rules, plus one feature when named. Safe to run again."""
import argparse
import re
import sys
from pathlib import Path

VERSION = "2.11.0"
ASSETS = Path(__file__).resolve().parent.parent / "assets"
FEATURE_DIRS = ["1-input", "2-process/data", "2-process/sql", "2-process/sessions",
                "3-output/reports", "3-output/bugs", "3-output/evidence"]


def init(root, feature, folder="qa"):
    if feature is not None and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", feature):
        raise ValueError("feature must be lowercase words joined by hyphens")
    folder = folder.strip("/")
    qa = (root / folder).resolve()
    if not folder or not qa.is_relative_to(root.resolve()):
        raise ValueError("QA folder must be inside the repository")
    created = []
    wanted = [qa / "features" / feature / d for d in FEATURE_DIRS] if feature else []
    wanted += [qa / "shared" / d for d in ("data", "sql", "reports")]
    for path in wanted:
        if not path.exists():
            path.mkdir(parents=True)
            created.append(path.relative_to(root.resolve()).as_posix())
    profile = root / "qa" / "profile.md"
    if not profile.exists():
        profile.parent.mkdir(exist_ok=True)
        text = (ASSETS / "profile.md").read_text(encoding="utf-8")
        profile.write_text(text.replace("- QA folder: qa/", f"- QA folder: {folder}/"), encoding="utf-8")
        created.append("qa/profile.md")
    for name in ("knowledge.md", "glossary.md", "writing-style.md"):
        shared = qa / "shared" / name
        if not shared.exists():
            shared.write_text((ASSETS / name).read_text(encoding="utf-8"), encoding="utf-8")
            created.append(shared.relative_to(root.resolve()).as_posix())
    ignore = root / ".gitignore"
    old = ignore.read_text(encoding="utf-8") if ignore.exists() else ""
    rules = (ASSETS / "gitignore.txt").read_text(encoding="utf-8").splitlines()
    rules = [re.sub(r"^qa/", folder + "/", line) for line in rules]
    new = [line for line in rules if line and line not in old.splitlines()]
    if new:
        sep = "" if not old or old.endswith("\n") else "\n"
        ignore.write_text(old + sep + "\n".join(new) + "\n", encoding="utf-8")
    return {"created": created, "ignore_lines_added": len(new)}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("feature", nargs="?", help="first feature; leave out to set up the project only")
    ap.add_argument("--root", default=".")
    ap.add_argument("--qa-folder", default="qa")
    a = ap.parse_args()
    try:
        print(init(Path(a.root), a.feature, a.qa_folder))
    except ValueError as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
