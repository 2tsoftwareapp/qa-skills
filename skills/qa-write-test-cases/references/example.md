<!-- qa-skills example 2.10.0 -->
# Example: login

Spec: "Password 8 to 64 characters. After 5 failed logins the account is locked."

analysis.md (part):

| ID | Question | Why it matters |
|---|---|---|
| Q1 | How is a locked account unlocked? | no case can be written for recovery |
| Q2 | Does a successful login reset the counter? | changes when users get locked |

testcases.md (part):

| ID | Title | Requirement | Type | Priority | Layer | Preconditions and data | Steps | Expected result | Status |
|---|---|---|---|---|---|---|---|---|---|
| TC-LOGIN-001 | Password of 8 characters accepted | R1 | functional | high | api | new email | 1. Create the user | HTTP 201 and one user row | new |
| TC-LOGIN-003 | Password of 7 characters rejected | R1 | functional | high | api | new email | 1. Create the user | HTTP 400 and no row | new |
| TC-LOGIN-009 | Fifth failure locks the account | R2 | functional | high | api | existing user | 1. Fail 5 times<br>2. Log in with the right password | step 2 is rejected | new |
| TC-LOGIN-010 | Locked account is unlocked | R2 | functional | medium | manual | locked user | | unknown | blocked: Q1 |
