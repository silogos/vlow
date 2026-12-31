# Houses, land, plants and water

Part of the skill `vlow-realistic`; read `SKILL.md` first.

## A place outdoors

```html
<part name="three">
<part name="three-photo">
<part name="three-world">
<part name="three-real">
<script>
  realistic('morning', { range: 18 });

  const ground = (x, y) => 0.3 * hills(x * 0.2, y * 0.2) - (y < -4 ? 1 : 0);
  land([80, 60], ground, matter('ground'), [0, 15, 0]);
  water([40, 12], [0, -9, -0.5]);

  box([8, 5, 1], [0, 3, 0.4], matter('stone', { moss: 0.6 }));
  box([6, 4, 2.6], [0, 3, 2.2], matter('wood'));
  roof([9, 7], [5, 0.05], 2.6, [0, 3, 3.5], matter('tile', { moss: 0.4, vary: 0.8 }));

  scatter(tree(), places(20, [-30, 9, 30, 30], { height: ground }));
  scatter(tuft(), places(4000, [-16, -3, 16, 9], { height: ground, keep: (x, y) => Math.abs(x) > 4.5 || y < 0 }));

  animate((t) => aim(keys(t, [[0, [-11, -13, 5]], [DUR, [-7, -15, 2.5]]]), [0, 3, 2.4], 32));
</script>
```
The complete example, a house by a pond that goes from grey shapes to finished, is `examples/with-world`.
`three-photo` is optional; it comes from `vlow-blender-live` and gives soft shadows and the finish. Without it, everything else works, `realistic` too.

## The calls (`parts/three-world.html`)

It builds on the engine of `vlow-threejs`: x goes right, y away from the camera, z up, and one unit is one metre. Keep real sizes, because patterns are in metres too.

| Call | Content |
| --- | --- |
| `matter(kind, options)` | A surface for `box`, `land`, `mesh` and the rest. Kinds: `stone`, `wood` (planks), `tile`, `ground`, `asphalt`, `rock`, `bark`, `leaf`, `plaster`, `plain` |
| its options | `color`; `size`, width of a stone, or how much larger the pattern is; `bump`, depth in metres; `along` `'x'`, `'y'` or `'z'`, direction of planks; `moss`, `stain`, `vary` 0 to 1; `mossColor`; `sway`, wind; `glow`; `stick: true` for things that move |
| `reveal({ pattern, bumps, age, shadows })` | How much of each trick is visible, 0 to 1, for all surfaces of the scene. Works inside `animate` |
| `roof([w, d], [w, d], height, pos, material, { tile })` | Separate tiles on four sides, from the eaves to the ridge. `[5, 0.05]` on top gives a ridge, a gable needs the same width twice, `[5.4, 4.5], [5.4, 0.05]`, two roofs above each other give a bend as on a Javanese house. `pos` is the middle of the eaves. Returns the number of tiles |
| `land([w, d], (x, y) => z, material, pos, cells)` | Ground, hills and mountains |
| `hills(x, y, seed)` | Soft random heights, about -1 to 1. Multiply `x` and `y` by a small number for wide hills |
| `scatter(things, places)` | Copies of `[geometry, material]`, `tree()` or `tuft()` |
| `places(n, [x0, y0, x1, y1], { height, keep, scale, seed })` | Random places on the land. Or write a list yourself: `[x, y, z, turn, scale]` |
| `tree({ height, crown, twigs, color, drop, seed })`, `tuft()`, `boulder(seed)`, `twig()` | Things to copy. `drop: 1` hangs like a willow, a bush is `{ height: 1.3, crown: 0.85, twigs: 180 }`; `crown` is its radius and has to shrink with `height` |
| `joined([[geometry, spot(pos, turn, scale)], ...])` | Several shapes as one, for your own thing to copy. The turn in `spot` is three angles in radians, `rad(90)`; the turn in `places` is in degrees |
| `air({ horizon, top, mist, glow, clouds })` | Sky and mist in one colour. `glow` colours the sky around the sun and shows the sun itself, for morning and evening; `clouds` 0 to 1. It returns an object whose `mist(metres)` changes it inside `animate` |
| `water([w, d], pos, { color, ripple, mirror, detail })` | A pond, lake or wet rice field. With `film: 0.5` it is rain on a road instead: a thin wet film with puddles, laid 1 cm above the ground |
| `FILM` | Settings for `photo()`. Override one after it: `photo({ ...FILM, exposure: 1.2 })` |

What is missing, such as flags, fences or carved wood, is written in the scene with `box`, `line`, `cylinder` and `joined`. When several videos need it, add it to this part.

## Plants of the tropics (`parts/three-tropics.html`)

```html
<part name="three-world">
<part name="three-tropics">
<script>
  const sky = air({ mist: 190 });                                      // riceField needs what air() returns
  land([120, 100], (x, y) => 0.1 - (Math.abs(x) < 13 && y > 1 && y < 33 ? 1 : 0), matter('ground'), [0, 20, 0], 160);   // lower where the field lies
  riceField(sky, [-12, 2, 12, 32], { plots: [3, 5] });
  scatter(coconutPalm({ seed: 1 }), [[7, -1, 0, 0, 1], [-15, 20, 0, 90, 1.05]]);
  scatter(bananaPlant({ seed: 2, fruit: true }), [[-4.6, -1.2, 0, 0, 1]]);
</script>
```
| Call | Content |
| --- | --- |
| `coconutPalm({ height, lean, fronds, length, nuts, color, seed })` | For `scatter`. `height` 9 is the trunk, `lean` 1.3 how far the top hangs over, both in metres. The two lowest leaves are dry |
| `bananaPlant({ stems, height, torn, fruit, color, seed })` | A clump for `scatter`, about 4 metres high with its leaves. `torn` 0 to 1: how far the wind has split them; `fruit: true` hangs a bunch with its flower on the tallest stem |
| `riceField(sky, [x0, y0, x1, y1], { plots, ripe, grown, z, step, bend, gap, bank, seed })` | Rice in water with grassy banks. `plots: [across, deep]`; `ripe` 0 green to 1 gold with ears; `grown` 0 seedlings to 1; `z`: the water of the front row; `step`: how much higher each next row lies, 0.7 for terraces; `bend`: how wavy the banks are. Returns the number of `plants` |

- The water in the field shows the colours of the sky and follows `dayTime`, but not the plants. It costs almost nothing, unlike `water()`.
- **Terraces:** `{ plots: [2, 11], step: 0.7, ripe: 0.8 }`, with the camera low in front and looking up. The sides of the hill are open: let the field run on past the edges of the picture, and lay land behind it at the height of the last row.
- Seen from eye height a flat field is only a green strip. Put the camera at 2.5 metres or more when the field matters.
- Palms belong in the sky: place them so the crown stands above hills and roofs. Two `seed`s with a different `height` and `lean` are enough for ten.
- Large and slow? A `gap` of 0.32 instead of 0.24 needs almost half the plants.

## Showing how it is made

Grey shapes that turn into a finished place, one trick per sentence, make a good video by themselves:
```js
const on = (second) => smooth(t, second, 0.7);
reveal({ shadows: on(at('shadows')), pattern: on(at('patterns')), bumps: on(at('patterns')), age: on(at('moss')) });
```
Start with the finished picture for a second, then take everything away. If a number of tiles or leaves is spoken or shown, count it: `roof()` returns it.
