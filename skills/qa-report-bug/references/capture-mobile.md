<!-- qa-skills capture-mobile 2.11.0 -->
# Capturing a mobile bug

`python3 <skill-dir>/scripts/record_device.py android --out-dir <evidence>` (or `ios` for the iOS Simulator) records the screen and the device log. Run it in the background, reproduce, then `python3 <skill-dir>/scripts/record_device.py stop --out-dir <evidence>` and wait for it to end.

- `--device <serial or udid>` when several are connected; `--seconds <n>` stops by itself.
- Android needs `adb`. Videos come in pieces of 180 seconds (`screen-1.mp4`, `screen-2.mp4`), with a short gap between them.
- `--app <process name>` keeps only that app's iOS log. For Android, filter `device.log` by the app's tag or process ID.
- A real iPhone: record with QuickTime or on the device, take the log from Console.app or Xcode.
- Requests: the app's own log, or a proxy the tester already uses. Do not install certificates on a device without asking.

Write down device model, OS version and app build. The tester does the taps; match their steps to the log by time.

Use a test account and test data: a video cannot be masked. Keep everything in `3-output/evidence/` (ignored by git) and list each file in the Evidence table with its time.
