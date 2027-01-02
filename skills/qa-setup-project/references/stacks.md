<!-- qa-skills stacks 2.11.0 -->
# Test commands by stack

The repository's own scripts (package.json, Makefile, CI file) win over these defaults.

| Stack | Tests usually in | Run all | Run one | JUnit XML |
|---|---|---|---|---|
| pytest | `tests/test_*.py` | `pytest` | `pytest -k <name>` | `pytest --junitxml=r.xml` |
| Jest | `*.test.ts`, `__tests__/` | `npx jest` | `npx jest -t "<name>"` | needs the `jest-junit` reporter |
| Vitest | `*.test.ts` | `npx vitest run` | `npx vitest run -t "<name>"` | `npx vitest run --reporter=junit --outputFile=r.xml` |
| Playwright | `testDir` of the config | `npx playwright test` | `npx playwright test -g "<name>"` | `PLAYWRIGHT_JUNIT_OUTPUT_NAME=r.xml npx playwright test --reporter=junit` |
| Cypress | `cypress/e2e/*.cy.ts` | `npx cypress run` | `npx cypress run --spec <file>` | `npx cypress run --reporter junit --reporter-options "mochaFile=r-[hash].xml"` |
| Maven (JUnit) | `src/test/java` | `mvn test` | `mvn test -Dtest=<Class>#<method>` | `target/surefire-reports/` |
| Gradle (JUnit) | `src/test/java` | `./gradlew test` | `./gradlew test --tests <Class>.<method>` | `build/test-results/test/` |
| .NET | `*Tests` project | `dotnet test` | `dotnet test --filter "Name~<name>"` | `--logger junit` needs the `JunitXml.TestLogger` package |
