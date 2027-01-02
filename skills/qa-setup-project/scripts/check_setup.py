#!/usr/bin/env python3
"""Check qa/profile.md and team templates without changing anything.

Exit 1 when something needs attention; lines starting with "info:" are only for reading.
"""
import argparse
import re
import sys
from pathlib import Path

from detect_project import detect

VERSION = "2.10.0"
SKILLS = Path(__file__).resolve().parents[2]
FIELD = re.compile(r"^- ([^:\n]+):[ \t]*(.*)$", re.M)
STAMP = re.compile(r"qa-skills [\w-]+ (\d+\.\d+\.\d+)")
# Text that scripts read from a document; a team template must keep it.
NEEDED = {
    "testcases.md": ["| ID |", "Title", "Priority", "Layer", "Steps", "Expected result", "Status"],
    "analysis.md": ["| Rule | Description |", "| Rule | Cases |"],
    "execution-log.md": ["| Case | Result"],
    "bug-report.md": ["# ", "- Severity:"],
    "traceability.md": ["| <requirement> | | | | |"],
}


def check(root):
    qa = root / "qa"
    profile = qa / "profile.md"
    if not profile.is_file():
        return ["qa/profile.md is missing: run the setup"]
    text = profile.read_text(encoding="utf-8")
    values = dict(FIELD.findall(text))
    template = dict(FIELD.findall((SKILLS / "qa-setup-project/assets/profile.md").read_text(encoding="utf-8")))
    notes = [f"profile: field '{name}' is missing" for name in template if name not in values]
    # A value still equal to the list of choices was never answered.
    notes += [f"profile: '{name}' is not filled" for name, value in values.items()
              if name in template and (not value.strip() or " | " in value and value.strip() == template[name].strip())]
    found = detect(root)
    for field, key in (("Database type", "databases"), ("Test framework", "test_tools")):
        value = values.get(field, "").strip().lower()
        if not found[key] or value in ("", "unknown") or value == template.get(field, "").lower():
            continue
        if value == "none":
            notes.append(f"info: profile says no {field.lower()}, the repository suggests {', '.join(found[key])}")
        elif not any(re.search(rf"(?<![\w-]){re.escape(item)}(?![\w-])", value) for item in found[key]):
            notes.append(f"profile: {field.lower()} is '{value}', the repository suggests {', '.join(found[key])}")
    folder = values.get("QA folder", "qa/").strip().strip("/") or "qa"
    built_in = {p.name: p for p in SKILLS.glob("*/assets/*")}
    for path in sorted((root / folder / "templates").glob("*")):
        if not path.is_file():
            continue
        if path.name not in built_in:
            notes.append(f"template {path.name}: no built-in template has this name, so it is not used")
            continue
        body = path.read_text(encoding="utf-8")
        notes += [f"template {path.name}: keep '{part}', a script reads it"
                  for part in NEEDED.get(path.name, []) if part not in body]
        old, new = STAMP.search(body), STAMP.search(built_in[path.name].read_text(encoding="utf-8"))
        if old and new and old.group(1) != new.group(1):
            notes.append(f"info: template {path.name} was copied from {old.group(1)}, compare it with the {new.group(1)} one")
    return notes


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("root", nargs="?", default=".")
    notes = check(Path(ap.parse_args().root).resolve())
    print("\n".join(notes) or "ok: profile and templates are current")
    sys.exit(any(not note.startswith("info:") for note in notes))


if __name__ == "__main__":
    main()
