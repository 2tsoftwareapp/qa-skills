<!-- qa-skills heuristics 2.3.0 -->
# Exploration heuristics

| Area | Try |
|---|---|
| Input | empty, huge, Unicode, emoji, pasted text with newlines, leading spaces |
| Navigation | back, forward, refresh, deep link while logged out |
| Timing | double submit, slow network, leave and return after session expiry |
| Concurrency | two tabs, two users on one record |
| Permissions | change the ID in the URL using a second test account |
| State | cancel halfway, retry after an error, offline then online |
| Display | small screen, 200 percent zoom, long names, other language |
| Time | time zone change, end of month, leap day |

Tours, one per session: money path (what earns or costs money), interrupted user, first-time user, data lifecycle (create, edit, export, delete).

Stop a thread when three tries show nothing new. Write what you saw, not what you assume.
