# Accessibility

Target WCAG 2.2 AA. Cite the criterion when you report a failure.

- `<button>` for actions, `<a href>` for navigation. No clickable `div`. Prefer native elements to ARIA.
- Every control has an accessible name. Every input has a visible label.
- Logical focus order. `:focus-visible` ring. Focus moves into dialogs and returns after.
- Errors: say what and how to fix, link them to the field, announce them.
- Announce async results with a live region.
- Use `disabled` only for truly unavailable controls; explain why it is unavailable.
- Respect `prefers-reduced-motion`. Give a pause for motion over 5 seconds.
- Every drag has a single-pointer alternative.
- Works at 200% zoom and 320px width.

Test: complete each flow by keyboard, then check names, roles and states.
