<!-- qa-skills heuristics 2.11.0 -->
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
| Mobile | background and return, rotate, deny a permission, switch network |
| Accessibility | keyboard only, visible focus, labels, contrast |

Tours, one per session: money path (what earns or costs money), interrupted user, first-time user, data lifecycle (create, edit, export, delete).

## SFDIPOT: what to cover

Structure (what it is made of), Function (what it does), Data (what it processes), Interfaces (how it connects), Platform (what it depends on), Operations (how people really use it), Time (timing, order, dates).

## FEW HICCUPPS: why is this a bug?

A behavior is suspect when it is inconsistent with: Familiar problems, Explainability, the World, History of the product, Image of the company, Comparable products, Claims (spec, help, ads), User desires, the Product itself, its Purpose, Statutes and standards. Name the one that applies in the note.

Stop a thread when three tries show nothing new. Write what you saw, not what you assume.
