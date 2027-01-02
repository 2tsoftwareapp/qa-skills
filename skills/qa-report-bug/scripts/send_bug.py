#!/usr/bin/env python3
"""Create a Redmine or Jira issue from a bug report file. Prints what it would send unless --send is given."""
import argparse
import base64
import json
import os
import re
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import quote, urlsplit

VERSION = "2.10.0"
IMAGES = {".png", ".jpg", ".jpeg", ".bmp", ".tif", ".tiff", ".webp", ".gif"}
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
try:
    from http_safe import OPENER
    from masking import mask
except ImportError:
    sys.exit("shared tools not found: install the tools/qa folder next to the skills folder")

SENT = re.compile(r"^- Tracker: (\S+)", re.M)


def issue(path):
    """Title and body of a bug report, masked."""
    text = Path(path).read_text(encoding="utf-8")
    sent = SENT.search(text)
    if sent:
        raise ValueError(f"already sent: {sent.group(1)}")
    title = re.search(r"^# (.+)$", text, re.M)
    if not title or "<" in title.group(1):
        raise ValueError("the report needs a filled '# title' line")
    text = re.sub(r"^<!-- .*? -->\n", "", text)
    return mask(title.group(1).strip())[:255], mask(text)


def markup(text, style):
    """Markdown headings, inline code, bold and tables in Jira wiki ("jira") or Redmine Textile ("textile")."""
    if style == "markdown":
        return text
    lines = []
    for line in text.splitlines():
        if re.fullmatch(r"\|[ :|-]+\|", line.strip()):
            if lines and lines[-1].startswith("|"):  # the row above is the table header
                bar = "||" if style == "jira" else "|_."
                cells = [c.strip() for c in lines[-1].strip("|").split("|")]
                lines[-1] = bar + bar.join(cells) + ("||" if style == "jira" else "|")
            continue
        heading = re.match(r"(#{1,6}) (.*)", line)
        if heading:
            line = f"h{len(heading.group(1))}. {heading.group(2)}"
        else:
            line = re.sub(r"^(\s*)\d+\. ", r"\1# ", line)
        line = re.sub(r"`([^`]+)`", r"{{\1}}" if style == "jira" else r"@\1@", line)
        lines.append(re.sub(r"\*\*([^*]+)\*\*", r"*\1*", line))
    return "\n".join(lines)


def payload(tracker, project, title, body, issue_type="Bug"):
    if tracker == "redmine":
        return "/issues.json", {"issue": {"project_id": project, "subject": title, "description": body}}
    return "/rest/api/2/issue", {"fields": {"project": {"key": project}, "summary": title, "description": body,
                                            "issuetype": {"name": issue_type}}}


def check_url(url):
    u = urlsplit(url)
    if u.scheme != "https" and not (u.scheme == "http" and u.hostname in ("localhost", "127.0.0.1", "::1")):
        raise ValueError("the tracker URL must use https")
    return url.rstrip("/")


def auth(tracker, token, user=None):
    if tracker == "redmine":
        return {"X-Redmine-API-Key": token}
    if user:  # Jira Cloud: e-mail and API token
        return {"Authorization": "Basic " + base64.b64encode(f"{user}:{token}".encode()).decode()}
    return {"Authorization": f"Bearer {token}"}  # Jira Server and Data Center


def attachment(path):
    """(name, bytes, masked). Text files are masked; other files are sent as they are."""
    data = Path(path).read_bytes()
    name = re.sub(r'[\r\n"\\]', "_", Path(path).name)
    try:
        if b"\x00" not in data:
            return name, mask(data.decode("utf-8")).encode(), True
    except UnicodeDecodeError:
        pass
    return name, data, False


def unreviewed(files):
    """Binary files that no script can mask: videos, traces, archives. Images have mask_evidence.py."""
    return [name for name, _, masked in files if not masked and Path(name).suffix.lower() not in IMAGES]


def multipart(name, data):
    boundary = uuid.uuid4().hex
    head = (f'--{boundary}\r\nContent-Disposition: form-data; name="file"; filename="{name}"\r\n'
            "Content-Type: application/octet-stream\r\n\r\n")
    return head.encode() + data + f"\r\n--{boundary}--\r\n".encode(), f"multipart/form-data; boundary={boundary}"


def send(base, path, data, headers, content_type="application/json"):
    body = data if isinstance(data, bytes) else json.dumps(data).encode()
    request = urllib.request.Request(base + path, data=body, method="POST",
                                     headers={"Content-Type": content_type, **headers})
    try:
        with OPENER.open(request, timeout=30) as response:
            return json.loads(response.read() or b"null")
    except urllib.error.HTTPError as e:
        detail = mask(e.read().decode("utf-8", errors="replace"))[:500]
        raise ValueError(f"the tracker answered {e.code}: {detail}") from None


def variable(name):
    value = os.environ.get(name or "")
    if not value:
        raise ValueError(f"environment variable {name} is not set")
    return value


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("bug_file")
    ap.add_argument("--to", choices=["redmine", "jira"], required=True)
    ap.add_argument("--project", required=True, help="Redmine project identifier or Jira project key")
    ap.add_argument("--url-env", required=True, help="name of the variable with the tracker URL")
    ap.add_argument("--token-env", help="name of the variable with the API key or token")
    ap.add_argument("--user-env", help="Jira Cloud: name of the variable with the account e-mail")
    ap.add_argument("--issue-type", default="Bug", help="Jira issue type")
    ap.add_argument("--format", choices=["markdown", "textile"], default="textile", help="Redmine text formatting")
    ap.add_argument("--attach", action="append", default=[], metavar="FILE", help="file to attach, repeatable")
    ap.add_argument("--reviewed", action="store_true", help="someone watched or opened the videos, traces and archives")
    ap.add_argument("--send", action="store_true", help="create the issue; without it nothing is sent")
    a = ap.parse_args()
    try:
        title, text = issue(a.bug_file)
        text = markup(text, "jira" if a.to == "jira" else a.format)
        path, data = payload(a.to, a.project, title, text, a.issue_type)
        base = check_url(variable(a.url_env))
        files = [attachment(f) for f in a.attach]
        if not a.send:
            print(f"NOT SENT. Would POST to {base}{path}\n" + json.dumps(data, ensure_ascii=False, indent=2))
            for name, content, masked in files:
                note = "text, masked" if masked else "NOT masked: check it, mask images with mask_evidence.py first"
                if name in unreviewed(files):
                    note = "NOT masked: watch or open it, then send needs --reviewed"
                print(f"Attachment {name} ({len(content)} bytes, {note})")
            return
        if unreviewed(files) and not a.reviewed:
            raise ValueError(f"{', '.join(unreviewed(files))} cannot be masked: watch or open it, then add --reviewed")
        headers = auth(a.to, variable(a.token_env), variable(a.user_env) if a.user_env else None)
        if a.to == "redmine" and files:  # Redmine takes the files first and links them by token
            data["issue"]["uploads"] = [
                {"token": send(base, f"/uploads.json?filename={quote(name)}", content, headers,
                               "application/octet-stream")["upload"]["token"], "filename": name}
                for name, content, _ in files]
        answer = send(base, path, data, headers)
        url = f"{base}/issues/{answer['issue']['id']}" if a.to == "redmine" else f"{base}/browse/{answer['key']}"
        with Path(a.bug_file).open("a", encoding="utf-8") as f:
            f.write(f"\n- Tracker: {url}\n")
        if a.to == "jira":  # after the link is saved, so a failed upload cannot create a second issue
            for name, content, _ in files:
                body, content_type = multipart(name, content)
                try:
                    send(base, f"/rest/api/2/issue/{answer['key']}/attachments", body,
                         {**headers, "X-Atlassian-Token": "no-check"}, content_type)
                except (OSError, ValueError) as e:
                    raise ValueError(f"created {url} but {name} was not attached, add it by hand: {e}") from None
    except (OSError, ValueError, KeyError, TypeError) as e:
        sys.exit(str(e))
    print(f"created {url}")


if __name__ == "__main__":
    main()
