# Rooms and windows

Part of the skill `vlow-realistic`; read `SKILL.md` first.

Contents: a room with daylight, rain on the window by day and by night, a car that passes outside, and the sound of a room.

## A room (`parts/three-room.html`)

```html
<part name="three">
<part name="three-photo">
<part name="three-world">
<part name="three-room">
<script>
  setup({ ambient: 0.22, sun: 5, tint: '#D6E6F6', direction: [58, 0, -68], range: 6 }); air({ mist: 160 }); photo({ ...INDOOR, samples: 8 });
  land([60, 60], () => -0.5, matter('ground'));
  scatter(tree(), [[-10, 6, -0.5, 0, 1], [-13, -1, -0.5, 80, 1]]);

  room([4, 4, 2.7], { floor: inside('tegel'), walls: inside('plaster', { color: '#C9D2C4' }), windows: [{ wall: 'left', at: 0.2, sill: 0.85, size: [1.6, 1.4], blinds: 12 }] });
  table([0.3, 1.4, 0], { size: [1.4, 0.65, 0.75] }); chair([0.2, 0.75, 0], { turn: 200 });
  shelf([1.4, 1.84, 0], { size: [0.8, 0.28, 1.9] }); framed([0.7, 0.5], [0, 1.99, 1.65]); potted([-1.6, 1.6, 0]);
  const small = shadeLamp([0.75, 1.5, 0.75]); small.on(0.4);

  animate((t) => aim(mix([1.3, -3.2, 1.5], [0.9, -2.8, 1.4], smooth(t, 0, DUR)), [-0.1, 1, 0.95], 26));
</script>
```
| Call | Content |
| --- | --- |
| `room([width, depth, height], options)` | Floor in the middle of `pos`. A wall is only seen from inside, so the camera may stand behind the front wall and still look in |
| `windows` | Up to 4: `{ wall: 'left', 'right', 'back' or 'front', at, sill, size: [w, h], panes: [across, up], blinds, curtain }`. `at`: metres from the middle of the wall; `blinds`: number of slats, about 12, half open and fixed; they hang in front of the glass, so for rain on the window from nearby leave them out; `curtain`: a colour |
| `soft`, `bounce`, `fill` | Light of the sky through the glass; light that comes back from the sunny spot (it has no shadow: `bounce: 0` when that spot is behind a person); what is left in the darkest corner |
| `haze`, `dust` | How well the sunbeams and the dust in them are seen. The result has `haze(0..1)` for `animate` |
| `inside(kind, options)` | `matter` for indoors. The kinds that fit: `boards` (floor), `tegel` (tiles of 30 cm), `timber` (furniture), `cloth`, `rug` |
| `bed`, `table`, `chair`, `shelf`, `potted` | `(pos, { turn, wood, ... })`, as in `table([0, 1, 0], { size: [1.2, 0.6, 0.75] })`. `size` in metres: bed `[1.5, 2.05]`, table `[1.2, 0.6, 0.75]` (width, depth, height), shelf `[0.9, 0.28, 1.9]`; the seat of a chair is at 0.46. `pos` is the middle on the floor, so half the depth away from the wall. They face the camera; `turn: 180` lets a chair look at a desk behind it; a table with `drawer: true` is a nightstand |
| `rug`, `framed`, `curtain`, `drape`, `pillow` | `drape([w, d], drop, pos, material)` is any cloth laid over something. `framed(size, pos, { draw })` takes a function that paints on a canvas |
| `shadeLamp(pos, { height, power })` | A lamp on a table, with `on(0..1)`. Needs `three-photo` |

- **The sun decides the picture.** Light must reach something worth seeing: a bed, a table, a wall. If the sunny spot falls outside the picture, turn the sun (`direction`, or `turn` of `dayTime`), not the furniture.
  | Sun straight in through | morning, 8:00 | afternoon, 16:30 |
  | --- | --- | --- |
  | the left window | `turn: 196` | `turn: -12` |
  | the back window | `turn: 106` | `turn: -102` |
  | the right window | `turn: 16` | `turn: 168` |

  Add 15 to 30 and the light from a left window falls further back, on the wall behind the furniture; from a right window, further to the front.
- **One bright side.** One large window from the side with a darker far wall looks better than light everywhere. Raise `fill` only when things get lost.
- The view outside is bright and pale, as in a photo. Put a tree or a hill there; an empty horizon looks false.
- `dayTime` works here as well, with the part `three-weather`: the spot of sun wanders over the wall when hours pass. Use `INDOOR` in place of `FILM`, and `range: 6`, or shadows become coarse.
- People or walls look pale and washed out: lower `exposure` in `photo()` first, to about 1.4. Judge it in the widest and in the closest scene, they differ.
- Metal mirrors the room by itself, seen once when the scene begins.
- Use `inside` for your own things too. Other materials do not know that they are indoors and glow in dark corners.
- A person from `vlow-gnm` is ten times too large here: give `person()` the option `scale: 0.1`.
- Something lived-in makes a room: a chair that is not straight, a crooked rug, books that lean.
- Windows and lamps get softer shadows from more `samples`: 8 is good, 4 shows steps.

## Rain on the window (`parts/three-glass.html`)

```html
<part name="three">
<part name="three-photo">
<part name="three-world">
<part name="three-weather">
<part name="three-room">
<part name="three-glass">
<script>
  setup({ range: 7 }); const sky = air({ mist: 60, clouds: 0.8 }); photo({ ...INDOOR, samples: 8, exposure: 2.5 });
  land([60, 60], () => -0.6, matter('ground'));
  scatter(tree(), [[-4.6, 9.5, -0.6, 0, 1], [3.9, 11, -0.6, 90, 1.1]]);

  const home = room([4.4, 4.2, 2.75], { windows: [{ wall: 'back', sill: 0.95, size: [1.9, 1.35], panes: [2, 1], curtain: '#B9A98C' }] });
  table([0, 1.68, 0], { size: [1.7, 0.62, 0.76] }); const small = shadeLamp([-0.62, 1.68, 0.76]);

  const glass = wetGlass(home, { far: 9 }), shower = rain({ area: [-9, 3, 9, 14], ground: -0.55 }), day = dayTime(sky, { turn: 212 });
  animate((t) => {
    const back = smooth(t, DUR * 0.4, 2.5);                                    // from the glass to the room
    day(16.5, { rain: 1 }); shower.fall(1); shower.wet(1); small.on(1);
    glass.fall(1); glass.mist(mix(0.2, 0.5, back)); glass.soft(mix(0.5, 0.12, back));
    aim(mix([0.32, 1.52, 1.6], [0.2, -2, 1.45], back), mix([0.42, 2.1, 1.58], [0, 1.9, 1.2], back), mix(34, 26, back));
  });
</script>
```
| Call | Content |
| --- | --- |
| `wetGlass(room, { far, size, speed, detail })` | Wets every window of `room()`. Each drop is a lens that shows the garden upside down. `far`: metres to the trees outside; `size`: larger drops; `speed`: how fast they run |
| `fall(0..1)` | How many drops: some stay, some run, stop, let go and leave a clean path with small beads |
| `mist(0..1)` | How misty the glass is, most of all at the edges. Drops wipe it away where they run |
| `soft(0..1)` | How blurred the garden is behind the glass, as when a camera looks at the drops: 0.5 close to the glass, 0.1 from inside the room |
| `shine([x, y, z], { color, power, window })` | Light of a street lamp that comes in through the wet glass: on the wall appears the window, full of the shadows of drops and trails. Returns `on(0..1)`, or `on(0..1, [x, y, z])` for a lamp that moves. `window`: which one, 0 is the first |
| `seen([[x, y, z, power, color], ...])` | Up to 4 other lamps outside that become discs and sparks in the glass, such as the lamps of a car. Call it in `animate` |

By night the lamps of `streetLamps` become soft round discs behind the glass and a spark in every drop, without anything extra:
```js
const street = streetLamps([[-4.6, 14.2, -0.65], [2.9, 14.2, -0.65], [10.4, 14.2, -0.65]]), glass = wetGlass(home, { far: 14 });
const outside = glass.shine([10.4, 13.1, 4.1], { power: 0.75 });             // the head of the third lamp
animate((t) => { day(22, { rain: 1 }); street.on(1); outside(1); small.on(1 - linear(t, 7, 0.07)); /* rain, glass and aim as above */ });
```
A car that passes (add `three-car`): first its light wanders over the wall, then the car is seen behind the glass.
```js
const passer = car({ color: '#7A2F2A' }), beam = glass.shine([20, 12.4, 0.1], { power: 1.5, color: '#FFF0D8' }), PASS = DUR - 1.4;
animate((t) => {
  const x = 9.5 * (PASS - t);                                               // metres to the right of the window, at 34 km/h
  rotate(place(passer.o, [x, 12.4, -0.58]), 0, 0, 180); passer.roll(-x); passer.lights(1);
  beam(smooth(x, 34, -12) * smooth(x, 1, 6), [x - 1.9, 12.4, 0.1]);         // out when it is no longer coming towards us
  glass.seen([[x - 1.95, 11.85, 0.08, 1.3 * smooth(x, -1, 5), '#FFF0D8'], [x + 1.95, 11.85, 0.12, 0.45 * (1 - smooth(x, -4, 5)), '#FF2A18']]);
});
```
- The light runs against the car: coming from the right it crosses the left wall, from the far corner towards the camera. Its lamps are lower than the window, so the spot is high on the wall.
- Do not hide the car before it comes; let it wait far away, or the preview stops for a moment when it appears.
- Sound: `rs.spray` for the tyres and a little `rs.engine`, both `through` the window, with `gain` and `pan` from the same `x`.
- Let the light of `shine` come from the side, so it lands on a wall the camera can see. It is brightest when the lamp in the room goes out: put the click of `room.switch` there.
- Keep `streetLamps` at least 11 metres from the room: their light does not know walls, and `shine` brings in what comes through the window.
- Houses across the street with a few lit windows, `matter('plain', { color, glow: 1.3 })`, give the night more colours.

- **Begin close, then step back.** From 60 cm the drops tell the story, from 4 metres they are only a texture. The way between them is the best moment.
- Put something with light and dark outside: trees against a pale sky. In front of an even sky drops are hardly seen.
- **Warm against grey.** One small lamp near the window makes the rain outside feel cold. It is mirrored in the glass and in the drops.
- `rain` stays out of the room by itself, and nothing in the room becomes wet.
- Every wet window takes one more picture of the outside, so keep to one or two in a scene. Needs `three-photo`.
- Sound: `room.through(ws.rain(...))` for the rain outside and `room.pane(...)` for drops on the glass, both softer as the camera goes back.

## Sound of a room (`scripts/room_sound.py`)

A clock, a lamp switch, the air of the room, and the outside as heard through a window:
```python
# begin with the first lines in SOUND.md, up to s = scene("<p>")
SFX, SECONDS = s.sfx, s.seconds
birds = ws.birds(lambda t: max(0, 1 - t / 8), SECONDS)
rs.save(SFX / "birds.wav", *room.through(birds, SECONDS, open=0.55, side=0.2))   # side: where the window is, 0 left, 1 right
rs.save(SFX / "clock.wav", *room.clock(lambda t: 1, SECONDS, side=0.75))         # every=0.5 for an alarm clock, size=1.6 for a large one
rs.save(SFX / "switch.wav", *room.switch([(9.9, 1)], SECONDS))                   # (second of the click, loudness)
rs.save(SFX / "still.wav", *room.still(lambda t: 1, SECONDS))
```
- `through` works for every sound from outside: rain, thunder, crickets, a street. `open` 0 is thick closed glass, dull and far; 1 is wide open. Birds in the morning 0.55, rain behind a closed window 0.45, thunder 0.25.
- `room.pane(lambda t: 1, SECONDS, side=0.5)`: single drops on the glass, close by. Lay it over `through(ws.rain(...))`. Worked: rain 0.6, pane 0.3, thunder through a window 0.4, clock 0.25.
- The click comes with the first light. With `flicker(t, start)` that is `start + 0.25 * rand(1)`, not `start`; `rand` is in `scene_time`.
- Always lay `still` under it, very softly: complete silence between two ticks sounds like a fault.
- Let one thing stop so another is heard: the clock stands out when the birds fall silent. Keep the click away from a tick.
- Volumes that worked: birds 0.5, clock 0.4, switch 0.7, still 0.09; about half of that under a voice.
