"""Ask Claude Code each prompt of triggers.json and report which skill it loads first.

Uses your Claude account. Only this plugin and the built-in skills are visible to the run.
Usage: python3 evals/run_triggers.py
"""
import json
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def ask(item):
    """(item, skill name or None, error text)"""
    with tempfile.TemporaryDirectory() as folder:
        done = subprocess.run(
            ["claude", "-p", item["prompt"], "--plugin-dir", str(ROOT), "--setting-sources", "project",
             "--strict-mcp-config", "--tools", "Skill", "--allowedTools", "Skill", "--max-turns", "2",
             "--output-format", "stream-json", "--verbose"],
            cwd=folder, capture_output=True, encoding="utf-8", timeout=240, check=False)
    used, finished, error = [], False, done.stderr.strip()[-300:]
    for line in done.stdout.splitlines():
        message = json.loads(line)
        if message.get("type") == "assistant":
            used += [c["input"].get("skill", "") for c in message["message"]["content"]
                     if c.get("type") == "tool_use" and c["name"] == "Skill"]
        if message.get("type") == "result":
            # Stopping at the turn limit is expected once the skill has been chosen.
            finished = not message.get("is_error") or message.get("subtype") == "error_max_turns"
            error = str(message.get("result") or message.get("subtype"))[:300]
    return item, used[0].split(":")[-1] if used else None, "" if finished else error or "no result"


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    items = json.loads((ROOT / "evals/triggers.json").read_text(encoding="utf-8"))
    with ThreadPoolExecutor(4) as pool:
        results = list(pool.map(ask, items))
    passed = 0
    for item, got, error in results:
        ok = not error and got == item["skill"]
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'} {item['skill']} -> {got} | {item['prompt']} {error}")
    print(f"{passed}/{len(results)}")
    sys.exit(passed != len(results))


if __name__ == "__main__":
    main()
