<!-- qa-skills investigation 2.10.0 -->
# Finding where it fails

1. Browser network tab: was the request sent, with what body, what status came back?
2. Response wrong: server side. Response right, screen wrong: client side.
3. Server log at the same time and request ID.
4. Database row: was the data wrong before or after the request?
5. Change one thing at a time: account, data, browser, build. Note which change makes it pass.
6. Last good build or recent change, if known.

No spec line says it is wrong: name what it is inconsistent with (the rest of the product, an earlier version, a comparable product, what the screen or help claims, a standard, what the user is trying to do) and report it as a question if unsure.

Evidence to keep: the request and response, the log lines, the row, a screenshot, the time with time zone.
