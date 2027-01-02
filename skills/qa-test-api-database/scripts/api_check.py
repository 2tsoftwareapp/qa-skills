#!/usr/bin/env python3
"""Send the requests of a JSON check file, compare status, fields, headers and text, save a masked transcript.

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
from urllib.parse import urlencode
from xml.etree import ElementTree

VERSION = "2.11.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from http_safe import OPENER
    from masking import mask
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")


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


def encode(request, folder):
    """(bytes, headers). "body" is JSON, or raw text when a non-JSON Content-Type is set.
    "form" is URL encoded; with "files" ({field: path}) it becomes multipart."""
    headers = dict(request.get("headers", {}))
    given = next((v for k, v in headers.items() if k.lower() == "content-type"), "")
    body, form, files = request.get("body"), request.get("form"), request.get("files")
    if body is not None and (form is not None or files):
        raise ValueError('use "body" or "form"/"files", not both')
    if files:
        boundary = uuid.uuid4().hex
        parts = [(k, "", str(v).encode()) for k, v in (form or {}).items()]
        parts += [(k, f'; filename="{Path(v).name}"', (folder / v).read_bytes()) for k, v in files.items()]
        data = b"".join(f'--{boundary}\r\nContent-Disposition: form-data; name="{k}"{extra}\r\n\r\n'.encode()
                        + content + b"\r\n" for k, extra, content in parts) + f"--{boundary}--\r\n".encode()
        kind = f"multipart/form-data; boundary={boundary}"
    elif form is not None:
        data, kind = urlencode(form, doseq=True).encode(), "application/x-www-form-urlencoded"
    else:
        raw = isinstance(body, str) and given and "json" not in given.lower()
        data = None if body is None else (body if raw else json.dumps(body)).encode()
        kind = "application/json"
    if not given:
        headers["Content-Type"] = kind
    return data, headers


def send(base, request, timeout, folder=Path(".")):
    data, headers = encode(request, folder)
    req = urllib.request.Request(base.rstrip("/") + request["path"], data=data, headers=headers,
                                 method=request.get("method", "GET"))
    try:
        with OPENER.open(req, timeout=timeout) as response:
            status, received, raw = response.status, response.headers, response.read()
    except urllib.error.HTTPError as e:
        status, received, raw = e.code, e.headers, e.read()
    text = raw.decode("utf-8", errors="replace")
    try:
        return status, received, json.loads(text)
    except ValueError:
        return status, received, text


def other_expectations(expected, received, body):
    """Checks for responses that are not JSON: "headers", "contains" and "xml" ({path: text})."""
    problems = []
    for name, value in expected.get("headers", {}).items():
        if str(value) not in (received.get(name) or ""):
            problems.append(f"header {name} is {received.get(name)!r}, expected to contain {value!r}")
    wanted = expected.get("contains", [])
    text = body if isinstance(body, str) else json.dumps(body, ensure_ascii=False)
    problems += [f"body does not contain {w!r}" for w in ([wanted] if isinstance(wanted, str) else wanted) if w not in text]
    if expected.get("xml"):
        try:
            root = ElementTree.fromstring(text.encode())
        except ElementTree.ParseError as e:
            return problems + [f"body is not XML: {e}"]
        for path, value in expected["xml"].items():
            found = root.find(path)
            if found is None:
                problems.append(f"xml {path} missing")
            elif (found.text or "") != str(value):
                problems.append(f"xml {path} is {found.text!r}, expected {value!r}")
    return problems


def run(checks, base, timeout=10, folder=Path(".")):
    variables = {**os.environ, "unique": uuid.uuid4().hex[:8]}
    results = []
    for check in checks:
        entry = {"id": check["id"], "passed": False, "problems": []}
        try:
            request = expand(check["request"], variables)
            entry["request"] = request
            status, received, body = send(base, request, timeout, folder)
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
            entry["problems"] += other_expectations(expected, received, body)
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
    check_file = Path(a.check_file)
    results = run(json.loads(check_file.read_text(encoding="utf-8")), base, folder=check_file.parent)
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["id"] + "".join(f"\n  {mask(p)}" for p in r["problems"]))
    if a.out:
        Path(a.out).parent.mkdir(parents=True, exist_ok=True)
        Path(a.out).write_text(mask(json.dumps(results, indent=2, ensure_ascii=False)), encoding="utf-8")
    sys.exit(not all(r["passed"] for r in results))


if __name__ == "__main__":
    main()
