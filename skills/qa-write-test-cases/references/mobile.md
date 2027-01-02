<!-- qa-skills mobile 2.10.0 -->
# Mobile testing

Record device, OS version, app build and network with every result.

| Area | Try |
|---|---|
| Install | fresh install, update over the old version with data, uninstall and reinstall |
| Permissions | deny, allow once, revoke in settings while the app runs |
| Lifecycle | background and return, lock screen, call or notification during an action, process killed by the system |
| Network | offline, slow, switch between Wi-Fi and mobile data during a request |
| Screen | small and large device, rotation, notch, keyboard covering fields, large system font |
| Input | back gesture or button, double tap, paste, another keyboard |
| Links and push | deep link when logged out, open from a notification when closed |

Devices: pick from the users' analytics or ask the team; at least the oldest supported OS and the most common device. An emulator does not show real performance, camera, push or biometrics.

Automation: use what the project has (Appium, Maestro, Espresso, XCUITest) and ask before adding one.
