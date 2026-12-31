---
name: vlow-type-explainer
description: "The explainer video type: explains one concept, mechanism or tutorial with a picture card, a talking avatar and subtitles. Use when the user asks for an explainer or educational video, or when writing the script and scenes of a project whose \"type\" is explainer."
---

# Video Type: explainer

One fixed card holds the picture, the avatar talks at the bottom right, and subtitles appear word by word to its left.
The workflow is in the `vlow-studio` skill, how to write scenes in its `SCENES.md`. Read [STYLE.md](STYLE.md) before animating. Example: `examples/one-text-file/`.

## Quick Start

```bash
python3 studio.py new <p> type=explainer
```

## Script
- Open with a problem or question (`hook`), explain one thing, close with a call to action.
- One sentence, one big picture. Subtitle blocks of 2–5 words.
- `*word*` (accent 1) for the problem, `_word_` (accent 2) for the solution.

## Scene
- The area is a 768×820 card, 764×816 inside its border (the size for a clip that fills it). The content column starts at `left: 20px` and is 728 px wide.
- Text at least 36 px, so it is safe in every format.

## Type settings
- `toggle` (optional): a two-way switch next to the title. `{"labels": ["OLD", "NEW"], "moves": [{"scene": "hook", "word": "new", "side": 2}]}`.
  `side` 1 uses accent 1, 2 uses accent 2. Labels of about 8 letters at most.
- `avatar`: `true` or `false`. Its images are `closed`, `half` and `open` in `assets/avatar/` (PNG, WebP or SVG, ratio 440×680).
  The three are the same except for the mouth; `half` is optional. The built-in robot follows the theme colours.

## Changing this type
Positions per format are in `layout.json`, card and subtitles in `scene.html`, background and title in `background.html`, avatar motion in `avatar.html`.
Changes apply to every explainer video.

## Common Mistakes

- Using `<full>` → not available in this type; use `promo` for full-screen layers.
- Problem and solution colours used for variety → keep their meaning, viewers learn it in the first scene.

## See Also

- `vlow-studio` — workflow and scenes
- `vlow-visuals` — what to draw in the card
