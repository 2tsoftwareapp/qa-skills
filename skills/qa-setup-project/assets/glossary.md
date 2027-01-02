<!-- qa-skills glossary 2.11.0 -->
# QA glossary

Shared by every QA document of this project. The team may change the meanings; keep the values, scripts read them.

## Bug severity (effect on users)
| Severity | Meaning |
|---|---|
| critical | data loss, security hole, money wrong, nobody can continue |
| major | main function broken, no reasonable workaround |
| minor | works with a workaround, or a rare case |
| trivial | cosmetic, wording |

## Bug priority (how soon to fix)
| Priority | When |
|---|---|
| P1 | blocks testing or release, or live users are affected |
| P2 | fix in this release |
| P3 | fix when the area is next changed |
| P4 | backlog |

## Test case priority
| Priority | When |
|---|---|
| high | main flow, money, security or data; run on every release |
| medium | common alternative or error flow |
| low | rare or cosmetic |

## Test case status
| Status | Meaning |
|---|---|
| new | not run yet |
| pass | actual result matched the expected result |
| fail | it did not match |
| blocked: <reason or question ID> | cannot be run |
| not run | skipped in this round |
| automated | covered by a test in the repository |
| retired | no longer valid; the ID is not reused |

## Metrics
| Metric | Calculation |
|---|---|
| Execution rate | (passed + failed) / cases in scope |
| Pass rate | passed / (passed + failed) |
| Requirement coverage | requirements with at least one case / requirements in scope |
| Open defects | not verified fixed, counted by severity |

Show the counts next to every percentage.
