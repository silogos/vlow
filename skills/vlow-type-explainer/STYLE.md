# STYLE.md

Visual rules of the explainer type, for every theme. Colour, font and corner values are in `themes/*.json` (skill `vlow-themes`); positions per format are in `layout.json`.

## Main idea
One fixed card holds the picture, the avatar stands at the bottom right, and the words appear one by one to its left.
Every element has to explain something. No decoration.

## Colours have meaning

In CSS write `var(--name)`, in `<script>` write `C.name` (`accent-2-text` becomes `C.accent2Text`).

| Name | Used for |
| --- | --- |
| `accent-1`, `accent-1-text`, `accent-1-background` | the problem and what is highlighted: fills and lines, text, tinted background |
| `accent-2`, `accent-2-text`, `accent-2-background` | the solution and the result |
| `text`, `text-2` | main text; labels and notes |
| `on-accent-1`, `on-accent-2` | text on an `accent-1` fill; text on an `accent-2` fill |
| `background`, `card`, `tile`, `code`, `line` | page background, card, box inside the card, code box, borders |

Corners of boxes inside the card: `border-radius: var(--radius-inner)`, so they turn sharp or round with the theme.

Do not use the problem and solution colours just for variety, and do not write colour codes in scenes.

## Layout
This table is for the `vertical` format (1080×1920). The card's content has the same size in every format.

| Part | Position |
| --- | --- |
| Title | left 120, top 292, width 768 |
| Card | left 120, top 400, 768×820 |
| Content column | left 20, width 728 (relative to the card) |
| Subtitle | left 100, bottom at 1630, width 480 |
| Avatar | left 600, top 1240, 440×680 |

- The card does not move between scenes; only its content changes.
- One big picture per sentence.
- For TikTok, text in the card from about top 430 down should stop at left 640, because the app's buttons cover the right side. Above that the full width is safe.
- The subtitle sits below the safe line HyperFrames recommends on purpose. The app's caption may cover part of it.
  To raise it, change `subtitle.top` in `layout.json` and adjust the avatar.

## Fonts
- `var(--font)` at weight 700–900 for all text, `var(--font-code)` at 700 for code and file names.
- Big numbers 84–112 px, labels 36–48 px. Text in the card at least 36 px, so it stays readable in `square`, where the card is smaller. The absolute limit is 28 px on screen.

## Motion
- Elements enter in 0.25–0.35 seconds: `power3.out`, or `back.out` for numbers and buttons.
- One pulse is enough for emphasis, scale 1.03–1.14.
- An element enters when its word is spoken, not before. The main picture of the first scene may already be there: see "The first second" in `skills/vlow-studio/SCENES.md`.
- Apart from the background grid and the avatar, nothing moves without a reason in the script.
