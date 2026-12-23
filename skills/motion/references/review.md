# Review motion

Report a table: Before, After, Why. One row per issue.

Block: `transition: all`; `scale(0)`; ease-in on UI; motion on keyboard or very frequent actions; no reduced-motion path; restarts when triggered again; layout properties animated without need; input blocked until an animation ends.

Then ask of each animation: what is its purpose, and would a person miss it?

Missing motion: only where content jumps, an action gives no feedback or a change of place is unclear. Reject the rest.

Words for the user's vague descriptions: stagger (items in turn), shared element (one thing moves between views), rubber band (resists past a limit), crossfade, morph, parallax, layout animation (neighbours slide to new places).
