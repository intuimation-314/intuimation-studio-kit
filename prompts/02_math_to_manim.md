# Prompt 2: one part's maths -> a Manim scene plan

Here is part {{N}} of the script (narration + on-screen notes) and its beat times from `istudio beats`:

{{PASTE THE PART}}
{{PASTE THE BEATS FOR THIS PART}}

Turn it into a scene plan the Manim code will follow. For each beat (planned time):
- the sentence being spoken,
- exactly what appears, moves or changes (objects, colours by role: primary/accent/warn/good/dim),
- the animation and its run time (it must finish before the next beat; leave 0.2 s spare),
- any sound cue that carries meaning (ding, chime, stamp, buzz, boing, womp, rise; most pops are automatic),
- every number that appears, with how the code computes it.

Rules
- One idea per beat. The thing being spoken about appears *as* it is said, not before.
- Prefer graphs on `grid_axes` (equal scale, square grid) over decoration.
- Use the mascots at most once per part (MuBot asks, NablaBot acts), then they leave.
- Nothing within 0.5 units of the frame edge; labels never overlap curves or each other.
- If a beat is too dense to finish in time, say so and suggest splitting the sentence.
