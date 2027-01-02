#!/usr/bin/env python3
"""Record the screen and the log of an Android device or an iOS Simulator while a bug is reproduced.

Start it, reproduce, then run 'record_device.py stop --out-dir <same folder>' (or press Ctrl+C).
The video cannot be masked; the log is.
"""
import argparse
import json
import signal
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "tools" / "qa"))
from masking import mask  # noqa: E402

VERSION = "2.10.0"
SEGMENT = 180  # the longest video `adb shell screenrecord` makes
STOP, RUNNING = "stop-recording", ".recording"


def record(platform, out_dir, device=None, seconds=None, app=None,
           popen=subprocess.Popen, run=subprocess.run, sleep=time.sleep, clock=time.monotonic):
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    if (out / RUNNING).exists():
        raise ValueError(f"a recording is already running in {out} (delete {RUNNING} if it is not)")
    android = platform == "android"
    adb = ["adb", *(["-s", device] if device else [])]
    if android:
        log_command = [*adb, "logcat", "-v", "threadtime", "-T", "1"]
    else:
        log_command = ["xcrun", "simctl", "spawn", device or "booted", "log", "stream", "--style", "compact"]
        if app:
            log_command += ["--predicate", f'process == "{app}"']
    raw, errors = out / "device.raw.log", out / "recorder-errors.txt"
    remote, videos, video = [], [], None
    (out / STOP).unlink(missing_ok=True)
    (out / RUNNING).touch()
    try:
        with raw.open("wb") as log_file, errors.open("wb") as error_file:
            def screen():
                if android:
                    remote.append(f"/sdcard/qa-screen-{len(remote) + 1}.mp4")
                    command = [*adb, "shell", "screenrecord", "--time-limit", str(SEGMENT), remote[-1]]
                else:
                    videos.append("screen.mp4")
                    command = ["xcrun", "simctl", "io", device or "booted", "recordVideo",
                               "--codec=h264", "--force", str(out / videos[-1])]
                return popen(command, stdout=subprocess.DEVNULL, stderr=error_file)

            log = popen(log_command, stdout=log_file, stderr=error_file)
            try:
                video, started = screen(), clock()
                end = started + seconds if seconds else None
                try:
                    while not (out / STOP).exists() and (end is None or clock() < end):
                        if video.poll() is not None:
                            # Only a full Android segment may end by itself.
                            if not android or video.returncode or clock() - started < SEGMENT - 5:
                                reason = errors.read_text(encoding="utf-8", errors="replace").strip()[-500:]
                                raise ValueError(f"screen recording stopped: {mask(reason) or 'no device?'}")
                            video, started = screen(), clock()
                        sleep(0.5)
                except KeyboardInterrupt:
                    pass
                if video.poll() is None:
                    # SIGINT makes the recorder close the file; killing it leaves a broken video.
                    if android:
                        run([*adb, "shell", "pkill", "-INT", "screenrecord"], check=False)
                    else:
                        video.send_signal(signal.SIGINT)
                    video.wait(timeout=30)
            finally:
                for process in (log, video):
                    if process and process.poll() is None:
                        process.terminate()
                        process.wait(timeout=10)
        for number, path in enumerate(remote, 1):
            videos.append(f"screen-{number}.mp4")
            run([*adb, "pull", path, str(out / videos[-1])], check=True, capture_output=True)
            run([*adb, "shell", "rm", path], check=False)
    finally:
        if raw.exists():
            text = raw.read_text(encoding="utf-8", errors="replace")
            (out / "device.log").write_text(mask(text), encoding="utf-8")
            raw.unlink()
        for name in (STOP, RUNNING):
            (out / name).unlink(missing_ok=True)
    errors.unlink(missing_ok=True)
    return {"videos": videos, "log": "device.log"}


def stop(out_dir):
    out = Path(out_dir)
    if not (out / RUNNING).exists():
        raise ValueError(f"no recording is running in {out}")
    (out / STOP).touch()
    return {"stopping": str(out)}


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")  # Windows defaults cannot print Vietnamese
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--version", action="version", version=VERSION)
    ap.add_argument("action", choices=["android", "ios", "stop"])
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--device", help="adb serial or simulator UDID")
    ap.add_argument("--seconds", type=int, help="stop by itself after this long")
    ap.add_argument("--app", help="iOS: keep only the log of this process")
    a = ap.parse_args()
    try:
        result = stop(a.out_dir) if a.action == "stop" else record(a.action, a.out_dir, a.device, a.seconds, a.app)
        print(json.dumps(result))
    except (OSError, ValueError, subprocess.SubprocessError) as e:
        sys.exit(str(e))


if __name__ == "__main__":
    main()
