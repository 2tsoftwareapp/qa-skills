<!-- qa-skills blind-review 2.11.0 -->
# Blind review

Every review of test cases is blind, whether a sub-agent, a new session, a colleague or you do it. Blind means the reviewer writes what should be tested from the source alone, before seeing the cases or the author's reasoning.

## What the reviewer may see

| Phase | Allowed | Not allowed |
|---|---|---|
| 1, independent list | `1-input/`, the spec or ticket, the running app | `testcases.md`, `analysis.md`, the chat, who wrote the cases, the author's summary or doubts |
| 2, compare | phase 1 list, then `testcases.md` | changing the phase 1 list |

## Steps

1. Phase 1: list each condition in `2-process/review.md` with its source line, the expected result and a priority. A condition the source does not decide is a question.
2. Save the list. It is frozen from here.

Asked only to review existing cases or a file of cases: start here. Do not open, read or import the cases, and do not write an analysis, until the list is saved.
3. Phase 2: open the cases and compare both ways: condition without a case, case without a source, different expected result, result nobody can observe, duplicate, different priority or layer.
4. The author answers each finding: fixed, rejected with the source line, or question. Do not delete a finding.

## Who reviews

| Reviewer | How to keep it blind |
|---|---|
| Sub-agent (required when the harness can delegate) | A new agent with a fresh context, not a copy of this conversation. Give it only the paths of the source and this file, and tell it not to open `2-process/` in phase 1. Do not pass the cases, the analysis, your reasoning or what you expect it to find. It returns the phase 1 list, you save it, and only then give it the cases. |
| New session or colleague | Same: hand over the source first, the cases after the list is saved. |
| Yourself (only without delegation) | Write the phase 1 list before the analysis and the cases exist. You still write the cases knowing the list, so record `self, limited independence`: agreement with yourself is weak evidence. If you already saw the cases, the review is not blind: say so in `review.md`. |

The reviewer only reads; the author is the only one who edits the cases. With several features in parallel, each worker writes inside its own feature folder.
