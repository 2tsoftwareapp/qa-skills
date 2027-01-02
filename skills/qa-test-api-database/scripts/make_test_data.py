#!/usr/bin/env python3
"""Print boundary, invalid and unique values for one field as JSON."""
import argparse
import json
import sys
import uuid


VERSION = "2.10.0"


def text_values(low, high):
    values = [("empty", "", low == 0), ("spaces only", " " * max(low, 1), None)]
    for n in sorted({low - 1, low, low + 1, high - 1, high, high + 1}):
        if n > 0:
            values.append((f"length {n}", "a" * n, low <= n <= high))
    size = min(max(low, 8), high)
    for label, unit in [("vietnamese", "Đặng Thị Hương "), ("emoji", "😀"), ("quote", "O'Brien \"x\" "),
                        ("html", "<b>x</b> "), ("sql-like", "' OR '1'='1 ")]:
        values.append((label, (unit * size)[:size], None))
    return values


def int_values(low, high):
    return [(f"value {n}", n, low <= n <= high) for n in sorted({low - 1, low, low + 1, 0, high - 1, high, high + 1})]


def email_values(_low, _high):
    tag = uuid.uuid4().hex[:8]
    return [("valid unique", f"qa-{tag}@example.test", True), ("plus address", f"qa+{tag}@example.test", True),
            ("upper case", f"QA-{tag}@EXAMPLE.TEST", None), ("no at sign", f"qa-{tag}.example.test", False),
            ("no domain", f"qa-{tag}@", False), ("space inside", f"qa {tag}@example.test", False),
            ("surrounding spaces", f"  qa-{tag}@example.test  ", None)]


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("kind", choices=["text", "int", "email"])
    ap.add_argument("--min", type=int, default=1)
    ap.add_argument("--max", type=int, default=255)
    a = ap.parse_args()
    if a.min > a.max or (a.max > 1_000_000 and a.kind == "text"):
        sys.exit("need min <= max, and max <= 1000000 for text")
    make = {"text": text_values, "int": int_values, "email": email_values}[a.kind]
    # valid: true or false from the limits given; null means the spec has to decide.
    print(json.dumps([{"case": c, "value": v, "valid": ok} for c, v, ok in make(a.min, a.max)],
                     indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
