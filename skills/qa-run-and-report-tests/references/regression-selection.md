<!-- qa-skills regression-selection 2.10.0 -->
# Choosing regression cases

1. List what changed: tickets, commits or release notes.
2. Find what it touches: the changed screens and APIs, shared components, the same tables, permissions, batch jobs.
3. Select, in this order:

| Order | Cases |
|---|---|
| 1 | cases of the changed behavior and retests of fixed defects |
| 2 | high priority cases of touched areas |
| 3 | smoke cases of the money and login paths |
| 4 | areas with many past defects |

4. Not enough time: cut from the bottom and write what was not run and its risk in the report.

The impact is not clear (shared library, database migration, framework upgrade): run the whole suite or ask the developer.
