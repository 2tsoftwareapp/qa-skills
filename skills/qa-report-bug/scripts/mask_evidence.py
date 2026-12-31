#!/usr/bin/env python3
"""Mask passwords, tokens, cookies, emails, phone and card numbers in text, JSON, log or HAR files.

Pattern based: read the result before sharing it. Images are not processed.
"""
import argparse
import re
import sys
from pathlib import Path

VERSION = "2.1.0"
SECRET_KEY = r"(?:authorization|cookie|set-cookie|password|passwd|pwd|secret|token|api[_-]?key|access[_-]?token|refresh[_-]?token|client[_-]?secret|session(?:[_-]?id)?)"
def card(match):
    """Mask only digit runs that pass the Luhn check, so that timestamps and IDs survive."""
    digits = [int(c) for c in match.group(0) if c.isdigit()][::-1]
    total = sum(digits[0::2]) + sum(sum(divmod(2 * d, 10)) for d in digits[1::2])
    return "***" if total % 10 == 0 else match.group(0)


PATTERNS = [
    # JSON escaped inside a string, as in HAR request bodies: \"password\": \"x\"
    (re.compile(r'(\\"[\w-]*%s\\"\s*:\s*)\\"(?:[^"\\]|\\[^"])*\\"' % SECRET_KEY, re.I), r'\1\\"***\\"'),
    # JSON and HAR: "password": "x", and HAR {"name": "Authorization", "value": "x"}
    (re.compile(r'("[\w-]*%s"\s*:\s*)"(?:[^"\\]|\\.)*"' % SECRET_KEY, re.I), r'\1"***"'),
    (re.compile(r'("name"\s*:\s*"%s"\s*,\s*"value"\s*:\s*)"(?:[^"\\]|\\.)*"' % SECRET_KEY, re.I), r'\1"***"'),
    # Headers and logs: Authorization: Bearer x, Cookie: a=1; b=2
    (re.compile(r"^([ \t>]*(?:authorization|cookie|set-cookie|x-api-key)[ \t]*:[ \t]*).+$", re.I | re.M), r"\1***"),
    (re.compile(r"\b(Bearer|Basic)\s+[A-Za-z0-9._~+/=-]{8,}"), r"\1 ***"),
    # key=value in URLs, forms and logs
    (re.compile(r"(\b[\w-]*%s=)[^&\s\"';,]+" % SECRET_KEY, re.I), r"\1***"),
    # user:password@host in connection strings
    (re.compile(r"(\b[a-z][a-z0-9+.-]*://[^/\s:@]+:)[^@\s/]+@", re.I), r"\1***@"),
    (re.compile(r"\beyJ[\w-]+\.[\w-]+\.[\w-]+"), "***"),
    (re.compile(r"\b(\w)[\w.+-]*@([\w-]+\.[\w.-]+)"), r"\1***@\2"),
    (re.compile(r"(?<![\w-])(?:\d[ -]?){13,19}(?![\w-])"), card),
    (re.compile(r"(?<![\w+])(?:\+84|0)\d{9}(?!\w)"), "***"),
]


def mask(text):
    for pattern, replacement in PATTERNS:
        text = pattern.sub(replacement, text)
    return text


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out-dir", required=True, help="masked copies are written here; originals are kept")
    a = ap.parse_args()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.files:
        source = Path(name)
        target = out / source.name
        if target.resolve() == source.resolve():
            sys.exit(f"refusing to overwrite the original: {source}")
        try:
            text = source.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as e:
            sys.exit(f"{source}: not a readable text file ({type(e).__name__})")
        target.write_text(mask(text), encoding="utf-8")
        print(target)


if __name__ == "__main__":
    main()
