---
name: vlow-type-film
description: "The film video type: images or 3D animation fill the whole screen with small subtitles at the bottom, no card, title or avatar. Use when the user asks for full visuals, widescreen, YouTube, a documentary or cinematic style, or a video without a character, or when writing the script and scenes of a project whose \"type\" is film."
---

# Video Type: film

The picture tells the story. The workflow is in the `vlow-studio` skill, how to write scenes in its `SCENES.md`, 3D in `vlow-visuals`.

## Quick Start

```bash
python3 studio.py new <p> type=film format=landscape
```
`landscape` suits it best. In other formats the picture stays 16:9 with the subtitle below it: in 9:16 it fills only a third of the screen and the rest is background. For a tall video that fills the screen use `type=short`.

## Making it easy to follow
- **One place.** Use one world for the whole video and move the camera through it, so viewers know which part they are looking at.
- **One direction.** Lay the process out from left to right in story order.
- **One event per sentence.** Whatever is not being talked about stays still or dim.
- **Name things** when they are first mentioned, next to the object, in 2–3 words.
- **Few moving things.** One beam is enough for light, a glowing line with a few arrows for a flow.

## Script
- `|` blocks of 2–5 words that fit on one line at the bottom.
- `*word*` and `_word_` use the same colour as the object in the picture.
- Write under each sentence what the viewer sees, `// Picture: ...`: here the picture tells as much as the words.

## Scene
- The area is 1920×1080. The bottom edge from top 880 holds the subtitle on a dark shade, so keep important things above it.
- Object names are already styled: `<div data-label id="<scene>-panel" style="left: 440px; top: 350px"><span>solar panel</span></div>`.
  `left` and `top` are its centre. `data-label="1"` or `"2"` uses the accent colours. Show it with `enter('#<scene>-panel', at('panel'))`.
- Text at least 40 px. `<full>` is not needed, every scene is already full screen.
- Scenes cut directly. Match the camera at the end of one scene and the start of the next to make them feel continuous.
- Line drawings without a background show the theme's pattern. Turn the subtitle shade off with `#<scene>-shade { display: none; }`.
- 3D: `vlow-realistic` for anything that should look real, `vlow-threejs` for other 3D in the browser, or `vlow-blender` (rendered).

## Type settings
- `title` is only the video's name and is not shown. `avatar` and `toggle` do not exist in this type.

## Changing this type
Positions per format are in `layout.json`, the subtitle and its shade in `scene.html`. Changes apply to every film video.

## Common Mistakes

- Dozens of dots or waves for a flow → one glowing line with a few arrows: viewers cannot tell where to look.
- A Blender clip with the default background → `"background": "scene"` in `video.json`, so the sky or room from Blender shows.
- A new setting for every scene → one world with a moving camera.

## See Also

- `vlow-visuals` — choosing between HTML, 3D lines, Three.js and Blender
- `vlow-threejs`, `vlow-blender` — 3D worlds
