---
name: vlow-blender
description: "Make 3D images and animation for scenes with Blender Python scripts rendered to mp4 or png, including a block world with ready-made characters. Use when the user asks for Blender, soft-lit 3D or block characters, or when writing or changing files in a project's blender/ folder."
---

# Studio Blender

Python scripts in the project's `blender/` folder are rendered to clips and placed in scenes. Needs Blender and FFmpeg; `python3 studio.py tools` shows what is missing.

**Blender or Three.js?** Use Blender when soft light and shadows matter more than quick revisions: every change is rendered again,
roughly 1 second per 1080p frame. If the picture will be revised often, or Blender is not installed, use `vlow-threejs`.
**A detailed model that has to follow the words, or change colour or camera?** Build it in Blender and let the scene draw it, without rendering: `vlow-blender-live`. The scripts are the same kind.

## Quick Start

1. Write `blender/<name>.py`. It starts from an empty scene, so create the objects, lights and camera (`scene.camera`) yourself. A `.blend` file works too.
   Complete example: `examples/with-blender/blender/cube.py`.
2. Register it in `video.json`:
   ```json
   "visual": { "tool": "blender", "items": { "cube": { "source": "blender/cube.py", "format": "mp4", "seconds": 4 } } }
   ```
   By default it fills the picture area of the video type (explainer 764×816, promo 900×900, film 1920×1080, interview 1080×1920).
3. Render one image first with `"format": "png"` (`"frame": 40` picks the frame) to check shapes and light. Then switch to `mp4`.
   The `<video>` tag can stay: while it is a png, `build` places a still image and reminds you.
4. `python3 studio.py media <p>`, then place it in the scene:
   ```html
   <video id="hook-video" class="clip" muted playsinline src="{{visual('cube')}}" data-start="0" data-duration="{{DUR}}" data-track-index="0"></video>
   ```
   For a png: `<img id="hook-image" src="{{visual('cube')}}" alt="">`.

Available in the script:
- `COLORS["accent-2"]`: theme colours, ready for shader nodes.
- `REQUEST`: the settings from `video.json`, such as `REQUEST["seconds"]`, `REQUEST["source"]`, and `REQUEST["kit"]` (the kit folder of this skill).
- Size, fps and animation length are already set. `scene.frame_end` is the last frame.

## Following the words

Blender scripts do not know `at()`. Run `python3 studio.py words <p>` after `voice`, then write the seconds at the top of the script: `INSTALL, PAY = 1.42, 6.07`.

Make `seconds` slightly longer than the time it is shown. If it is too short, the video freezes on its last frame.
For a video that starts mid-scene: `data-start="{{at('word')}}" data-duration="{{DUR - at('word')}}"`.

## Block world

`kit/blocks.py` holds a world of studded blocks: people with faces and poses, a sun with sunglasses, a house, trees and solar panels. It suits the `blocks` theme.

```python
import os, sys
sys.path[:0] = [os.path.dirname(REQUEST["source"]), REQUEST["kit"]]; sys.dont_write_bytecode = True
from blocks import *

FALL = 2.4
setup()
box((40, 40, 0.4), (0, 8, -0.2), "grass", None, 0.03, 1.0)
ben = Person(hair="hair", pos=(0, 0, 0.18))

def scene_at(t):
    ben.pose(arms=(165, 165), legs=(16 * sin(t * 12), -16 * sin(t * 12)))
    ben.face.set("smile" if t < FALL else "o")
    if t > FALL: ben.collapse(t - FALL)
    aim((0, -13, 4), (0, 0, 2), 36)

animate(scene_at)
```

| Group | Content |
| --- | --- |
| Setup | `setup()` prepares world and light, `animate(fn)` calls `fn(t)` per frame, `aim(pos, target, lens)` points the camera |
| Timing | `linear`, `smooth`, `spring` (pops in with a bounce), `hop` (jump), `keys(t, [(seconds, value), ...])` |
| Objects | `box(size, pos, material, parent, corner, studs)`, `ball`, `line`, `text`, `pivot` (an empty handle to group and turn things), `show(object, yes)` |
| Materials | a name in `BLOCK_COLORS` or `#RRGGBB`; `material(name, glow)` for glowing ones |
| People | `Person(...)` with `.pose()`, `.run(t)`, `.collapse(u)` and `.face.set(mouth, eyes, brows, look)`; mouths are `smile`, `sad`, `flat`, `o` |
| Others | `Sun`, `Face` (fits any object), `Wallet`, `Room`, `cloud`, `tree`, `solar_panel` |

- x goes right, y away from the camera, z up. Characters face the camera, which is -y.
- Modules useful for many videos go in `kit/`. Those for one video go in its `blender/` folder, which wins if the names are equal.
- Give each character and the place a module of its own. Then other scenes can use them, and so can the next episode (skill `vlow-series`).

## Getting it right

- **Background.** The default is the `card` colour. Change it with `"background": "#RRGGBB"`, or `"background": "scene"` to use the sky or room from Blender. A png can be transparent with `"transparent": true`.
- **Subtitles.** For `film`, keep important events in the top 80% of the picture.
- **Speed.** Start with `scene.eevee.taa_render_samples = 16`. Raise it only for the final result. Run long renders in the background.
- **Versions.** Option names change between versions. For the render engine, try `BLENDER_EEVEE_NEXT`, then `BLENDER_EEVEE`, as `setup()` does.
- A visual that is not made yet shows as a labelled box, so `build` and `voice` keep working. Run `media` before reviewing.

How Blender is run (render settings, background, encoding) is in `skills/vlow-tools/tools/visual/blender/` and may be changed.

## Common Mistakes

- Rendering everything before the voice is final → lock the voice first: new word times mean new seconds in the script and a new render.
- Keyframes, or values kept from the previous frame → compute everything from `t` inside `animate`.
- Colouring `scene.world` like the card → set `"background"` instead: with a light theme it floods the objects with light.
- Finding shader nodes by name → search by `type`: names follow Blender's language.
- Editing `kit/` or `tools/visual/blender/` casually → every clip importing that module, or **every** Blender clip in every project, is rendered again. Tell the user first.
- Adding logos, names or assets of other games such as Roblox, LEGO or Minecraft → use the characters here, which are original.

## See Also

- `vlow-blender-live` — the model drawn live by the scene, nothing to render
- `vlow-threejs` — the same block world in the browser
- `vlow-tools` — the `blender` tool and its options
