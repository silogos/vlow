# Cars and a race

Part of the skill `vlow-realistic`; read `SKILL.md` first.

Contents: an old car, race cars with spray and a grandstand, where speed comes from, and the sound of a race.

## A car (`parts/three-car.html`)

```html
<part name="three-world">
<part name="three-car">
<script>
  const old = car({ color: '#1F6468', lower: '#E9E0C8', dust: 0.8, plate: 'VLOW 1' });
  surroundings([0, -0.5, 0.9], [old.o]);     // last, when land, trees and sky are there
  animate((t) => {
    const metres = 1.5 * Math.max(0, t - at('drives')) ** 2;
    place(old.o, [metres, 0, 0]); old.roll(metres); old.lights(smooth(t, at('lamps'), 0.3));
  });
</script>
```
It is one design, an old two-door car of no existing make, 3.9 metres long and looking towards +x. Do not turn it into a real brand by adding a badge.
- `roll(metres)` turns the wheels by the distance driven, so they never slip. `steer(degrees)`, `lights(0..1)`, `shine(0..1)`: how much it mirrors. `body` tilts on its wheels: a small turn around y when it pulls away.
- **What makes a car look real is what it mirrors**, not its shape. `surroundings(pos, [objects])` lets paint, chrome and glass mirror this very place, seen once from `pos`. It works for any shiny thing, also a model from `vlow-blender-live`.
- Then dust, low down and behind the wheels. `reveal({ age })` brings it in.
- A white glare over the windows means the sun is mirrored straight into the camera: turn `direction`, or lower `bloom`.
- Puddles: land with shallow dips, and `water` just below its surface.

For a race car, see the next section. Another vehicle is built the same way: a closed skin for the body with paint, glass and chrome as regions of it, so nothing pokes through. Copy the part to `scenes/parts/` and change `hullAt`, `topAt` and `cabin`.

## A race (`parts/three-race.html`)

```html
<part name="three">
<part name="three-photo">
<part name="three-world">
<part name="three-car">
<part name="three-race">
<script>
  setup({ ambient: 0.13, sun: 5.5, direction: [77, 0, 76], range: 13 });
  air({ horizon: '#C9A183', top: '#56698A', mist: 260, glow: '#FF9A4A', clouds: 0.7 });
  photo({ ...FILM, samples: 6, exposure: 1.2, contrast: 0.6, saturation: 1.3 });
  box([700, 13, 0.2], [300, 0, -0.1], matter('asphalt', { moss: 0, stain: 0 }), null, 0);
  water([700, 13], [300, 0, 0.01], { film: 0.5, ripple: 0.12, color: '#1C1E22' });
  scatter([new THREE.BoxGeometry(3.96, 0.35, 1), matter('plaster')], [...Array(170)].map((_, i) => [-40 + i * 4, 8.6, 0.5, 0, 1]));
  grandstand(60, [40, 12.5, 0]);

  const red = racer({ color: '#A5160A', number: '7' }), way = (t) => 40 * Math.max(0, t);   // metres at any second
  surroundings([60, 0, 1], [red.o]);
  red.tail.forEach(([x, y, z], i) => spray((t) => [way(t) + x, y, z], { seed: i }));
  animate((t) => {
    const x = way(t); place(red.o, [x, 0, 0]); red.roll(x); red.lights(1);
    aim([x - 6, 1.2, 0.36 + 0.02 * sin(t * 57)], [x + 9, 0.7, 0.95], 20);
  });
</script>
```
| Call | Content |
| --- | --- |
| `racer({ color, stripe, number })` | A low race car of no existing make, 4.6 metres, towards +x. `roll(metres)`, `steer(degrees)`, `lights`, `brakes`, `flame` from the exhausts, each 0 to 1. `tail`: where the rear tyres touch the road |
| `spray((second) => [x, y, z], { strength, puffs, life, size, height, opacity, color, seed })` | Mist and drops behind one tyre. It asks for the place at earlier seconds too, so give it a function that is right for every second. `strength` is a function as well |
| `grandstand(length, pos, { rows, full, seed, roofed })` | Seats, people and a roof, open towards -y |

**Where speed comes from**, strongest first:
1. Things close to the road and close together: wall, fence posts, kerbs, boards. An empty field stands still at any speed.
2. The camera low, 0.3 to 0.5 metres, with a wide lens: 20 to 26.
3. Blur while moving: `photo()` with 6 samples. With fewer, posts are seen double.
4. The camera reacts late: further behind when the car pulls away, then closer, with a small shake that grows with speed.

Calculate the place of a car as one function of the second, and let wheels, spray and camera all use it. For a wet track, let the sun be low and in front of the camera: then the road mirrors it. The headlights of all racers in a scene share one brightness.

## Sound of a race (`scripts/race_sound.py`)

Calculated from the same speed as the picture, so gear changes, spray and wind fit by themselves. Only Python is needed. Write `videos/<p>/sound/make.py`, run it, and place the files with `<sfx name="engine" at="0">`:
```python
# begin with the first lines of "Sound" in SKILL.md, up to s = scene("<p>")
SFX, SECONDS, speed = s.sfx, s.seconds, lambda t: min(58, 15 * max(0, t - 3.5))      # metres per second, as in the scene
rs.save(SFX / "engine.wav", rs.engine(lambda t: 1700 + 6000 * (speed(t) % 17) / 17, lambda t: 1 if t > 3.5 else 0.3, SECONDS))
rs.save(SFX / "spray.wav", *rs.spray(speed, SECONDS))
rs.save(SFX / "wind.wav", *rs.wind(speed, SECONDS, posts=4))                                     # posts: metres between fence posts
```
- `engine(rpm, throttle, seconds)`: the engine drops in rpm at every gear, and the throttle closes for about 0.07 seconds. A second car needs another `seed` and `tone`, or the two sound like one.
- `save(..., gain=, pan=)`: functions of the second. Louder when the camera is near, and a clear jump at every cut. `crackle([(second, loudness)])` is the exhaust when changing gear.
- Keep each sound its own file, so its volume can be changed in the scene. Engine about 0.55, second car, spray and wind about 0.25; lower all of them when a voice speaks.
- Take the seconds from the words with `s.at(...)`, and run it again when the voice changes them.
