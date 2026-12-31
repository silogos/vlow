---
name: vlow-blender-live
description: "Model and animate in Blender, then draw the model live in the scene instead of rendering a clip: a GLB file moved by the words, with theme colours, labels that follow parts, motion blur, blurred background and soft shadows. Works with a GLB from any 3D program or service. Use when the user wants Blender without waiting for renders, 3D that looks like a photo but stays easy to revise, a .glb or .gltf model in a video, or when a scene uses loadModel()."
---

# Studio Blender Live

Blender builds the model and its animation **once** and saves it as a GLB file. The scene draws that file itself, for every picture of the video. There is no clip to render again when a word, a colour or the camera changes.

| | `vlow-blender` | `vlow-blender-live` | `vlow-threejs` |
| --- | --- | --- | --- |
| Shapes made in | Blender | Blender or any 3D program | code in the scene |
| Follows the words | no, seconds typed by hand | yes, `at('word')` | yes, `at('word')` |
| Change of colour, camera or timing | render the clip again | seen after `build` | seen after `build` |
| Can show | everything Blender can | objects, bones, shape keys, plain or picture materials | simple shapes |

Choose `vlow-blender` for liquid, smoke, hair and glass that bends light. Characters that walk and talk work live too: see [CHARACTERS.md](CHARACTERS.md).

## Quick Start

`video.json`:
```json
"visual": { "tool": "blender-glb", "items": { "engine": { "source": "blender/engine.py", "format": "glb", "seconds": 4 } } }
```
`scenes/<id>.html`:
```html
<part name="three">
<part name="three-model">
<part name="three-photo">
<script>
  setup({ sky: '#E9DFCB', ambient: 0.35, sun: 4 });
  const engine = loadModel('engine');
  photo({ samples: 6, opening: 0.03, sky: 1 });

  animate((t) => {
    engine.play(Math.max(0, t - at('leaves')));
    engine.paint('Paint', blend(C.accent1, C.accent2, smooth(t, at('colour'), 0.35)));
    const [x] = engine.where('Engine');
    aim([x + 3, -8, 2.7], [x, 0, 1.1], 42);
  });
  follow('#hook-label', () => engine.where('Chimney', [0, 0, 0.4]), [-140, -100]);
  pop('#hook-label', at('live'));
</script>
```
Then `python3 studio.py media <p>`. It prints a line with `!` for everything a GLB cannot hold.
The complete example, a toy steam engine on a wooden table, is `examples/with-blender-live`.

**From another program or service:** save the file as `assets/visual/<name>.glb`. Nothing goes in `video.json`, and Blender is not needed. A `.gltf` with separate files has to be saved as `.glb` first.
Then look inside for the names to use: `python3 skills/vlow-blender-live/glb.py <file.glb>`. It lists objects, cameras, materials and animations, and warns about compressed files.
Use only models whose licence allows it, and name the author where the licence asks for that.

## Read when needed

| File | When |
| --- | --- |
| [MODELLING.md](MODELLING.md) | **before writing `blender/<name>.py`**: what survives the export, helpers, baked patterns |
| [PHOTO.md](PHOTO.md) | every setting of `photo()`, and lamps in rooms |
| [CHARACTERS.md](CHARACTERS.md) | a character of your own that walks, acts and talks |

## In the scene

`three-model` and `three-photo` build on the engine of `vlow-threejs`, so `setup`, `aim`, `keys`, `smooth`, `follow`, `box` and the rest work next to a model. x goes right, y away from the camera, z up, and all positions and angles are the numbers you see in Blender.

| Call | What it does |
| --- | --- |
| `const m = loadModel('name', { lights: 0 })` | The model. `lights: 1` also uses the point, spot and sun lamps from Blender. `m.o` moves the whole model with `place`, `rotate` and `resize` |
| `m.play(t)` | Second `t` of the animation; it stops at the end. Any calculation works: later, slower, backwards, `t % 2` for a loop |
| `m.play({ walk: [t, 1 - k], wave: [t - 2, k] })` | Several animations, each with its second and its share |
| `m.set('Door', { pos, turn, scale, show })` | One part by hand, after `play` |
| `m.paint('Paint', C.accent1, { glow, rough, metal, opacity })` | A material. Inside `animate` it may change over time |
| `m.where('Lamp', [0, 0, 0.3])` | Where a part is now, for `aim`, `follow` and `focus` |
| `m.view('Camera', focus)` | The camera from Blender, in place of `aim` |
| `m.copies('Tree', [[x, y, z, turn, scale], ...])` | Many copies at almost no cost. The original disappears |
| `m.length`, `m.info`, `m.part(name)` | Length of the animation, custom properties, the Three.js object |
| `reflections(strength, 'assets/sky.hdr')` | What metal, paint and glass mirror. Without a file: a neutral studio room, already on |
| `lamp([x, y, z], { power, color, size, shadow })` | A lamp in a room or outdoors; part of `three-photo`. Returns the lamp, with `on(0..1)` to dim or switch it inside `animate`; setting `intensity` yourself has no effect. See "Rooms" in [PHOTO.md](PHOTO.md) |
| `shadowFloor(size, z, strength)` | Only the shadow, for a transparent background or a baked floor |

`m.where`, `m.length`, `m.info` and `m.part` have an answer only inside `animate` or a function given to `follow`: before that the file is still being read.

## Many scenes in one video

All 3D scenes of a video share one renderer, and every file is read once, however many scenes load it. So give a place or a character one file, and let the scenes differ in light, camera and what they hide.
Measured on a laptop with an M1 Pro: ten scenes, 3 minutes 16 seconds, 17 files of 81 MB in all. Everything was ready about 2 seconds after opening, and the scenes measured played at 21 to 29 pictures a second in Studio with 4 samples.
- Write what scenes share once: `scenes/parts/<name>.html` for the characters, another for places, light and props. A scene then holds only its acting and its cameras.
- One number for `samples` in that shared part switches the whole video between working and final quality.
- A file with bones or an animation is read again for every scene, because each scene moves its own copy.
- Set tone and exposure through `photo()`, or `stage.look` without it, never on `renderer`: that would change the other scenes too.

## Getting it right

- **Look at full-size pictures**, not only the contact sheet: `snap` prints their paths. Dots, seams and shapes that poke through each other show only there.
- **File size.** The scene reads the whole file before its first picture. Up to about 25 MB a file is comfortable; the largest part is usually the baked pictures (`size`) or trees and stones that should be `copies()`.
- **Is it smooth?** Every sample draws the whole scene again. On a laptop with an M1 Pro a village with two characters, 700,000 triangles in all, played in Studio at about 40 pictures a second with 4 samples and 28 with 6.
  Only slow while watching: `studio.py preview <p> --light`. Too slow in general: fewer samples, then fewer triangles far away and `copies()`.
- **Colours look too light or too dark?** `sun`, `ambient`, `sky` and `exposure` add up. Change one at a time.
- **Shadows** reach as far as `range` in `setup()`. The larger, the coarser.
- **The finished GLB does not depend on the voice.** After `voice` nothing has to be exported again, as long as the scene uses `at()`.

## Changing it

- `parts/three-model.html` loads and moves models, `parts/three-photo.html` averages the pictures, `lib/three-extras.min.js` holds the GLB loader and other pieces of Three.js (MIT). It needs the same version as `vlow-threejs/lib/three.min.js`; `lib/bundle.py` checks that.
- The tool is `vlow-tools/tools/visual/blender-glb/`. Another 3D program can have its own folder next to it, as long as it writes a `.glb`.
- After a change, run `check` and `snap` for `with-blender-live`, and for `with-threejs` when the engine itself changed.

## Common Mistakes

- `pop`, `enter` or `hide` inside `animate` → write them outside, next to `follow`.
- A value remembered from the previous picture → calculate it from `t`. `play`, `set` and `paint` inside `animate` already start fresh each time.
- `rotate` or `place` on `m.part(...)` → use `m.set(...)`. Inside the file the axes are turned; `set` takes care of it.
- Metal that looks black → `reflections()` is off or too weak.
- A GLB compressed with Draco or Meshopt → open it in Blender and export it without compression.
- `loadModel` with a name put together in code → write the name out, because `build` looks for it.

## See Also

- `vlow-threejs` — the engine: stage, timing, light
- `vlow-camera` — people and things clear of the words, shots, moves, cuts
- `vlow-blender` — rendered clips, the block world
- `vlow-tools` — making files with other tools
