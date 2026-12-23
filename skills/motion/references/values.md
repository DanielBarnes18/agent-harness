# Values

```css
--ease-out: cubic-bezier(0.23, 1, 0.32, 1);
--ease-in-out: cubic-bezier(0.77, 0, 0.175, 1);
--ease-drawer: cubic-bezier(0.32, 0.72, 0, 1);
```

Enter and exit: ease-out. Move on screen: ease-in-out. Hover and colour: ease. Constant: linear. No ease-in on UI.

| Element | Duration |
|---|---|
| Press | 100 to 160ms |
| Tooltip, small popover | 125 to 200ms |
| Dropdown | 150 to 250ms |
| Dialog, drawer | 200 to 500ms |
| Marketing | Longer is possible |

- Stagger 30 to 80ms. Keep the total short.
- Press: scale 0.96 to 0.98. Enter from scale 0.9 to 0.97 with opacity, never 0.
- Popovers grow from their trigger. Dialogs grow from the centre.
- Spring for gestures: `{ duration: 0.5, bounce: 0.2 }`. Little or no bounce elsewhere.
- Exit by the way it entered. Exits can be faster.
- Transitions, not keyframes, for things that can be triggered again quickly.
