#!/usr/bin/env python3
"""Send the requests of a JSON check file, compare status and fields, save a masked transcript.

The base URL and secrets come from environment variables. In the check file, ${NAME} is replaced
by the variable NAME and ${unique} by a value that is new for every run.
"""
import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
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


def expand(value, variables):
    if isinstance(value, dict):
        return {k: expand(v, variables) for k, v in value.items()}
    if isinstance(value, list):
        return [expand(v, variables) for v in value]
    if not isinstance(value, str):
        return value
    whole = re.fullmatch(r"\$\{(\w+)\}", value)
    if whole and whole.group(1) in variables:
        return variables[whole.group(1)]  # keep numbers and booleans as they are

    def repl(m):
        if m.group(1) not in variables:
            raise ValueError(f"variable {m.group(1)} is not set")
        return str(variables[m.group(1)])

    return re.sub(r"\$\{(\w+)\}", repl, value)


def field(body, dotted):
    for part in dotted.split("."):
        body = body[int(part)] if isinstance(body, list) else body[part]
    return body


def send(base, request, timeout):
    body = request.get("body")
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json", **request.get("headers", {})}
    req = urllib.request.Request(base.rstrip("/") + request["path"], data=data, headers=headers,
                                 method=request.get("method", "GET"))
    try:
        with urllib.request.urlopen(req, timeout=timeout) as response:
            status, raw = response.status, response.read()
    except urllib.error.HTTPError as e:
        status, raw = e.code, e.read()
    text = raw.decode("utf-8", errors="replace")
    try:
        return status, json.loads(text)
    except ValueError:
        return status, text


def run(checks, base, timeout=10):
    variables = {**os.environ, "unique": uuid.uuid4().hex[:8]}
    results = []
    for check in checks:
        entry = {"id": check["id"], "passed": False, "problems": []}
        try:
            request = expand(check["request"], variables)
            entry["request"] = request
            status, body = send(base, request, timeout)
            entry["response"] = {"status": status, "body": body}
            expected = expand(check["expect"], variables)
            if status != expected["status"]:
                entry["problems"].append(f"status {status}, expected {expected['status']}")
            for path, value in expected.get("fields", {}).items():
                try:
                    actual = field(body, path)
                except (KeyError, IndexError, TypeError, ValueError):
                    entry["problems"].append(f"field {path} missing")
                    continue
                if actual != value:
                    entry["problems"].append(f"field {path} is {actual!r}, expected {value!r}")
            for name, path in check.get("save", {}).items():
                variables[name] = field(body, path)
        except (OSError, ValueError, KeyError, IndexError, TypeError) as e:
            entry["problems"].append(f"{type(e).__name__}: {e}")
        entry["passed"] = not entry["problems"]
        results.append(entry)
    return results


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("check_file")
    ap.add_argument("--base-url-env", required=True, help="name of the variable with the base URL")
    ap.add_argument("--out", help="file for the masked transcript")
    a = ap.parse_args()
    base = os.environ.get(a.base_url_env)
    if not base or not base.startswith(("http://", "https://")):
        sys.exit(f"{a.base_url_env} must hold an http(s) URL")
    results = run(json.loads(Path(a.check_file).read_text(encoding="utf-8")), base)
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"] + "".join(f"\n  {mask(p)}" for p in r["problems"]))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(mask(json.dumps(results, indent=2, ensure_ascii=False)), encoding="utf-8")
    sys.exit(not all(r["passed"] for r in results))


if __name__ == "__main__":
    main()
