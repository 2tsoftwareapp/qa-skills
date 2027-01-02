#!/usr/bin/env python3
"""Warn about filler prose in QA documents. Warnings are hints to review, so the exit code stays 0."""
import argparse
import re
import sys
import unicodedata
from pathlib import Path

VERSION = "2.11.0"
DEFAULT_STYLE = Path(__file__).resolve().parents[2] / "skills/qa-setup-project/assets/writing-style.md"
EMOJI = re.compile("[\u2705\u274c\u2728\u26a0\U0001f300-\U0001faff]")
# A label at the start of a line, list item or table cell may be bold; bold after other words may not.
BOLD = re.compile(r"\*\*[^*]+\*\*")
LABEL_START = re.compile(r"(^\s*([-*+]|\d+\.|#+)?\s*|\|\s*)$")
NOT_ONLY = re.compile(r"\bnot (only|just|merely)\b.+\bbut\b|\bkhông chỉ\b.+\bmà\b")
VAGUE = re.compile(r"\b(some|several|many|various|significant|significantly|a number of|một số|nhiều|đáng kể|khá)\b")


def normal(text):
    # Vietnamese typed on macOS can be decomposed and would not match the same words composed.
    return unicodedata.normalize("NFC", text)


def phrases(style):
    section = normal(style.read_text(encoding="utf-8")).partition("## Banned phrases")[2]
    found = [line[2:].strip().lower() for line in section.split("\n## ")[0].splitlines() if line.startswith("- ")]
    if not found:
        raise ValueError(f"{style}: no '## Banned phrases' list")
    return [(p, re.compile(rf"(?<!\w){re.escape(p)}(?!\w)")) for p in found]


def style_of(doc):
    """The nearest shared/writing-style.md above the document, so any QA folder name works."""
    for folder in doc.resolve().parents:
        style = folder / "shared" / "writing-style.md"
        if style.is_file():
            return style
    return DEFAULT_STYLE


def prose_lines(text):
    """(line number, line) without code, comments and quotes: those are not ours to rewrite."""
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group().count("\n"), text, flags=re.S)
    fence = False
    for number, line in enumerate(text.split("\n"), 1):
        if line.lstrip().startswith(("```", "~~~")):
            fence = not fence
        elif not fence and not line.lstrip().startswith(">"):
            yield number, re.sub(r"`[^`]*`|\]\([^)]*\)", "", line)


def check(doc, banned):
    for number, line in prose_lines(normal(doc.read_text(encoding="utf-8-sig"))):
        low = line.lower()
        for phrase, pattern in banned:
            if pattern.search(low):
                yield number, "banned", phrase
        if "\u2014" in line:
            yield number, "dash", "long dash"
        if EMOJI.search(line):
            yield number, "emoji", EMOJI.search(line).group()
        for bold in BOLD.finditer(line):
            if not LABEL_START.search(line[:bold.start()]):
                yield number, "bold", bold.group()
        if NOT_ONLY.search(low):
            yield number, "not-only", "state the point directly"
        for sentence in re.split(r"(?<=[.!?])\s+", re.sub(r"^\s*\d+\.\s", "", low)):
            word = VAGUE.search(sentence)
            if word and not re.search(r"\d", sentence):
                yield number, "vague", f"'{word.group()}' without a number"


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+", type=Path, help="Markdown documents to check")
    ap.add_argument("--style", type=Path, help="phrase list; default: shared/writing-style.md above each file")
    a = ap.parse_args()
    total = 0
    try:
        for doc in a.files:
            for number, kind, detail in check(doc, phrases(a.style or style_of(doc))):
                print(f"{doc}:{number}: {kind}: {detail}")
                total += 1
    except (OSError, ValueError) as e:
        sys.exit(str(e))
    print(f"{total} warnings in {len(a.files)} files")


if __name__ == "__main__":
    main()
