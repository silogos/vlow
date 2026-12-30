# Time and weather

Part of the skill `vlow-realistic`; read `SKILL.md` first.

Contents: hours of the day, street lamps, rain, lightning, and their sound. Rain on a window is in `ROOMS.md`.

## Time and weather (`parts/three-weather.html`)

```html
<part name="three">
<part name="three-photo">
<part name="three-world">
<part name="three-weather">
<script>
  setup({ range: 16 }); const sky = air({ mist: 190, clouds: 0.4 }); photo({ ...FILM, samples: 4, bloom: 0.12 });
  box([60, 7, 0.2], [0, 0, -0.1], matter('asphalt', { stain: 0 }), null, 0);
  const road = water([60, 7], [0, 0, 0.012], { film: 0.5, ripple: 0.2, color: '#15181D' });
  box([60, 40, 0.2], [0, 23.5, -0.05], matter('ground'), null, 0); box([14, 0.4, 1.4], [0, 5, 0.7], matter('stone'));
  scatter(tree(), places(14, [-26, 9, 26, 24]));

  const street = streetLamps([[-5, 4], [5, 4]]), shower = rain({ area: [-11, -3.5, 11, 3.5] }), day = dayTime(sky, { turn: -58 });
  animate((t) => {
    const k = t / DUR, pour = smooth(k, 0.7, 0.15);
    day(mix(15, 21, k), { rain: pour, flash: lightning(t, [DUR * 0.9]) });     // first of all, before aim
    street.on([0, 1].map((i) => flicker(t, DUR * 0.55, i)));
    shower.fall(pour); shower.wet(pour); road.film(pour); road.rough(0.12 + 0.2 * pour);
    aim([0, -10, 1.5], [0, 5, 2.4], 27);
  });
</script>
```
| Call | Content |
| --- | --- |
| `dayTime(sky, { turn, moon, bright })` | Returns `day(hour, { rain, flash })`, for the hours 0 to 24: sun, moon, stars, colours of sky and mist, soft light and exposure together. Sun, tint and ambient of `setup()` no longer count |
| `turn` | Where the sun goes. At 0 it rises right and sets left; `-58` lets it set in the picture at the left, behind the house, and light the front in the morning. `moon: [x, y, z]` is a direction |
| `rain` in `day(hour, { rain })` | Clouds, not drops: 1 makes the sky grey and takes 92% of the sun. For "first it gets dark, then it rains" raise this one 2 seconds before `fall`. A sunset survives up to about 0.3 |
| `day()` returns | `{ dark, height }`: `dark` 0 to 1 for lamps and windows that go on in the evening |
| `streetLamps([[x, y, z, turn], ...], { height, color, power, haze })` | Up to 8 lamps that light everything. `on(0..1)`, or a list with one number per lamp. The arm points towards -y |
| `flicker(t, second, i)` | An old lamp that blinks before it stays on |
| `rain({ area, ground, wind, drops, splashes, size })` | `fall(0..1)`: how hard; `wet(0..1)`: how dark and shiny every `matter` is. `area`: where drops are seen landing; `ground`: a height or the function of `land` |
| `lightning(t, [seconds])` | Flashes for `flash`. Avoid several in a row: quick flashing is unpleasant, and dangerous for some viewers |
| `water(...)` | Also has `film(0..1)`, how wet the road is, and `rough(0..1)`, its ripples |

**Where the sun stands.** Its direction, seen from above, is `turn - 16` at 8:00, `turn - 168` at 16:30 and `turn - 173` at sunset, in degrees: 0 is right, 90 behind the scene, 180 left. So a sunset straight behind the house is `turn: -97`, half to the left of it `turn: -58`. It gets dark from about 17:40, half at 18:00.

| | `day` rain | `fall` | `wet` |
| --- | --- | --- | --- |
| overcast, dry | 0.8 | 0 | 0 |
| drizzle at sunset | 0.3 | 0.45 | 0.75 |
| a real shower | 1 | 1 | 1 |

**A lamp that goes on**, at a stall, a porch or a door. `lamp` is part of `three-photo`:
```js
const bulbGlass = new THREE.MeshStandardMaterial({ color: '#EADFC8', emissive: '#FFC677', emissiveIntensity: 0 });
ball(0.055, [0.25, 2.35, 2.02], bulbGlass).castShadow = false;
const bulb = lamp([0.25, 2.35, 2.02], { power: 60, color: '#FFB468', size: 0.08 });
animate((t) => { const k = flicker(t, at('on')); bulb.on(k); bulbGlass.emissiveIntensity = 8 * k; });
```

- **Wet comes late and stays.** Start `wet` a little after `fall`, and let it stay when the rain stops.
- **Night is not black.** Give it warm lamps against the blue: windows with `matter('plain', { color, glow })` whose `emissiveIntensity` follows `dark`, and one weak `PointLight` at the door.
- **Rain is seen against the light.** Put a dark wall, trees or a window behind it. Of all lamps only `streetLamps` light the drops themselves. Against a pale sky it almost disappears, as in reality.
- Passing hours: slow in the beautiful moments, around 6:15 and 17:40, and quick between them, with `keys`.
- Rain does not know roofs: it also falls inside. Keep the camera outside. Only a `room()` keeps it out. Falling drops fade out between 8 and 14 metres from the camera, so the inside of an open stall or porch looks dry from about 12 metres. `area` is only for the splashes.
- A lamp that belongs to a moving thing: a `THREE.SpotLight` added to it, in front of its body, not inside.
- `lamps` is taken by `three-photo`; give your own list another name.

## Sound of the weather (`scripts/weather_sound.py`)

Rain, thunder, crickets, birds and a breeze, calculated from the same functions as the picture. Write `videos/<p>/sound/make.py`, run it, and place the files with `<sfx name="rain" at="0">`:
```python
# begin with the first lines of "Sound" in SKILL.md, up to s = scene("<p>")
SFX, SECONDS = s.sfx, s.seconds
pour = lambda t: linear(t, s.at("rain"), 1.5)                       # 0..1, as `fall` in the scene
rs.save(SFX / "rain.wav", *ws.rain(pour, SECONDS), fade=0.5)
rs.save(SFX / "thunder.wav", *ws.thunder([(8, 400)], SECONDS))       # (second of the flash, metres away)
rs.save(SFX / "night.wav", *ws.night(lambda t: 1 - pour(t), SECONDS))
rs.save(SFX / "birds.wav", *ws.birds(lambda t: max(0, 1 - t / 5), SECONDS))      # how many of them sing
rs.save(SFX / "breeze.wav", *ws.breeze(lambda t: 1 - pour(t), SECONDS))
```
- Thunder follows the flash by itself, one second for every 340 metres. 200 metres cracks, 1,500 only rumbles.
- Birds are busiest in the morning, sing less at noon and stop at dusk, just when the crickets begin; let the two overlap for a second. Another `seed` gives other birds.
- Crickets stop when it rains. Volumes that worked: birds 0.3, breeze 0.22, night 0.3, rain 0.5, thunder 0.55; about half of that under a voice.
