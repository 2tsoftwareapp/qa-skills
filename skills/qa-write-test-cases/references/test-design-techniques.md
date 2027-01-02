<!-- qa-skills test-design-techniques 2.11.0 -->
# Test design techniques

Pick by the shape of the rule. Examples use login: password 8 to 64 characters, account locked after 5 failures.

| Shape of the rule | Technique |
|---|---|
| A value in a range or set | equivalence classes and boundaries |
| Several conditions decide one outcome | decision table |
| Behavior depends on history | state transitions |
| Many independent options | pairwise |
| Nothing written down | error guessing, then ask |

## Equivalence classes and boundaries
Split input into classes that behave the same, take one value per class, then both edges and one step outside each.
Password length: 0, 7, 8, 9, 63, 64, 65. Expected: 7 and 65 rejected, 8 and 64 accepted.

## Decision table
| Email exists | Password right | Locked | Outcome |
|---|---|---|---|
| no | - | - | 401, same message as wrong password |
| yes | no | no | 401, failure counted |
| yes | yes | no | 200 |
| yes | any | yes | rejected |

One case per column that can occur. A column the spec does not answer is a question.

## State transitions
active -> (5th failure) -> locked -> (unlock, unknown in spec) -> active.
Cover each valid transition once, then each invalid one (log in while locked). Check the step before the limit (4 failures).

## Pairwise
Browser x role x language: cover every pair of values once, not every combination.

## Example mapping
Before writing cases for a story, sort what you know into four lists: the story, its rules, one or more concrete examples per rule, and open questions. A rule without an example is not understood yet; many questions mean the story is not ready.

## CRUD matrix
Rows are functions, columns are the data entities; mark C (create), R, U, D. An entity nobody deletes or updates is a gap to ask about. Test one full life: create, read, update, read, delete, read again.

## Checklist by input type
| Input | Try |
|---|---|
| Text | empty, spaces, max+1, Vietnamese accents, emoji, quotes, HTML |
| Number | 0, negative, decimal, very large, leading zeros |
| Date | leap day, end of month, time zone change, past, future |
| File | 0 bytes, too large, wrong type with right extension, duplicate name |
| List | empty, one item, page size, page size + 1 |
| Action | double click, back button, refresh, two tabs, expired session |

## Writing a case
Weak: "Login with wrong password works". Strong: title "Wrong password is rejected and counted"; data "existing user, password with last character changed"; expected "HTTP 401, message 'invalid credentials', failed count goes from 0 to 1".
