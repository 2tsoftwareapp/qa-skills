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

VERSION = "2.4.0"
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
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


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Report 3xx as the response: following it hides the status and resends Authorization to the new host."""

    def redirect_request(self, *args):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def send(base, request, timeout):
    body = request.get("body")
    data = None if body is None else json.dumps(body).encode()
    headers = {"Content-Type": "application/json", **request.get("headers", {})}
    req = urllib.request.Request(base.rstrip("/") + request["path"], data=data, headers=headers,
                                 method=request.get("method", "GET"))
    try:
        with OPENER.open(req, timeout=timeout) as response:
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
