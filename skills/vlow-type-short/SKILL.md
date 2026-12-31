---
name: vlow-type-short
description: "The short video type: one picture fills the whole tall screen with big words above it, told by one voice. Use when the user asks for a Reel, Short or TikTok that is not an ad, a full-screen vertical video, a cartoon, a quiz, a list or a chat story, or when writing the script and scenes of a project whose \"type\" is short."
---

# Video Type: short

The workflow is in the `vlow-studio` skill. Ready-made videos of this type, to change into your own, are in `vlow-templates`.

## Quick Start

```bash
python3 studio.py new <p> template=stick-man     # from a template
python3 studio.py new <p> type=short             # from an empty page
```

## Script
- One voice, short sentences, 2–4 words per `|` block. `*word*` and `_word_` are the two highlight colours.
- One picture per sentence. The first picture is already there before the first word.

## Picture
- The area is 1080×1920 in every size. In a wide video it stands on the right with the words beside it.
- Words sit at 290–580. Keep faces, text and important events between 560 and 1248, and text left of 888. Below and to the right of that the app's buttons and caption cover the picture, so put ground, tables and legs there. In 3D, `vlow-camera` does this by itself.
- Does the picture itself need the top, such as a chat or a headline? Move the words of that scene: `#chat-subtitle { top: 1080px; }`, or hide them when the picture already shows every word: `#chat-subtitle { display: none; }`.
- Text on screen: 40 px or more. It is watched on a phone.

## Common Mistakes

- Text in the picture under the subtitle → they cover each other. Look at a `snap` in the middle of a sentence.
- Everything important at the bottom → hidden behind the app's buttons.

## See Also

- `vlow-templates` — ready-made looks and formats for this type
- `vlow-type-film` — wide, with small subtitles
- `vlow-type-interview` — two people talking
