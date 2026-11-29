# Usage guidelines

Intuimation Studio is free to use for your own channel, your class, your company's training videos or
anything else. These guidelines say what's allowed, what to credit, and how to make videos people can trust.
They are plain-language notes, not legal advice; the licence files are what actually applies.

## What you can do

| | Code (MIT) | MuBot & NablaBot designs (CC BY-NC 4.0) | Music & sound effects you generate |
| --- | --- | --- | --- |
| Use in your videos, including monetised ones | ✅ | ✅ with credit | ✅ yours |
| Change it, fork it, build on it | ✅ | ✅ (a changed character still needs credit) | ✅ |
| Use it at work / in a paid product | ✅ keep the licence notice | ❌ not as a product's mascot or logo | ✅ |
| Sell it, or sell merchandise with it | ✅ (code only) | ❌ | ✅ |
| Make your own mascot with the code | ✅ it's yours | n/a | n/a |

**Credit.** Code: keep the `LICENSE` file in copies; a mention in your video description is appreciated
but not required. Mascots: if MuBot or NablaBot appear in your video, add a line to the description, e.g.
*"Mascots MuBot/NablaBot by Intuimation (CC BY-NC 4.0). Made with Intuimation Studio."*

**Make it yours.** Don't present your channel as Intuimation or use its name, wordmark or logo for your
channel. Run `istudio new` and set your own channel name, colours and (ideally) your own mascot:
`mascot: custom` turns any symbol (π, λ, Σ, your initial) into a character that blinks and reacts.

## Voice

- Use **your own voice**, or text-to-speech you have the rights to use.
- **Do not clone or imitate a real person's voice** without their clear permission, and never to make them
  appear to say something they didn't.
- The clean-up step removes noise and evens loudness; it does not change who is speaking.

## Images, pages and recordings

- Only use photos, screenshots, screen recordings and logos you are allowed to show. `picture()` shows a
  clearly marked placeholder until you add a file to `assets/`.
- Photos of real people: use ones you took, ones they gave you, or ones with a licence that allows it,
  and credit the source on screen or in the description.
- Web pages and papers: say on screen where they came from, and link them in the description.
- Company logos and characters from films, games or shows belong to their owners; leave them out or get permission.

## Accuracy

These are teaching videos, so being right matters more than being dramatic.

- **Compute every number on screen** in the scene code. Don't type results from memory.
- **Check every claim about the world** (who did what, when, what was proven) against a primary source,
  and list sources in the description.
- **Say what is and isn't known.** "Not proven yet" is a fine ending. A thumbnail question must be answered
  honestly in the video.
- If an AI model helped write the script or code, you are still the author: read it, check it, fix it.

## Platforms

- Follow each platform's rules on AI-generated or altered content. Animated explainers usually need no
  label, but realistic synthetic voices or people may (for example YouTube's "altered or synthetic content" setting).
- Reels and Shorts: the captions come from a transcript; read them once before posting (add fixes under `fix:`).

## Contributing

Issues and pull requests are welcome: new themes, mascots, sound effects, music moods, thumbnail
templates, widgets, and examples. Please keep examples original (no third-party images or audio) and
make sure `istudio new demo --example && cd demo && istudio render -q low` still works.
