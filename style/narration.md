# Narration style

How Intuimation videos sound, taken from the scripts of published videos ("The Riemann Hypothesis,
End to End", "The Problems AI Just Cracked", "Gradient Descent"). Use it as the default voice; change
it if your channel sounds different: replace the hook examples with lines from your own videos and the
prompts and the Claude skill will follow your voice instead.

## The voice in one line

A curious friend who has done the work explains it to you from scratch, honestly, one small step at a time.

## Rules

1. **First principles, every time.** Never state a rule you can derive on screen. Show where it comes
   from with algebra a high-school student can follow, then use it.
   *"Steepness is rise over run. The height goes from 3 squared to 3 plus h, squared ... divide by h,
   and we get 6 plus h. Now make h smaller."*
2. **No analogies that need translating.** Show the real thing on a graph instead of comparing it to
   hikers, fog, mountains or coin flips. A concrete object is fine when it *is* the maths (an egg
   carton as a 2x6 grid of numbers); a metaphor the viewer must decode is not.
3. **Start with something a ten-year-old can do,** then build. *"Let's start with something a
   ten-year-old can do. Take the numbers two, three, four, five, and cross out ..."*
4. **Small, real numbers worked by hand** before the general formula. Every number on screen is
   computed by the code that draws it.
5. **Honest about what is and isn't known.** Answer the clickable question straight away, then
   complicate it. *"So, did AI just solve it? No. ... But number theorists are calling one of these
   results the most significant AI-for-math achievement so far."*
6. **Short sentences, spoken rhythm.** Mostly under 20 words. One idea per sentence. Say "you" and "we".
7. **Signpost, don't lecture.** "Notice ...", "Here's the thing.", "Hold on to that.", "Let's find out by breaking it."
8. **Name people and dates precisely** (and check them). Spell numbers the way you will say them if you
   use text-to-speech; the aligner understands both "1847" and "eighteen forty-seven".

## Hooks (first 20-40 seconds)

Pick one opening move, then always end the hook with *why it matters* and *the plan*.

| Move | Example from a published script |
| --- | --- |
| Personal, first person | "If you're into machine learning, you've probably heard of gradient descent. It's my personal favourite algorithm. And I honestly believe it's one of the most important algorithms ever written, because it's the one that brought AI this far." |
| News cold open, exact date | "On October sixth, twenty twenty-six, OpenAI dumped seven hundred twenty-two math papers onto GitHub in one night. All written by an AI model it hasn't released. Buried in that pile was a claim about the most famous unsolved problem in mathematics." |
| A quote, then the twist | "In July 2026, a mathematician named Levent Alpöge posted this: 'Hello there, the Jacobian conjecture is false ...' And Fable? That's not a person. It's an AI model." |
| The question, answered honestly | "So, did AI just solve it? No. The Riemann hypothesis is still open, and the million-dollar prize is still unclaimed. But ..." |
| Real-world stakes | "You can point your phone at a sign in another language and read it in yours. You can search your photos for 'dog' and get every dog ... These look like completely different things. But they're built the same way." |

Then the bridge and the plan:

- "To understand why, you need to understand the problem itself. And honestly, that's the best part."
- "Here's the plan for today. First, ... Then ... And finally ..."
- "And we won't just state any of it. We'll build every piece from first principles."

## Body patterns

- **Build, break, fix.** Show the rule working, then push a knob until it fails ("make it 1.1 and
  every jump lands higher than the last ... that's called divergence"), then derive why.
- **Callback lines** tie parts together: "Hold on to that zigzag. We'll fix it later." / "Remember the zigzag?"
- **Name the term after the idea lands:** "That arrow is called the gradient." Not before.
- **One mascot beat per part at most:** a reaction or a one-line question, then they leave.

## Closings

1. Recap the whole journey in one paragraph: "So here's the whole journey. Primes look random up close,
   but smooth from far away. The zeta function turns that smoothness into zeros ..."
2. The honest status: "But the line itself is still waiting."
3. A question for the comments: "If you had to bet: will it be proved in the next ten years? Tell me in the comments."
4. Sign-off: "This is Intuimation, and I'll see you in the next one." / a tease of the next video.

## Pace

155 words per minute plans the beats (`wpm` in studio.yaml). A 10-part video is usually 13-18 minutes.
