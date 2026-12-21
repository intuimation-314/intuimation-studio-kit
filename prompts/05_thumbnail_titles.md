# Prompt 5: thumbnail + titles

Video: {{TITLE OR TOPIC}}. One-line honest summary: {{...}}

Give
1. Five title options, under 60 characters, searchable, plain English. The title should add to the
   thumbnail, not repeat it. Mark the honest one and the curiosity one.
2. Three thumbnail concepts as `thumbnail:` blocks for studio.yaml (template, 3-6 words in `lines` with
   colour roles, optional `equation`, a `plot` that shows the real maths, `mascot` with an expression that
   matches the tone: skeptical for "did it really?", amazed for a reveal, determined for a how-to).
3. Pair each thumbnail with a title and say which pair to A/B test first.
Output them ready to paste into studio.yaml: the concepts as a `thumbnails:` list (`name: a`, `b`, `c`;
each entry overrides only what differs from `thumbnail:`), and the titles as
`publish: titles: [{title: ..., thumbnail: a}, ...]`. Then run `istudio thumbnail` and look at each PNG.
No clickbait that the video does not answer.
