#!/usr/bin/env python3
"""Open a browser, let the tester reproduce a bug, and keep video, steps, console and requests.

Run with: uv run --with playwright record_session.py <url> --out-dir <evidence>. Close the window to finish.
The video cannot be masked; the text files are.
"""
import argparse
import json
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
from masking import mask  # noqa: E402

VERSION = "2.11.0"

# Runs in every page. Values of password-like fields never leave the page.
LISTENER = """
(() => {
  const secret = /passw|token|secret|card|cvv|cvc|otp|\\bpin\\b/i;
  const name = el => (el.getAttribute('aria-label') || (el.labels && el.labels[0] && el.labels[0].innerText)
    || (['submit', 'button'].includes(el.type) && el.value) || (!el.matches('input,select,textarea') && el.innerText)
    || el.placeholder || el.name || el.id || el.tagName.toLowerCase()).trim().replace(/\\s+/g, ' ').slice(0, 60);
  const send = text => window.qaStep && window.qaStep(text);
  addEventListener('click', e => {
    const el = e.target.closest('a,button,input,select,textarea,summary,[role],[onclick]') || e.target;
    if (el.matches('select,textarea,input:not([type=button]):not([type=submit]):not([type=reset])')) return;
    send(`click "${name(el)}"`);
  }, true);
  addEventListener('change', e => {
    const el = e.target;
    if (el.type === 'checkbox' || el.type === 'radio') return send(`${el.checked ? 'check' : 'uncheck'} "${name(el)}"`);
    if (el.tagName === 'SELECT') return send(`choose "${el.selectedOptions[0]?.text}" in "${name(el)}"`);
    if (el.type === 'password' || secret.test(`${el.name} ${el.id} ${el.autocomplete} ${name(el)}`))
      return send(`type a hidden value into "${name(el)}"`);
    if (el.type === 'file') return send(`choose a file in "${name(el)}"`);
    send(`type "${String(el.value).slice(0, 200)}" into "${name(el)}"`);
  }, true);
  addEventListener('keydown', e => e.key === 'Enter' && e.target.matches('input') && send(`press Enter in "${name(e.target)}"`), true);
})();
"""


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def clean_har(har):
    """Cookie values have any name, so the text patterns cannot find them: blank them all first."""
    for entry in har["log"]["entries"]:
        for side in (entry["request"], entry["response"]):
            for cookie in side.get("cookies", []):
                cookie["value"] = "***"
    return mask(json.dumps(har, ensure_ascii=False, indent=1))


def record(url, out_dir, seconds=None, headless=False, channel="chrome", drive=None):
    try:
        from playwright.sync_api import Error, sync_playwright
    except ImportError:
        raise ValueError("Playwright is missing: run with 'uv run --with playwright'") from None
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    raw = out / "session.raw.har"
    steps, console, opened = [], [], []

    def watch(page):
        opened.append(page)
        page.on("console", lambda m: console.append(f"{now()} {m.type}: {m.text}"))
        page.on("pageerror", lambda e: console.append(f"{now()} pageerror: {e}"))
        page.on("framenavigated", lambda f: f == page.main_frame and f.url != "about:blank"
                and steps.append(f"{now()} open {f.url}"))

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=headless, channel=None if channel == "chromium" else channel)
            context = browser.new_context(record_video_dir=str(out), record_har_path=str(raw))
            context.expose_binding("qaStep", lambda _, text: steps.append(f"{now()} {text}"))
            context.add_init_script(LISTENER)
            context.on("page", watch)
            page = context.new_page()
            page.goto(url)
            if drive:
                drive(page)
            end = time.monotonic() + seconds if seconds else None
            while not drive and context.pages and (end is None or time.monotonic() < end):
                try:
                    context.pages[0].wait_for_timeout(300)  # also delivers the events of the page
                except Error:
                    pass  # the tester closed that tab
            context.close()  # writes the HAR and finishes the videos
            videos = []
            for number, video in enumerate((page.video for page in opened if page.video), 1):
                target = out / ("session.webm" if number == 1 else f"session-{number}.webm")
                Path(video.path()).replace(target)
                videos.append(target.name)
            browser.close()
        (out / "session.har").write_text(clean_har(json.loads(raw.read_text(encoding="utf-8"))), encoding="utf-8")
    except Error as e:
        raise ValueError(mask(str(e).split("\nCall log")[0])) from None
    finally:
        raw.unlink(missing_ok=True)  # it holds the unmasked cookies and passwords
    lines = [f"{n}. {mask(step)}" for n, step in enumerate(steps, 1)]
    (out / "steps.md").write_text("\n".join(["# Recorded steps", *lines]) + "\n", encoding="utf-8")
    (out / "console.log").write_text(mask("\n".join(console)) + "\n", encoding="utf-8")
    subprocess.run([sys.executable, str(Path(__file__).with_name("har_summary.py")), str(out / "session.har"),
                    "--out", str(out / "requests.md")], check=True, capture_output=True)
    return {"videos": videos, "files": ["steps.md", "console.log", "requests.md", "session.har"],
            "steps": len(lines), "console_lines": len(console)}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("url")
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--seconds", type=int, help="stop by itself after this long")
    ap.add_argument("--channel", default="chrome", help="installed browser (chrome, msedge) or chromium")
    ap.add_argument("--headless", action="store_true")
    a = ap.parse_args()
    try:
        print(json.dumps(record(a.url, a.out_dir, a.seconds, a.headless, a.channel)))
    except (OSError, ValueError, subprocess.CalledProcessError) as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
