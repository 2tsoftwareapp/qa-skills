<!-- qa-skills accessibility 2.10.0 -->
# Accessibility

Target WCAG 2.2 level AA unless the project states another.

| Check | How | Pass |
|---|---|---|
| Keyboard | use only Tab, Shift+Tab, Enter, Space, arrows, Escape | everything reachable and usable, no trap |
| Focus | watch while tabbing | visible, logical order, returns after a dialog closes |
| Names | screen reader (NVDA, VoiceOver, TalkBack) or the browser accessibility tree | every control and image has a meaningful name |
| Forms | submit empty and invalid | label per field, error says which field and how to fix it |
| Contrast | contrast checker | text 4.5:1, large text and controls 3:1 |
| Zoom and reflow | 200 percent zoom, 320 pixel width | no lost content or sideways scrolling |
| Color | view in grayscale | meaning does not depend on color alone |
| Target size | inspect small buttons | at least 24 by 24 CSS pixels or enough spacing |

Automated scanners (axe, Lighthouse) find only part of the problems: passing them is not passing accessibility. Report each finding with the success criterion number.
