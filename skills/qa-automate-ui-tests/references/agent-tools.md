<!-- qa-skills agent-tools 2.10.0 -->
# Browser tools for agents (optional)

Check the Playwright version of the project first; these need a recent release. Ask before installing anything.

| Tool | Use | Setup |
|---|---|---|
| Playwright CLI | drive the page from a coding agent to read locators and reproduce steps | `npm install -g @playwright/cli@latest`, then `playwright-cli install --skills` ([repository](https://github.com/microsoft/playwright-cli)) |
| Playwright MCP | the same through MCP; for coding agents Microsoft suggests the CLI as more token-efficient | [repository](https://github.com/microsoft/playwright-mcp) |
| Playwright Test Agents | planner writes a plan, generator writes tests, healer repairs failing ones | `npx playwright init-agents --loop=claude` (also `vscode`, `opencode`; the flag for Codex is not verified and Antigravity is not listed); see the [documentation](https://playwright.dev/docs/test-agents) |

## Rules

- Generated and healed tests are reviewed blind: from the case (steps and expected result) write the assertions you expect, then open the test. The reviewer does not read the generator's log or explanation first.
- A healer change that removes or weakens an assertion, or skips a test, is treated as a possible defect until a person confirms otherwise.
- A test written by a tool follows the same locator, page object and case ID rules as any other.
