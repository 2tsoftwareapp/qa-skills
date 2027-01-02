<!-- qa-skills page-objects 2.10.0 -->
# Page objects

- One class per screen or large component.
- Locator order: role and accessible name, label, test id, then CSS. Avoid XPath by position.
- Methods name user intent (`login`, `addToCart`).
- No assertions inside page objects, no locators inside tests.
- No fixed sleeps; wait for a visible state or a response.
- Each test creates its own data and cleans it up, so tests can run in parallel.
- URLs and credentials come from environment variables.
