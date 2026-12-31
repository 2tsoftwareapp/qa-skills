#!/usr/bin/env python3
"""Mask passwords, tokens, cookies, emails, phone and card numbers in text, JSON, log or HAR files.

Pattern based: read the result before sharing it. Images are not processed.
"""
import argparse
import re
import sys
from pathlib import Path

from masking import mask

VERSION = "2.3.0"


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
