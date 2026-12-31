# Automation Decision Matrix

Use this matrix when deciding whether to automate a flow and at which layer.

| Question                              | Prefer Automate (API)     | Keep Manual              |
|---------------------------------------|---------------------------|--------------------------|
| Repeated every release?               | Yes                       | No                       |
| UI stable for the next few weeks?     | Yes                       | No                       |
| Same logic available via API + DB?    | Yes                       | UI only if required      |
| High business or compliance impact?   | Yes                       | Lower priority           |
| Independent test data possible?       | Yes                       | Fix data first           |

## Process

1. Score the flow against each question.
2. Prefer API + SQL whenever the same logic can be verified without the UI.
3. Automate UI only for critical journeys that cannot be fully covered by API.
4. Keep exploratory and unstable flows manual.

## Target outcome

- Majority of automated checks at the API layer.
- UI suite remains thin and stable.
- Full regression finishes in under 30 minutes.
