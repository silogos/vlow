# Building the model in Blender

Part of the skill `vlow-blender-live`; read `SKILL.md` first.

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
