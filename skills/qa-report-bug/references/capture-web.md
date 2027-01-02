<!-- qa-skills capture-web 2.11.0 -->
# Capturing a web bug

## You drive the browser
With Playwright CLI (ask before installing it; names can differ by version, check `--help`):

```
playwright-cli video-start <evidence>/session.webm
playwright-cli tracing-start
# the steps
playwright-cli console
playwright-cli requests
playwright-cli request <n>
playwright-cli tracing-stop
playwright-cli video-stop
```

The steps of the report are the commands you ran. Without it, use the browser tool's console and network reading and take a screenshot per step.

## The tester drives the browser
`uv run --with playwright <skill-dir>/scripts/record_session.py <url> --out-dir <evidence>` opens a browser (installed Google Chrome; `--channel chromium` for Playwright's own). The first time, `uv run --with playwright playwright install ffmpeg` fetches the video encoder; ask before running it. The tester reproduces and closes the window. It writes `session.webm`, `steps.md`, `console.log` and `requests.md` (failed requests) plus the masked `session.har`. Run it in the background and wait for it to end. Passwords are not written to the steps. Other typed text and everything on screen is in the video: watch it before sharing.

No Playwright: the tester records the screen, and in DevTools saves the HAR (Network tab) and the console; then `har_summary.py`.

Use a test account and test data: a video cannot be masked. Keep everything in `3-output/evidence/` (ignored by git) and list each file in the Evidence table with its time.
