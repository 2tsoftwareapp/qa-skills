<!-- qa-skills test-data 2.11.0 -->
# <Feature> test data

| Name | Purpose (case IDs) | How it is created | Values or generator | How it is removed | Sensitive (no, masked, synthetic) | Cleanup owner |
|---|---|---|---|---|---|---|
| user_active | TC-LOGIN-005 | POST /users | unique email per run | DELETE /users/{id} | synthetic | tester |
