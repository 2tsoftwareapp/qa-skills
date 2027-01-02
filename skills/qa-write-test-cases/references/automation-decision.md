<!-- qa-skills automation-decision 2.10.0 -->
# Manual or automated

Automate when most answers are yes:

| Question | If no |
|---|---|
| Run again every release? | keep manual |
| Behavior and screen stable for the next weeks? | keep manual for now |
| Result checkable without human judgment? | keep manual |
| Failure costly for users, money or compliance? | low priority |
| Can the test create its own data? | solve data first |

Layer: use the lowest layer that can observe the rule. Business rules go to `api` (API plus database check). Use `ui` only for critical journeys or behavior that exists only on screen. Layout, wording and exploratory checks stay `manual`.
