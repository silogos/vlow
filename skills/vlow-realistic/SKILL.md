---
name: vlow-realistic
description: "Make anything realistic in 3D with code: any object, room, building, street or landscape, and turn a plain, cartoon or toy-like Three.js scene into a real-looking one. One line sets light, sky and camera finish (morning, day, evening, night, overcast, studio); 26 surfaces such as wood, brick, metal, rust, ceramic, marble, leather and cloth need no photos. Also ready: houses, trees, palms, rice fields, water, rooms with window light, an old car, a race car on a wet track, rain, lightning, passing hours, and matching sounds. No Blender, models or downloads. Use when the user says make it realistic, real, lifelike or like a photo, says a 3D scene looks like grey boxes, plastic, a toy or too clean, asks for a realistic product, table, room, house, village, temple, garden, road, car or race in Three.js, asks for rain, night, sunset or a day passing, asks for procedural textures, normal maps, weathering, fog, color grading or reflections, or wants to show a place being built up step by step."
---

# Studio Realistic

The user only has to say what they want to see: "a cup of coffee in the morning", "make this scene realistic". Light, mist, surfaces and camera are yours to choose. Do not ask about them; say in two lines what you chose, and start.

## Start here

Three steps, for any subject:

```html
<part name="three">
<part name="three-photo">
<part name="three-world">
<part name="three-real">
<script>
  realistic('morning', { range: 1.2 });                                  // 1. light, sky, mist, camera finish

  box([1.8, 0.9, 0.04], [0, 0, -0.02], matter('timber', { along: 'x', color: '#8A5B38' }), null, 0.006);   // 2. shapes in metres, each with a surface
  lathe([[0, 0.002], [0.03, 0], [0.04, 0.03], [0.044, 0.08], [0.041, 0.078], [0.036, 0.03], [0, 0.012]], matter('ceramic'), [0, 0, 0]);
  cylinder(0.038, 0.002, [0, 0, 0.062], matter('ceramic', { color: '#2A1509' }));
  box([6, 0.1, 4], [0, 2.4, 0.4], matter('plaster', { color: '#B9A98C' }), null, 0);

  animate((t) => aim(mix([-0.2, -0.62, 0.3], [0.1, -0.6, 0.24], smooth(t, 0, DUR)), [0, 0, 0.03], 50));     // 3. a slow camera
</script>
```

**A scene that already exists** and looks like a toy: add the parts, replace its `setup(...)` by `realistic(...)`, and put `makeReal()` just before `animate`. Shapes, movement and timing stay.
```js
  realistic('evening');
  /* ... the old scene, unchanged ... */
  makeReal(world, { as: { brown: 'timber', wall: 'plaster', '#E4483A': 'cloth' } });
```

### `realistic(look, options)`

| Look | For |
| --- | --- |
| `morning` | Low warm sun, some mist. Nearly always beautiful; choose this when in doubt |
| `day` | Clear and blue |
| `evening` | Sun low behind the scene, dark shapes, orange sky. Give it a window or lamp that shines |
| `night` | Moonlight and stars. Needs a lamp or a lit window to look at |
| `overcast` | Soft and grey, no hard shadows. The right one for rain |
| `studio` | One product on a plain sheet that curves up behind it, no sky |

- `range`: half the width that gets shadows, in metres. A cup 1, a table 3, a house 16, a village 30. **Set this one**: too large gives coarse shadows or none.
- `turn`: degrees that move the sun round. The light should come from the side.
- `backdrop`: colour of the sheet in `studio`. `air: { mist }` and `photo: { ... }` replace single settings of the look; for something close, `photo: { opening: 0.006, softness: 2.5 }` blurs the background.
- It returns what `air()` returns, for the calls in `WEATHER.md`. It stands in for the lines `setup`, `air` and `photo` that the guides show; use the one or the other.
- Shiny things mirror their surroundings without another line. Only a car wants its own `surroundings()`, see `VEHICLES.md`.

### `matter(kind, options)`

| Group | Kinds |
| --- | --- |
| Building | `stone`, `rock`, `brick`, `concrete`, `plaster`, `tile`, `tegel`, `marble`, `boards` |
| Wood | `wood`, `timber`, `bark` |
| Metal | `metal`, `rust` |
| Things | `ceramic`, `plastic`, `painted`, `leather`, `cloth`, `rug`, `plain` |
| Outdoors | `ground`, `asphalt`, `sand`, `snow`, `leaf` |

`color` changes the colour and keeps the pattern. `vary`, `stain`, `moss` (0 to 1) make it older, `bump` deeper, `along: 'x'` turns the grain, and `stick: true` is for things that move. More in `PLACES.md`.

### `makeReal(object, options)`

Gives every plain coloured material a real surface. `as` names the kind by colour, or one kind for everything: `{ as: 'metal' }`. What is not named becomes `painted`, which is safe. `calm` 0 to 1 takes the brightness out of toy colours, `wear` how used it looks, `still: true` for scenes where nothing moves. Glowing and transparent things and pictures stay as they are.
It changes surfaces and light, not shapes: a block person stays a block person, now of painted wood. For a real-looking result, build the main things again with more parts.

### A subject that is not in the guides

1. Look at the thing in your mind, or look it up: what parts does it have, how large are they in metres, what is each made of?
2. Round things come from `lathe(outline, material, pos)`: `[[radius, height], ...]` up the outside and down the inside. `sharp: true` keeps corners. Boxes always with a small `corner`; nothing real has perfectly sharp edges. Bent things: `line`.
3. Give it the small parts that nobody mentions: handle, rim, screws, seam, cable, shadow gap. They do more than any surface.
4. Put it somewhere: a table with a wall behind it, a street with a kerb. A thing alone in emptiness never looks real, except in `studio`.
5. Two or three kinds of material next to each other, and one thing out of line: a crooked book, an open door.

## Which guide to read

Open the guides that the scene needs, and leave the others:

| The scene has | Read | Parts |
| --- | --- | --- |
| one thing, a table, a product, or a scene to convert | this page is enough | `three-real` |
| a house, land, trees, water, anything outdoors | [PLACES.md](PLACES.md) | `three-world` |
| coconut palms, banana plants, rice fields, terraces | the same guide, "Plants of the tropics" | `three-tropics` |
| a certain hour, night, street lamps, rain, lightning, passing hours | [WEATHER.md](WEATHER.md) | `three-weather` |
| a room, window light, rain on the glass, a lamp that goes on or off | [ROOMS.md](ROOMS.md) | `three-room`, `three-glass` |
| a car or a race | [VEHICLES.md](VEHICLES.md) | `three-car`, `three-race` |
| a whole place to build, or a video that shows how it is made | [BUILDING.md](BUILDING.md), then the guides above | |
| sound that fits the picture | [SOUND.md](SOUND.md), then the end of the guide above | `scripts/*_sound.py` |

The camera, moving and simple shapes come from the engine; what the examples use:

| Helper | Content |
| --- | --- |
| `aim([x, y, z], [x, y, z], lens)` | Camera: where it is, what it looks at, lens in mm. Larger is closer |
| `linear(t, start, length)`, `smooth(...)` | From 0 to 1, beginning at `start` and lasting `length` seconds; `smooth` begins and ends gently |
| `mix(a, b, k)` | Between two numbers, or two lists such as places |
| `keys(t, [[second, value], ...])` | Moves through several values, also lists |
| `rand(i)` | A number 0 to 1, always the same for the same `i` |
| `box([w, d, h], pos, material, parent, corner)` | `pos` is its middle, not its foot. `corner`: how round, 0 for sharp |
| `cylinder(radius, height, pos, material, parent)`, `ball(radius, pos, material, parent)` | A cylinder stands upright; `pos` is its middle |
| `line([[x, y, z], ...], thickness, material, parent)` | A bent rod, wire or rope |
| `mesh(geometry, material, pos, parent)` | Any Three.js geometry. Its cylinders lie along y: add `.rotateX(pi / 2)` to let them stand |
| `place(o, pos)`, `rotate(o, x, y, z)`, `pivot(pos)` | Move, turn in degrees, and an empty handle to group things. `place` sets the place itself, it does not add to it: to lift a thing, write where it stood plus the height |

**What they return.** `box`, `ball`, `cylinder`, `line`, `lathe`, `mesh`, `pivot`, and furniture such as `table`, are the object itself: give it to `place`, `rotate`, `show`, or as `parent`. Bigger things that can do something, such as `person()`, `room()` and `car()`, keep their object in `.o`. A wrong `parent` (`cup.o` for a `pivot`) gives no error: the thing lands at `[0, 0, 0]` of the world.
**Growing and shrinking** goes along z, from the middle, so move the middle too, in every scene and also when it is empty. Coffee that rises in a mug, seen from close by:
```js
const mug = pivot([0, 1.2, 0.75]);
lathe([[0, 0.002], [0.034, 0], [0.04, 0.01], [0.042, 0.09], [0.038, 0.09], [0.036, 0.012], [0, 0.01]], matter('ceramic', { color: '#E9E1D2' }), [0, 0, 0], mug);
line([[0.041, 0, 0.075], [0.068, 0, 0.066], [0.066, 0, 0.034], [0.04, 0, 0.024]], 0.005, matter('ceramic', { color: '#E9E1D2' }), mug);
const coffee = cylinder(0.037, 0.002, [0, 0, 0.02], matter('ceramic', { color: '#2A1509' }), mug);
const jet = cylinder(0.0025, 1, [0, 0, 0.5], material('#DDE8EA'), mug);
animate((t) => {
  const full = smooth(t, at('pour'), 1.5), level = mix(0.02, 0.078, full), top = 0.3;
  place(coffee, [0, 0, level]); show(jet, full > 0 && full < 1); jet.scale.z = top - level; place(jet, [0, 0, (top + level) / 2]);
  aim(...framing([0, 1.2, 0.84], { show: 0.13, up: 48, turn: -15, lens: 70 }));
});
```
**Steam** over something hot is one line, not a row of balls: `const hot = steam([0, 0, 0.078], { parent: mug, height: 0.17 })`, before `animate`. `width`, `amount` (how thick), `speed` and `seed` are options, and `hot.on(0..1)` in `animate` lets it begin with a word.
Inside a `room()` write `inside` in place of `matter`. A drink reads best as a dark disc in an open cup; behind see-through glass it turns pale and grey.

`direction` in `setup()` turns the sun away from straight above, in degrees: `[62, 0, -62]` is low and from the left, `[62, 0, 62]` from the right, a first number near 90 is sunset. With `dayTime` it no longer counts.

Include only the parts you use, always in this order, because each one builds on those before it. It is the order for every skill with 3D:
`three`, `three-camera`, `three-model`, `three-photo`, `three-world`, `three-real`, `three-tropics`, `three-weather`, `three-room`, `three-car`, `three-race`, `three-glass`, `three-blocks`, `lipsync`, `gnm-person`.

## What looks false, and why

| It looks | Usually |
| --- | --- |
| like plastic or a toy | no `vary` and `stain`; every colour too bright. Real wood, tile and leaves are darker and greyer than you expect |
| flat | sun behind the camera. Turn `direction` so it comes from the side, and lower it |
| like a model on a table | nothing far away, or no mist. Add hills at 100 metres and trees between |
| cut out and pasted | things stand on a clean edge. Put grass, stones and bushes where the building meets the ground |
| repeated | one tree everywhere. Two or three `seed`s, `scale` in `places` |
| dirty instead of old | moss everywhere. It grows on top, low down and in joints; 0.3 to 0.6 is enough |
| foggy and grey | `mist` too short. Use about twice the distance to the hills |

## Getting it right

- **Speed.** The example, about 1,600 tiles, 52 trees and thousands of tufts, takes about 0.08 seconds a picture with 4 samples at 1920×1080 on the laptop it was made on: right for the final video, not smooth in Studio. Without `photo()` it takes about 0.02 seconds.
  To watch it play smoothly in Studio: `studio.py preview <p> --light`. Still slow: fewer `twigs` for trees far away, then fewer tufts. Water draws the whole scene again for every sample; lower its `detail` or leave it out while working.
- **Shadows** reach as far as `range` in `setup()`. For a whole village, 30; larger gets coarse.
- **Subtitles.** Put water, grass or shadow under them, and keep the building higher.
- **One stretch of water per scene.** It is flat and level; no river downhill.
- People seen from nearby, animals and vehicles other than the two cars are not here; the crowd in `grandstand` is only for a distance. Models come with `vlow-blender-live`, in the same scene.

## Common Mistakes

- `build` says a name is already used → all parts and your scene share one scope. Give your own things longer names, such as `deskLamp` for `lamp`.
- `Math.random()` or `Date.now()` → `rand(i)` and the `t` of `animate`, or the picture differs every time it is drawn.
- `pop`, `enter` or `hide` inside `animate` → outside it, once: `animate` runs for every picture.
- Creating surfaces or trees inside `animate` → create them once outside.
- `dayTime(...)` before `photo(...)` → it reads the exposure once, so call `photo` first.
- A moving door or cart whose pattern slides → `stick: true`.
- `matter` for a window that should shine → `matter('plain', { color, glow: 0.9 })`.
- `box` with a plain colour beside `matter` → use `matter('plain', { color })`, or it stays coloured when `reveal` shows grey.
- Things under the ground or floating → take z from the same function `land` uses.

## See Also

- `vlow-threejs` — the engine: stage, timing, light
- `vlow-camera` — people and things clear of the words, shots, moves, cuts
- `vlow-blender-live` — models from a file, and every setting of `photo()`
- `vlow-visuals` — choosing the right kind of picture
