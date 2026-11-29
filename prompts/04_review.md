# Prompt 4: review a rendered part

Attached: the contact sheet `build/check/partNN.png` (8 frames with timestamps) and the render log lines
starting with LATE.

Check, and list concrete fixes (file, line, change):
1. Anything clipped by the frame edge, overlapping labels, text on top of curves, unreadable sizes.
2. Is each frame showing what the narration says at that time? (Compare with the beats.)
3. LATE beats: which animation ran long; shorten it or split the beat.
4. Mascots: still blinking, not in every frame, expression fits the line.
5. Colour roles: one accent at a time; warn only for wrong/diverging; good only for results.
6. Numbers on screen: computed, consistent with the narration.
Then give the edited code.
