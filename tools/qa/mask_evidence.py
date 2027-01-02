#!/usr/bin/env python3
# /// script
# requires-python = ">=3.9"
# dependencies = ["pillow>=9"]
# ///
"""Mask passwords, tokens, cookies, emails, phone and card numbers in text, JSON, log, HAR and image files.

Pattern based: read the result before sharing it. Images need tesseract and "uv run"; text that
OCR does not read stays visible, so look at every masked image.
"""
import argparse
import difflib
import subprocess
import sys
import tempfile
from pathlib import Path

from masking import mask

VERSION = "2.11.0"
IMAGES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp"}


def secret_boxes(words):
    """Boxes to hide among OCR words: [(line key, text, box)] in reading order."""
    lines = {}
    for key, word, box in words:
        lines.setdefault(key, []).append((word, box))
    hidden = []
    for line in lines.values():
        text = " ".join(w for w, _ in line)
        changed = [(a, b) for tag, a, b, _, _ in
                   difflib.SequenceMatcher(None, text, mask(text), autojunk=False).get_opcodes()
                   if tag in ("replace", "delete")]
        start = 0
        for word, box in line:
            end = start + len(word)
            if any(a < end and b > start for a, b in changed):
                hidden.append(box)
            start = end + 1
    return hidden


def mask_image(source, target, lang):
    """Black out the words that look sensitive; return how many. Metadata is not copied."""
    try:
        from PIL import Image, ImageDraw, ImageOps
    except ImportError:
        raise ValueError("images need Pillow: run this script with uv run") from None
    with Image.open(source) as opened:
        if getattr(opened, "n_frames", 1) > 1:
            raise ValueError("images with several frames are not supported")
        image = ImageOps.exif_transpose(opened).convert("RGB")
    with tempfile.TemporaryDirectory() as folder:
        large = Path(folder) / "large.png"
        image.resize((image.width * 2, image.height * 2)).save(large)  # OCR reads small screen text better
        try:
            done = subprocess.run(["tesseract", str(large), "stdout", "-l", lang, "tsv"],
                                  capture_output=True, check=False)
        except FileNotFoundError:
            raise ValueError("images need tesseract installed") from None
    if done.returncode:
        raise ValueError(f"tesseract failed: {done.stderr.decode(errors='replace').strip()[-300:]}")
    words = []
    for row in done.stdout.decode("utf-8", errors="replace").splitlines()[1:]:
        cells = row.split("\t")
        if len(cells) == 12 and cells[11].strip():
            left, top, width, height = (int(c) // 2 for c in cells[6:10])
            words.append((tuple(cells[1:5]), cells[11].strip(), (left - 2, top - 2, left + width + 2, top + height + 2)))
    boxes = secret_boxes(words)
    draw = ImageDraw.Draw(image)
    for box in boxes:
        draw.rectangle(box, fill="black")
    image.save(target)
    return len(boxes)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out-dir", required=True, help="masked copies are written here; originals are kept")
    ap.add_argument("--lang", default="eng", help="tesseract languages for images, for example vie+eng")
    a = ap.parse_args()
    out = Path(a.out_dir)
    out.mkdir(parents=True, exist_ok=True)
    for name in a.files:
        source = Path(name)
        target = out / source.name
        if target.resolve() == source.resolve():
            sys.exit(f"refusing to overwrite the original: {source}")
        if source.suffix.lower() in IMAGES:
            try:
                hidden = mask_image(source, target, a.lang)
            except (ValueError, OSError) as e:
                sys.exit(f"{source}: {e}")
            print(f"{target}  ({hidden} words hidden; look at the image before sharing it)")
            continue
        try:
            text = source.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError) as e:
            sys.exit(f"{source}: not a readable text file ({type(e).__name__})")
        target.write_text(mask(text), encoding="utf-8")
        print(target)


if __name__ == "__main__":
    main()
