<!-- qa-skills failure-triage 2.10.0 -->
# Failure triage

| Class | Signs | Action |
|---|---|---|
| App defect | assertion on behavior fails the same way, reproducible by hand | bug report |
| Test script | wrong locator, stale expectation after an agreed change | fix the test |
| Test data | missing or already used record, unique constraint | fix setup |
| Environment | connection refused, 502, many unrelated failures at once | report, rerun later |
| Flaky | passes and fails on the same build | record, investigate, never count as pass |

Ask in order: did the app start and answer? Do many tests fail the same way? Does it fail alone? Can it be reproduced by hand?
