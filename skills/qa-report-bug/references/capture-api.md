<!-- qa-skills capture-api 2.11.0 -->
# Capturing an API or backend bug

1. Send the request so it can be repeated, keeping status and headers: `curl -i -H "X-Request-ID: qa-<date>-<n>" ... "$BASE_URL/path" > <evidence>/response.txt`. Read tokens from environment variables, never type them into the command.
2. Server log of the same minutes, filtered by that request ID when the app logs it: `docker logs --since 5m <container>`, `kubectl logs --since=5m <pod>`, or the log file.
3. The row before and after: `uv run <skill-dir>/../../tools/qa/db_query.py` with a read-only account.
4. Mask all files: `mask_evidence.py`.

Put the `curl` command, with variable names, under Steps. Never read production logs.

Use a test account and test data: a video cannot be masked. Keep everything in `3-output/evidence/` (ignored by git) and list each file in the Evidence table with its time.
