# The script

Part of the skill `vlow-studio`; read `SKILL.md` first.

## Script format

```
# hook
That deep,|*OFFSET* gets slow.
_Cursor_ stays fast.

This sentence comes after a longer pause.
(pause 1.2)
This one waits another 1.2 seconds.
```

- `# name` starts a scene. Its picture lives in `scenes/name.html`.
- `(pause 1.2)` on its own line adds silence before the next sentence or scene, to give something on screen time to land. Before a new scene the picture and the last subtitle stay that much longer too. After the last sentence, use `ending` in `video.json`.
- `(pause between scenes 0.3)` above the first scene sets the silence between scenes for the whole video; without it that is 0.75 seconds. Useful for many quick scenes. `(pause 1.2)` still comes on top of it.
- One line is one sentence. `|` splits the subtitle, ideally 2–5 words per block.
- `*word*` uses accent colour 1, `_word_` accent 2. The type's skill says what they mean. They may span several words inside one block.
- Lines starting with `//` are ignored. Use them for notes: `// Question:`, `// Answer:`, `// For:`, `// Source:`, `// Simplified:`, and `// Picture:` under a line that needs its picture.
- Length in English: about 4 seconds plus 0.4 seconds per word. So 16 words for 10 seconds, 40 for 20 seconds, 140 for 1 minute. Indonesian is slower, about 0.5 to 0.6 seconds per word.
  The four seconds cover the lead-in, the gaps between sentences and the ending. This is only for a first draft: long words, commas, sentences and scenes all count, so a short script can be 3 seconds off. Run `build` right after writing, trust its number, and add or cut words by it.
  The exact length exists only after `voice`, and is usually a little shorter than the estimate, in Indonesian by up to a fifth.
  Still too long? Cut words first, then speed up the voice (`voice.rate`).
- Read it once more before showing it: a promised number ("three tricks") is really given, and every thing the words name has a picture in its scene, noted with `// Picture:`.
- The estimate follows `language`. English and Indonesian are tuned; other languages are rougher until `voice` has run.

## When the script changes

1. Edit `script.txt`, then `build`. The old voice is detached and timing falls back to the estimate until `voice` runs.
2. If `build` names a missing word, fix the `at()` in that scene.
3. Run `voice`. Only changed sentences are made again.
4. Finished clips, from any visual tool, do not follow the words by themselves: compare their seconds with `needs` and `words`, then make them again.
5. Run `check`. Do not render.

Changing word colours or the position of `|` needs no new voice.
