---
name: vlow-themes
description: "Choose, change or create a video theme: size, colours, fonts, corner radius and background pattern. Use when the user wants another look, another size (9:16, 16:9 and so on), their own brand colours, a light or dark theme, or several looks for one video."
---

# Studio Themes

A theme sets size, colours and fonts. Layout adapts to the size and belongs to the video type.

## Quick Start

```bash
python3 studio.py themes                                # themes and their sizes
python3 studio.py config <p> theme=paper               # choose one, then build
python3 studio.py theme newspaper-green --theme newspaper colors.accent-2=#14532D colors.accent-2-text=#14532D colors.accent-2-background=#DDEBE1 radius=8
python3 studio.py config <p> theme=newspaper-green
```

## Creating a theme

1. `python3 studio.py theme <name> --theme <closest theme>` writes `themes/<name>.json` in this skill's folder.
   Values can be given right away, such as `format=landscape radius=20 colors.accent-2=#1D4ED8`. Invalid values are not saved.
2. Edit it:
   - `format`: video size. `vertical`, `portrait`, `square`, `landscape`, or a custom size such as `1200x1500`. Details in `vlow-config`.
   - `colors`: every colour name is required, written `#RRGGBB`. The list is below.
   - `font`, `font_code`: fonts bundled with HyperFrames, such as Inter, Outfit, Montserrat, Poppins, Nunito, Oswald, Roboto,
     JetBrains Mono, IBM Plex Mono, Space Mono.
   - `radius`: card corners, 0–60.
   - `pattern`: `water` (a grid that moves like water), `dots`, `lines`, `grid` (engineering paper) or `plain`. `pattern_strength`, `shadow` and `glow` are 0 to 1. Use `glow` 0 for light themes.
3. `python3 studio.py themes` checks completeness and text contrast.
4. Try it on a copy of an example: `copy one-text-file theme-test theme=<name>`, `snap` 2–3 moments, and look at the images.

If the user is unsure, make 2–3 themes and show the images side by side. A choice made from images is more reliable than one made from descriptions.

| Colour | Used for |
| --- | --- |
| `background`, `card`, `tile`, `code`, `line` | video background, card, box inside a card, code box, borders |
| `text`, `text-2` | main text; labels and notes |
| `accent-1`, `accent-1-text`, `accent-1-background` | first highlight: fills and lines, text, tinted background. Means "problem" in explainers |
| `accent-2`, `accent-2-text`, `accent-2-background` | second highlight. Means "solution" or "result" in explainers |
| `on-accent-1`, `on-accent-2` | text on top of an `accent-1` or `accent-2` fill |

## Brand colours
Put the brand colours unchanged in `accent-1` and `accent-2`, then adjust their text. Example with yellow `#FACC15` and blue `#1D4ED8` on a light background:

| Name | Yellow as `accent-1` | Blue as `accent-2` |
| --- | --- | --- |
| fill | `#FACC15` | `#1D4ED8` |
| `on-…` (text on the fill) | `#1C1917` | `#FFFFFF` |
| `…-text` (text on the card) | `#854D0E`, a darker version | `#1D4ED8` |
| `…-background` | `#FEF9C3` | `#DBEAFE` |

A bright brand colour is rarely readable as text on a light background, so `…-text` uses a darker version. Tell the user.

## Following the theme in scenes
In CSS use `var(--accent-1-text)` and `var(--font-code)`. In `<script>` use `C.accent1Text`.
An SVG avatar can follow the theme with `var(--accent-2-text, #7BE0A4)`; colours inside a PNG avatar are fixed. `media` remakes Blender visuals after the theme changes.

**One scene in other colours.** `<theme name="chalkboard">` anywhere in a scene file gives that scene its own colours, fonts, background and pattern; the other scenes keep the video's theme. Nothing else in the scene changes, because it already uses the variables above.
The name is a theme from the list, a template or look of `vlow-templates`, or a file of the project, `themes/<name>.json`. The size always comes from the video.
Good for a flashback, a "before", a joke, or a video that changes its style on purpose. An avatar and the music are shared by all scenes and stay as they are.

For a theme used by one project only, save it as `theme.json` in the project folder and remove `theme` from `video.json`.
For a background pattern that does not exist yet, add it to `patterns.js` and to `PATTERNS` in `themes.py`, both in `skills/vlow-studio/scripts/kit/`.

## Common Mistakes

- Editing a built-in theme because the user wants it slightly different → `theme <new> --theme <old>`: other videos use the original.
- Changing `accent-2` alone → change `accent-2-text`, `accent-2-background` and `on-accent-2` too, or the old colour remains. `theme` names the ones left.
- Loosening the contrast check when a colour is rejected → fix the colour.
- Skipping `check` after switching themes → run it: a wider font can make text overflow.

## See Also

- `vlow-config` — sizes and choosing a theme
- `vlow-type-explainer` — what the accent colours mean there
