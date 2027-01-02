<!-- qa-skills compatibility-i18n 2.11.0 -->
# Compatibility and internationalization

## Compatibility
Agree the matrix first (browsers, operating systems, devices, screen widths) from real usage. Run all cases on the main combination and the critical paths on the others; use pairwise when the combinations grow.

## Internationalization and localization

| Area | Try |
|---|---|
| Text | missing translations, mixed languages, long strings cut or overlapping |
| Characters | Vietnamese accents, Japanese, emoji, right-to-left if supported: input, save, search, export |
| Formats | date, time, number, currency, name and address order of the locale |
| Time zones | user and server in different zones, day boundary, daylight saving |
| Sorting | order of accented and non-Latin text |
| Files | CSV opened in Excel keeps the characters |
