# Motion performance

Budget: 8ms a frame on 120Hz screens. A fast laptop hides problems; check a throttled or real phone.

| Symptom | Cause and fix |
|---|---|
| Stutter | Layout properties: use `transform` |
| Jank during load or navigation | Main thread busy: move to CSS or Web Animations API |
| Drag slows as lists grow | Inherited CSS variable: set `transform` directly |
| Blur lag | Large animated blur: keep it under 20px |
| Framework re-renders per frame | Write to the element through a ref |
| Surprising motion | `transition: all`: list properties |
| Slow after long use | Leaked frames, timers, listeners, observers or GPU resources |

- Name the cause before you change code. `will-change` comes last.
- Pause work off screen with `IntersectionObserver`, and in hidden tabs.
- On unmount: cancel frames and timers, disconnect observers, remove listeners, dispose 3D resources.
- Measure before and after with the `measure-performance` skill.
