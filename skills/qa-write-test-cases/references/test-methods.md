<!-- qa-skills test-methods 2.11.0 -->
# Test methods

## By what the tester can see

| Method | Based on | Techniques | Use when |
|---|---|---|---|
| Black box | specification and behavior, no code | equivalence classes, boundaries, decision table, state transition, pairwise, use case, CRUD matrix, error guessing | always; the default for a manual tester |
| White box | source code | statement, branch (C1), condition and path coverage | the code is available; mostly unit and integration tests |
| Grey box | behavior plus parts of the inside: API, database, logs, design | black box cases checked through API, SQL and logs | a screen alone cannot show the result |

Coverage numbers come from a coverage tool of the project (coverage.py, JaCoCo, Istanbul, dotnet test with coverlet), never from reading the code. 100 percent statement coverage does not mean every branch or rule is tested.

## By level

| Level | Checks | Usually written by |
|---|---|---|
| Unit | one function or class | developer |
| Integration | modules, API with database, external service | developer and tester |
| System | the whole application end to end | tester |
| Acceptance (UAT) | business need is met | customer, business analyst |

## By goal

| Type | Question |
|---|---|
| Functional | does it do what the rule says? |
| Non-functional | performance, security, usability, accessibility, compatibility, reliability |
| Smoke | is the build worth testing? |
| Sanity | does the changed area basically work? |
| Retest | is the reported defect fixed? |
| Regression | did the change break something else? |

In a test plan name the method, level and type that are in scope, and what is left out.
