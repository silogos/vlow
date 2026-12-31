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

Choose `vlow-blender` for liquid, smoke, hair and glass that bends light. Characters that walk and talk work live too: see "Characters that talk".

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

## In Blender

Write `blender/<name>.py`, or save a `.blend` there. `REQUEST` and `COLORS` are the same as in `vlow-blender`, and scripts written for it usually export as they are, those with `kit/blocks.py` included.

| Stays | Gets lost |
| --- | --- |
| Position, rotation and scale of every object, keyed, by constraint or by code | A shape calculated anew in each frame → bones or shape keys |
| Bones and shape keys | Hiding and showing → `set(name, { show })` in the scene |
| Principled BSDF with plain values or image pictures, vertex colours | Noise, waves and other calculated patterns, and pictures placed by anything but a UV map → `merge()` or `bake()` |
| Cameras with their animation and lens | World light and area lamps → `setup()`, `reflections()`, `lamp()`, or `bake(light=True)` |
| Modifiers, applied as they are on the first frame | Animated modifiers, particles, hair, smoke |
| Custom properties of the scene, as `model.info` | Changing materials → `paint()` in the scene |

- **Name everything you want to touch.** The scene finds parts and materials by their Blender names.
- **One object for many.** Model one tree or sleeper; the scene repeats it with `copies()`.
- Large flat faces next to rounded corners look puffy without a *Weighted Normal* modifier after the bevel.

The module `live` (`kit/live.py`) has optional helpers: `from live import *`

| Helper | What it does |
| --- | --- |
| `material(name, color, rough, metal, glow, coat)` | A material every part of which survives the export |
| `camera(name, pos, target, lens)` | A camera that keeps looking at a point or an object |
| `key(o, "location", (0, (0, 0, 0)), (1.5, (4, 0, 0)), line=True)` | Keyframes in seconds; `line` for constant speed, such as wheels |
| `merge(objects, name, to=None, detail=0.0)` | Joins many objects into one part, with the calculated colours kept in its points instead of in pictures. Quick and small; the first choice for a set of hundreds of objects, and for the parts of a character |
| `bake(objects, size)` | Calculated colour, roughness and bumps become pictures, for fine printed patterns. The light stays live |
| `bake(objects, size, light=True, samples=64)` | Colour with all of Blender's light and soft shadows in one picture, for a room or ground that never moves |

`merge()` keeps every material under its own name, so `paint()` still works. Its colours are as fine as the mesh: `detail` cuts large flat faces into pieces of that length, or give a function of the place,
such as `lambda p: max(0.12, p.length * 0.05)`, to spend points only near the camera. `to` is the empty the part turns around. Fine bumps from a Noise Texture come along by themselves and are drawn by the scene.
Batik, stripes, tiles and carpets need sharper colours than that: plug the picture (Image Texture) straight into Base Color. `merge()` then keeps the picture and turns its coordinates, calculated ones too, into a UV map.

A floor with baked light does not show the shadow of something moving over it. Put `shadowFloor(size, z)` just above it.

Several animations in one file, such as walk and wave: give each action a name and set `"clips": "actions"` in `video.json`.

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
| `lamp([x, y, z], { power, color, size, shadow })` | A lamp in a room or outdoors; part of `three-photo`. Returns the lamp, with `on(0..1)` to dim or switch it inside `animate`; setting `intensity` yourself has no effect. See "Rooms" |
| `shadowFloor(size, z, strength)` | Only the shadow, for a transparent background or a baked floor |

`m.where`, `m.length`, `m.info` and `m.part` have an answer only inside `animate` or a function given to `follow`: before that the file is still being read.

## Characters that talk

A body whose arms, mouth and eyelids get a new shape in every picture does not need bones. Split it:

1. **Stiff parts come from Blender.** Head with hair, trunk, hands, shoes: `merge()` each around its own hinge, at the origin. Measurements the scene needs, such as shoulder positions, thickness of the arms or colours, go along as a custom property:
   `scene["rig"] = json.dumps({...})`, read with `JSON.parse(m.info.rig)`.
2. **Soft parts are calculated in the scene.** Arms and legs are tubes along a curve, the mouth is a small grid lying on the face, eyelids are half spheres that turn. Write them once as a part, `scenes/parts/<name>.html`, for all characters and scenes.
3. **Acting is a list with words as times**: pose, face, where to look, walk to, hold. Every picture calculates the whole body from `t` with that list, so a new recording moves everything along.

| Ready in every scene | What it is |
| --- | --- |
| `loud(t)` | How loud the voice is at second `t`, 0 to 1. Use it to open the mouth. Before the voice exists it follows the estimate |
| `SENTENCES` | `[[start, stop], ...]` for every sentence of the scene, to know who is talking: `loud(t)` belongs to the character whose sentence it is |
| `grain(material, strength, size, true)` | Fine bumps on a material of your own. With `true` they stick to a shape that is calculated anew, which then needs an attribute `rest`: a fixed place for every point |

- `m.part(name)` may be hung on a `pivot` of your own. Inside a GLB y points up; turn the part once by 90 degrees around x and all numbers from Blender fit again.
- The rig can be read only after loading. Build the characters in the first call of `animate`, not before it.
- A calculated shape needs `frustumCulled = false`, or it disappears when it leaves its first place.
- Moving a character over from rendered clips? Keep the same names and numbers, and put a picture of the clip next to a `snap` of the same second. Compare poses first, light last.
- Cloth with a pattern: give the tubes a `uv` as well, with one more column of points than sides, so the pattern closes. Take the picture from the material of the model with the same name.
- Black hair and leaves come out differently from Cycles: more `reflections()` for the hair, a darker `paint()` for leaves that shade each other in Blender.

## Like a photo: `photo()`

Every picture becomes the average of several, each taken at a slightly different moment, place in the lens and place of the sun. That gives motion blur, a blurred background, soft shadows and smooth edges. It works for every scene of `vlow-threejs`, also without a model.

| Setting | Meaning |
| --- | --- |
| `samples` | 4 to 8 while working, 24 to 32 for the final video. Change the number, then `build` |
| `opening` | Blurred background. Start with the distance of the subject divided by 200; 0 is sharp everywhere |
| `focus` | What stays sharp: `() => m.where('Lamp')`. Without it, the point the camera looks at |
| `sky` | Light from the whole sky with soft shadows under things, 0.8 to 1.5. Lower `ambient` in `setup()` to about 0.35 |
| `shutter`, `cuts` | Length of the motion blur in frames, and the seconds where the camera jumps, so nothing blurs across a cut |
| `tone` | `neutral` for theme colours, `photo` for bright outdoor light, `none` to change nothing |
| `exposure`, `contrast`, `saturation`, `bloom`, `grain`, `vignette`, `softness` | The finish. Small numbers |

## Rooms

Light indoors comes from lamps, not from the sun. `lamp()` takes the watts, place and size from Blender as they are:

```js
setup({ sky: null, sun: 0.25, ambient: 0.3 });
lamp([0.1, 0.3, 2.5], { power: 95, color: '#ffdfad', size: 0.3 });
lamp([0, 2.4, 1.3], { power: 16, shadow: false });    // small and far from people: no shadow, much faster
photo({ samples: 4, sky: 0.35, exposure: 1.15 });
reflections(0.12);
```
- **Export floor, walls and ceiling as their own part** and turn its shadow off: `m.part('shell').traverse((n) => { n.castShadow = false; })` inside `animate`. Otherwise the ceiling keeps the light of `sky` out.
- **Looks like fog, and nothing stands on the floor?** `reflections()` and `ambient` light everything without shadow. Indoors a third to a half of the outdoor numbers is enough.
- Each lamp with a shadow is drawn in its turn, one per sample. With few samples a large lamp shows separate edges on the wall; they melt together in the final video. Give at least two samples per lamp.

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
