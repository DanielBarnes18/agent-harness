# Gestures

Use an existing accessible drawer or sheet component before you write one.

**Pointer down:** the element follows the pointer 1:1. No easing or spring. Write `transform` on the element itself. No framework state per move event. Resist past the limits instead of a hard stop. Use pointer capture. Ignore extra fingers. Set `touch-action` so scroll still works.

**Release:** a spring that starts with the release velocity. Decide the result from position and velocity, so a quick flick dismisses. The user can grab it again mid-flight.

Give a single-pointer alternative for every gesture.
