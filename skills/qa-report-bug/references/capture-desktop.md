<!-- qa-skills capture-desktop 2.11.0 -->
# Capturing a desktop bug

- Screen: macOS `screencapture -v -V <seconds> <evidence>/screen.mov`; Windows Win+Alt+R; Linux `ffmpeg -f x11grab -i "$DISPLAY" <evidence>/screen.mp4`. Record only the app's window when the tool allows it.
- Log: the app's log folder, and the crash report (Console.app, Windows Event Viewer, `journalctl`).
- Requests: the app's log or a proxy the tester already uses.
- Note OS version, app build and screen scale.

Use a test account and test data: a video cannot be masked. Keep everything in `3-output/evidence/` (ignored by git) and list each file in the Evidence table with its time.
