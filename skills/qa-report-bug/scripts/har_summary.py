#!/usr/bin/env python3
"""List the failed and slow requests of a browser HAR file, masked, to attach to a bug."""
import argparse
import base64
import json
import sys
from pathlib import Path

VERSION = "2.11.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from masking import mask
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")


def clip(text, limit):
    text = " ".join(mask(text or "").split())  # mask first: a cut value no longer matches the patterns
    return text if len(text) <= limit else text[:limit] + " ..."


def body(content):
    text = content.get("text") or ""
    if content.get("encoding") == "base64":
        kind = content.get("mimeType", "")
        if not any(word in kind for word in ("json", "text", "xml")):
            return f"({kind or 'binary'} body)"
        text = base64.b64decode(text).decode("utf-8", errors="replace")
    return text


def summarize(har, slow=None, everything=False, limit=500):
    entries = har["log"]["entries"]
    found = []
    for number, entry in enumerate(entries, 1):
        request, response = entry["request"], entry["response"]
        status, spent = response.get("status", 0), entry.get("time") or 0
        if not (everything or status >= 400 or status <= 0 or (slow is not None and spent >= slow)):
            continue
        found.append({
            "number": number, "time": entry.get("startedDateTime", ""), "method": request["method"],
            "url": clip(request["url"], 300), "status": status, "ms": round(spent),
            "request": clip((request.get("postData") or {}).get("text"), limit),
            "response": clip(body(response.get("content") or {}), limit)})
    return len(entries), found


def markdown(total, found):
    lines = [f"# Requests: {len(found)} of {total}", ""]
    for r in found:
        status = r["status"] if r["status"] > 0 else "no response"
        lines += [f"## {r['number']}. {r['method']} {r['url']} -> {status} ({r['ms']} ms)", f"- Started: {r['time']}"]
        lines += [f"- {name.title()}: `{r[name]}`" for name in ("request", "response") if r[name]]
        lines.append("")
    return "\n".join(lines)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("har")
    ap.add_argument("--slow", type=int, help="also list requests that took at least this many milliseconds")
    ap.add_argument("--all", action="store_true", help="list every request")
    ap.add_argument("--out", help="Markdown file for the result")
    a = ap.parse_args()
    try:
        har = json.loads(Path(a.har).read_text(encoding="utf-8-sig"))
        text = markdown(*summarize(har, a.slow, a.all))
        if a.out:
            Path(a.out).parent.mkdir(parents=True, exist_ok=True)
            Path(a.out).write_text(text, encoding="utf-8")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        sys.exit(f"{a.har}: not a readable HAR file ({type(e).__name__}: {e})")
    print(text)


if __name__ == "__main__":
    main()
