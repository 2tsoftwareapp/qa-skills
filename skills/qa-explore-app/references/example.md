<!-- qa-skills example 2.10.0 -->
# Example session

Charter: Explore login with unusual passwords and repeated submits to find wrong lock counting. 30 min.

| Time | Action and data | Observed | Kind |
|---|---|---|---|
| 09:02 | password of 64 characters | accepted | ok |
| 09:07 | emoji password, 8 characters | accepted, login works | ok |
| 09:12 | double click Login with a wrong password | counter went up by 2 | bug? |
| 09:20 | 5 wrong tries, then the right password | signed in | bug? |

Not covered: unlock flow (spec does not describe it).
