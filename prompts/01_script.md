# Prompt 1: topic -> narration script

You are writing a narration script for a {{LENGTH, e.g. 12-15}} minute math/ML explainer video for the
channel {{CHANNEL}}, animated in Manim. Follow the attached narration style (style/narration.md).

Topic: {{TOPIC}}
Audience: {{e.g. curious viewers with high-school algebra; no calculus assumed}}
Angle / why now: {{e.g. a recent result, a common confusion, a personal favourite}}
Must include: {{facts, results, people, dates that must appear}}

Requirements
1. Split into 6-10 parts. For each part give: a heading with a planned time range, an **On screen**
   note (what is drawn, in order, with every number to compute), and the **Narration** (word for word,
   as it will be spoken).
2. Hook first (20-40 s): one opening move from the style guide, then why it matters, then the plan.
3. First principles: derive every rule on screen with algebra before using it. Work small real numbers
   by hand before the general formula. Build, break, fix.
4. No analogies that need translating (hikers, fog, coin flips). Show the real graph or the real algebra.
5. Every claim about the world (people, dates, results) must be checkable; list sources at the end.
6. Honest status: say plainly what is proven, what is not, and what is your opinion.
7. Close with the one-paragraph recap, the open question, a comment prompt, the sign-off.
8. About 155 words per minute. Short spoken sentences.

Output the narration of each part also as a separate plain-text block so it can be saved as
`script/pNN_name.txt` (narration only, no headings or notes).
