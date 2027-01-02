<!-- qa-skills flaky-tests 2.11.0 -->
# Flaky test diagnosis

Run the one test 10 times (`--repeat-each=10` in Playwright, a loop elsewhere), then alone and with the suite.

| Symptom | Likely cause | Fix |
|---|---|---|
| Fails only with other tests | shared data or account | unique data per test |
| Fails only in CI | slower machine, screen size, time zone | wait on state, set viewport and zone |
| Element not found sometimes | rendered after data loads | wait for the data or response |
| Click has no effect | element moving or covered | wait for enabled and stable state |
| Fails near midnight or month end | date logic | fix the clock in the test |
| Passes on retry | real race in test or app | read the trace before blaming the test |

Never add retries to hide a failure. A race in the app is a bug.
