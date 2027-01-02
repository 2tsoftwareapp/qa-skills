<!-- qa-skills example 2.10.0 -->
# Example: one next step

Tester: manual, 3 hours a week, verifies new users by clicking through an admin screen (about 10 minutes, daily).

Next exercise: find the request that creates a user in the network tab, then check the row with
`SELECT email, status FROM users WHERE email = ?`. Check: the values match the screen. About 40 minutes.

Backlog entry: "verify new user", api layer, 20 runs per month, 10 minutes by hand, 200 minutes saved.
