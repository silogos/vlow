---
name: vlow-threejs
description: "Make 3D animation for scenes with Three.js drawn directly in the browser, without Blender or a separate render, including a block world with ready-made characters. Use when the user asks for Three.js or WebGL, 3D that will be revised often, 3D without installing anything, or when a scene uses the part \"three\"."
---

# Studio Three.js

3D scenes are written in `scenes/<id>.html` like any other scene. Nothing to install: the library ships with this skill, and changes show right after `build`.

**Three.js or Blender?** Use Three.js when the picture will be revised often, has to follow the words, or Blender is not installed.
For detailed models, use `vlow-blender-live`: made in Blender or another 3D program, drawn in this same engine. Its part `three-photo` also gives scenes written here soft shadows, motion blur and a blurred background.
Use `vlow-blender` for what only a real render can show. For technical line drawings, `lines3d` in `vlow-visuals` is often clearer.

## Quick Start

```html
<part name="three">
<div id="hook-label" data-label style="left: 960px; top: 160px"><span>engine</span></div>
<script>
  setup();
  const engine = pivot([0, 0, 1.2]);
  box([3, 2, 1.4], [0, 0, 0], C.accent2, engine, 0.15);
  const wheel = cylinder(0.8, 0.3, [0, 0, 1], C.accent1, engine);

  animate((t) => {
    resize(engine, spring(t, at('engine')));
    rotate(wheel, 0, 0, 260 * Math.max(0, t - at('spins')));
    aim(keys(t, [[0, [-3, -11, 6]], [DUR, [4, -10, 5]]]), [0, 0, 1.3], 45);
  });
  enter('#hook-label', at('engine'));
</script>
```
`data-label` exists only in the `film` type. Complete examples are in `examples/with-threejs/scenes/`: `hook` (room, flickering lamp, wallet), `panel` (outside the house) and `ending` (dancing, then falling apart).

## The engine (`parts/three.html`)

| Group | Content |
| --- | --- |
| Stage | `setup({ sky, ambient, sun, tint, direction, range })`: sky colour, ambient strength, sun strength, ambient colour, sun direction, shadow range. Without `sky` the background is transparent |
| Mood | `mood({ sky, ambient, sun, tint })` inside `animate`, such as day to night; `blend(colourA, colourB, n)` for a colour in between |
| Camera | `aim(pos, target, lens, shake, t)`; lens in mm, larger is closer. Clear of the words, shot sizes, moves and cuts: `vlow-camera` |
| Motion | `animate((t) => { ... })`, called for every frame |
| Timing | `linear`, `smooth`, `spring` (pops in with a bounce), `hop` (jump), `keys(t, [[seconds, value], ...])` |
| Objects | `box(size, pos, material, parent, corner, studs)`, `ball`, `cylinder`, `line`, `text`, `pivot` (an empty handle to group and turn things) |
| Changing objects | `place(o, [x, y, z])`, `rotate(o, x, y, z)` in degrees, `resize(o, s)`, `show(o, yes)` |
| Materials | a theme colour (`C.accent1`), `#RRGGBB`, or a name in `COLORS`; `material(colour, glow)` for glowing ones. Changing glow: `const m = material(colour, 0, 'name')`, then `m.emissiveIntensity = n` |
| HTML text | `follow('#id', object, [dx, dy])` makes an element follow an object, or a function that gives a point; `toScreen(point)` gives its position in the picture |
| Others | `rand(i)` replaces `Math.random`; `AREA` is the size of the picture area, or of the whole video when the part stands inside `<full>`; `world`, `camera` and `THREE` for anything not listed. `renderer` is shared by all 3D scenes of the video: put its settings in `stage.look`, such as `stage.look.toneMappingExposure = 1.2` |

x goes right, y away from the camera, z up, the same as Blender.

## Block world (`parts/three-blocks.html`)

Include it after `three`:
```html
<part name="three">
<part name="three-blocks">
```
It holds `Person` (`.pose()`, `.run()`, `.collapse()`, `.face.set()`), `Face` (fits any object), `Sun`, `Room` (`.light(k)` for its lamp), `Wallet` (`.open()`),
`cloud`, `tree` and `solarPanel`. It suits the `blocks` theme.

```js
const ben = new Person({ hair: 'hair', pos: [0, 0, 0.18] });
ben.pose({ arms: [165, 165], legs: [20, -20] });
ben.face.set('o', 1.2);        // mouth: smile, sad, flat or o; then eye opening, brow angle, look direction
```

**Moving a scene from `vlow-blender/kit/blocks.py`:** function names, axes and rotation order are the same, so motion can be copied. The differences:
options of `Person` and `.pose()` are objects, `o.location` becomes `place(o, ...)`, `o.rotation_euler` becomes `rotate(o, ...)`, `solar_panel` becomes `solarPanel`, and seconds can become `at('word')`.
Light: `setup()` returns the scene, the sky inputs and the sun. `sky["Color"]`, `sky["Strength"]` and `sun.energy` become `mood({ sky, ambient, sun })`, with `ambient` = `Strength` divided by 0.75.
`material_inputs("name")["Emission Strength"]` becomes the material's `.emissiveIntensity`, about 0.6 times the number.
A speech bubble that follows a character is in `examples/with-threejs/scenes/parts/bubble.html`.

## Getting it right

- **Shadows** exist only around the point the camera looks at, as far as `range`. Raise it for wide views; the larger, the coarser.
- **Load.** Repeat objects only as needed. If the preview stutters, reduce studs first.
- **Subtitles.** For `film`, keep important events in the top 80% of the picture. In a bright world, strengthen the subtitle shade as the example does.
- `check` warns `composition_file_too_large`, because the engine is included in every scene. It does not affect the result.

## Changing the engine

- New objects or characters for one video: `scenes/parts/<name>.html` in its project, one file per character. For the episodes of a series: `vlow-series`. For every video: `parts/` in this skill.
- `lib/three.min.js` is Three.js (MIT licence), loaded with `<library name="three">`. `build` copies it into projects that use it.
  To update it: `python3 skills/vlow-threejs/lib/bundle.py <node_modules folder>`. Installing the package needs the user's permission.
- Other libraries can be added the same way: `<skill>/lib/<name>.min.js`, a plain script and not a module.
- Changes in `parts/` apply to every video using it. Afterwards run `snap` and `check` for `with-threejs`.

## Common Mistakes

- Values kept from the previous frame, or read from a GSAP tween → compute everything from `t` inside `animate`.
- Creating objects inside `animate` → create them once outside; inside, only move, rotate and scale.
- An element for `follow` with its own position, shown with `enter` → put it at `left: 0; top: 0` and use `pop` and `hide`: `follow` owns its position.
- `three` together with `lines3d`, or `three` twice in one scene → one engine per scene: their function names are the same.
- Adding logos, names or assets of other games such as Roblox, LEGO or Minecraft → use the characters here, which are original.

## See Also

- `vlow-camera` — where the camera stands, for every scene in this engine
- `vlow-realistic` — makes any scene in this engine realistic with `realistic()` and `makeReal()`: light, surfaces, roofs, plants, rooms, mist, water, weather, night, cars, racing
- `vlow-blender-live` — models from a GLB file in this engine, and `photo()`
- `vlow-blender` — rendered clips
- `vlow-visuals` — choosing the right kind of picture
