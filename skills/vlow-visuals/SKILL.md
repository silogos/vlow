---
name: vlow-visuals
description: "Choose and make what a scene shows: HTML animation, line diagrams, 3D lines, images or video, and when to go to vlow-threejs, vlow-blender or vlow-blender-live for 3D. Use when writing or changing files in scenes/, or when the user asks for a picture, diagram or video inside a scene."
---

# Studio Visuals

Choose the simplest thing that explains the sentence:

| Use | For |
| --- | --- |
| **HTML and GSAP** | text, numbers, diagrams, code, interfaces. The default: fast, sharp, follows the theme |
| **3D lines** (`lines3d`, below) | technical objects seen from a moving camera |
| **Three.js** (`vlow-threejs`) | 3D objects and motion you see right away and revise easily. Nothing to install |
| **Anything realistic** (`vlow-realistic`) | objects on a table, products, a plain 3D scene made real, houses, walls, plants, hills, mist, water, cars, a race track, rain and night outdoors, rooms indoors, calculated in the same engine |
| **A realistic person** (`vlow-gnm`) | a presenter or a group of people who talk and gesture, described in a few lines |
| **Blender, drawn live** (`vlow-blender-live`) | detailed 3D models, from Blender or any 3D program, that follow the words and need no rendering |
| **Blender** (`vlow-blender`) | 3D only Blender can show, such as liquid, smoke and bodies that change shape. Every change is rendered again |
| **Any other tool** | images, video, screen recordings, other 3D or animation programs, AI generators: save the result in `assets/visual/`, below |

For adults or technical topics, line drawings (diagrams, cross-sections, charts) in SVG with the `blueprint` theme are often clearer than 3D
and need no Blender. Put drawings used more than once in `scenes/parts/`.

How to write scenes is in `skills/vlow-studio/SCENES.md`. Look and size are in the video type's skill.

## Quick Start: 3D lines
`<part name="lines3d">` adds an engine for 3D line drawings: objects as technical lines, a camera that can move around them, theme colours, visible at once.
Its file is `vlow-visuals/parts/lines3d.html`. One scene:

```html
<part name="lines3d">
<script>
  animate((t) => {
    cameraPath(t, [[0, { target: [0, 0, 1], turn: -30, pitch: 20, distance: 14 }], [DUR, { target: [0, 0, 1], turn: 10, pitch: 16, distance: 12 }]]);
    clear(); floor(0, [0, 0, 0], 14);
    box([-1, 1], [-1, 1], [0, 2], { alpha: smooth(t, at('box'), 0.4) });
    cable([[1, 0, 1], [4, 0, 1]], { f: linear(t, at('flows'), 0.6), t, arrow: 1 });
  });
  enter(label('box', [0, -1, 2], 'box', { dx: 60, dy: -80, color: 2 }), at('box'));
</script>
```

| Function | Does |
| --- | --- |
| `animate(fn)` | calls `fn(t)` for every frame |
| `cameraPath(t, keys)` | camera path: `target`, `turn` and `pitch` in degrees, `distance` |
| `clear()`, `floor(...)` | clear the frame, draw the floor grid |
| `box`, `ball`, `circle`, `line`, `plane` | the basic shapes; `plane` is filled |
| `cable`, `arrow`, `wave` | glowing cable, arrow head, wave |
| `partOf`, `hull`, `text`, `within` | part of a path, translucent hull, text, content shifted and scaled |
| `label(...)` | an HTML name that follows a 3D point |
| `linear`, `smooth` | progress 0–1 from a start time |

x goes right, y away from the camera, z up.

## SVG lines that draw themselves
`pathLength="1"`, `stroke-dasharray: 1 1.1`, then animate `strokeDashoffset` from 1.03 to 0 with `autoRound: false`.

## Placing the result of a visual tool

- `{{...}}` in HTML attributes accepts `visual('name')`, `at('word')`, `end('word')`, `DUR` and numbers with `+` or `-`.
- `visual('name')` goes in the `src` of a `<video>` or `<img>`. It shows `assets/visual/<name>.mp4` (or `.webm`, `.png`, `.jpg`, `.webp`, `.svg`), whatever made it:
  ```html
  <video id="hook-map" class="clip" muted playsinline src="{{visual('map')}}" data-start="0" data-duration="{{DUR}}" data-track-index="0"></video>
  ```
- `python3 studio.py needs <p>` gives the size and length of each one. Too short, and the video freezes on its last frame.
- A tool described in `video.json` (`visual.items`) makes its own file when `media` runs. The complete example is in `vlow-blender`.
- A visual that is not made yet shows as a labelled box, so `build` and `voice` keep working. Fill them all before reviewing.

## Common Mistakes

- Drawing near objects first in `lines3d` → draw from far to near: nothing is sorted, and filled planes cover what is behind them.
- Reading a value moved by a GSAP tween inside `animate` → compute it from `t`: the tween can be one frame late.
- Calling `label` before the `animate` that draws → call it after. Check labels at the start and end of the scene, since a moving camera can carry them off screen.
- Leaving out `autoRound: false` on a drawn line → GSAP rounds the value and the line pops in.

## See Also

- `vlow-threejs`, `vlow-blender` — 3D with surfaces and light
- `vlow-tools` — image and video tools
