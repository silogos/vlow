# Adding a video type

One type is one skill folder, `skills/vlow-type-<name>/`. The core code stays as it is: a new type shows up in
`python3 studio.py types` right away and is chosen with `type=<name>`.

Start from a copy of the closest type: `vlow-type-promo` for full screen, `vlow-type-explainer` for a fixed card.

| File | Content |
| --- | --- |
| `SKILL.md` | when to use it, how to write its script, its visual rules. `name` must equal the folder name |
| `type.json` | properties of the type, below |
| `layout.json` | position of each part, per format |
| `scene.html` | structure of one scene |
| `background.html` | background and title, visible for the whole video |
| `skeleton.html` | initial content of a scene not written yet. May use `%%ID%%`, `%%TEXT%%`, `%%WORD%%` |
| `starter/` | `script.txt`, `video.json` and initial assets. `video.json` holds the title and settings that define this type, such as `"subtitle": {"motion": "soft"}` or `"ending": 4`; it wins over `defaults.json`, so leave out format, theme and tools |
| `avatar.html` | optional; add `avatar` to `keys` and `parts`, and put its images in `starter/assets/avatar/` |

## type.json

```json
{
  "about": "One sentence: what this type is for.",
  "keys": ["avatar"],
  "parts": { "title": null, "subtitle": null, "subtitle-only": null, "picture": [900, 900] },
  "visual": [900, 900],
  "logo": true,
  "full": true
}
```

- `keys`: `video.json` keys only this type knows. `avatar` and `toggle` already have code. A new key does nothing until `assemble.py` uses it.
- `parts`: the parts placed by `layout.json`. `[width, height]` means designed at that size and then scaled, positioned by `left, top, scale`.
  `null` means a plain box: `left, top, width, height, size` (font size), and `align` if needed. `subtitle` is required.
- `subtitle-only` (optional): text position for scenes with no picture.
- `visual`: default size of Blender output.
- `logo`: `assets/logo.svg`, `.png` or `.webp` replaces the title. `full`: scenes may use `<full>`.
- `ask` (optional): questions for a fresh reader that differ for this type, by number, such as `{"2": "What is offered?"}`. The standard ones are in `vlow-studio/scripts/kit/viewer.py`.

## Placeholders in the HTML files

- Each entry of `parts` becomes `%%NAME_LEFT%%`, `_TOP`, `_WIDTH`, `_HEIGHT`, then `_SCALE` or `_SIZE` and `_ALIGN`. Example: `picture` becomes `%%PICTURE_SCALE%%`.
- `scene.html` must contain `%%THEME%%`, `%%CSS%%`, `%%BODY%%`, `%%SUBTITLES%%`, `%%RUNTIME%%` and `%%SCRIPT%%`, plus `%%FULL%%` when `full` is on.
- `background.html` must contain `%%THEME%%`, `%%TITLE%%` and `%%TITLE_JS%%`. `%%PATTERN_CODE%%` provides `draw(t)` for the theme's background pattern and needs `<canvas id="background-grid">`.
- `%%TITLE%%` exists only in `background.html`. It holds `title` or the logo.
- `background.html` also receives `%%GLOW%%`, `%%GLOW_MID%%`, `%%WARM_A%%` (strength of the theme's glow, 0–1), `%%GLOW_R%%` (its radius, px) and `%%SHADOW%%`.
- `%%ID%%`, `%%DUR%%`, `%%W%%`, `%%H%%` are available everywhere.
- The title in `background.html` uses `id="background-title"`, so it can be hidden while `<full>` is showing.
- Colours come from theme variables only. Colours as rgb numbers: `%%WARM%%` (accent 1), `%%COOL%%` (accent 2), `%%INK%%` (text).

## Subtitle text
`%%SUBTITLES%%` produces one `.kb` per `|` block, holding a `<p>` with one `.w` per word. `.k` is `*accent 1*`, `.g` is `_accent 2_`.
A new type must style `.kb`, `.w`, `.k` and `.g`; copy from a similar type. `motion.js` already handles how they enter and leave.

- Text too wide or tall for the `subtitle` box shrinks automatically, down to 40 px. This is an estimate, so still try the longest sentence.
- The last block disappears 0.15 seconds before the scene ends. If other elements should leave too, hide them at `DUR - 0.15`.

## 9:16 safe area
`check` warns about text outside the area left free by the buttons of TikTok, Reels and Shorts. On 1080×1920:

| Height | Text may sit at |
| --- | --- |
| 288–840 | left 120 to 888 |
| 840–1248 | left 120 to 780 |

Mark text that crosses it on purpose with `data-layout-allow-safe-zone`, and tell the user the app's buttons may cover part of it.

## Checking

1. `new test type=<name>`, then `check` and `snap`, and look at the images.
2. Repeat in all four formats, with one dark and one light theme.
3. Try a long sentence, a long word and a long title.
4. Add the type to the table in the `vlow-studio` skill's `SKILL.md` (`AGENTS.md` and `README.md` name no single types), keep an example in `examples/<name>/`, and run `python3 studio.py agents`.
