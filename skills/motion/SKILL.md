---
name: motion
description: Build, review or fix animation, transitions, gestures and scroll effects, or fix janky motion. Use when anything on screen moves or should feel responsive.
---

# Motion

## Decide first

| How often seen | Motion |
|---|---|
| 100+ a day, or started by keyboard | None |
| Tens a day | 150ms or less, or none |
| Sometimes (menus, dialogs, toasts) | Standard |
| Rare (onboarding, success) | Can add delight |

Name the purpose: feedback, spatial continuity, state change, avoiding a jump, or explanation. No purpose, no animation. Removing motion is a valid fix.

## Then build

1. Reuse the project's duration and curve tokens and library.
2. Use the cheapest tool: CSS transition, `@starting-style`, CSS keyframes, Web Animations API, then a library.
3. Take exact values from [values.md](references/values.md).
4. Animate `transform` and `opacity`.
5. Ship reduced motion and hover gating in the same change.
6. Trigger it twice fast and reverse it half way. It must continue from where it is.
7. Look at it running. Slow it down to check.

## Read when needed

- Drag, swipe, sheets: [gestures.md](references/gestures.md)
- Jank, scroll effects, canvas, WebGL, leaks: [performance.md](references/performance.md)
- Audit or find opportunities: [review.md](references/review.md)
