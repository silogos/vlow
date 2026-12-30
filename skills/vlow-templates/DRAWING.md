# Drawing with the looks

For scenes that contain `<part name="look">` (or `<part name="look-stick">` and so on). The picture is 1080×1920, x to the right, y down.
The same commands work in every look. The 3D looks take the same numbers and can do more; that is at the end.

```html
<part name="look">
<sfx name="boing" at="at('late')">
<script>
  const tom = new Actor({ at: [300, 1500], shirt: 'blue', cut: 'curly', extra: ['glasses'] });
  animate((t) => {
    sky('sky'); ground(1480, 'grass');
    thing('house', [760, 1490], 1);
    tom.act(t, [[0, 'walk', 520], [at('late'), 'surprised'], [at('run') - 0.1, 'run right', 1300, 0.8]]);
    if (t > at('late')) bubble('Oh no!', tom.top);
  });
</script>
```

`animate(f)` calls `f(t)` for every picture and draws everything again, so position and size are always calculated from `t`. What is written first is behind.

## Characters

`new Actor({ ... })`: `at` [x, y] of the feet · `size` (1 is about 600 px tall) · `shirt` `pants` `hair` `skin` (`skin`, `skin2`, `skin3`) `hat` `shoe` colours · `cut`: short, long, bun, curly, bald · `extra`: list of cap, crown, helmet, chef, party, glasses, beard, tie, cape · `roll`: degrees the whole character is turned.

`tom.act(t, list, k)`: `list` is `[[second, 'movement', where, seconds], ...]`.
- `where`: x, or [x, y], to go there; reached when the next movement begins, or after `seconds`. Leave it out to stay.
- A side can be added: `'point left'`, `'run right'`.
- `k` from 0 to 1 lets the character appear: `linear(t, 0.2, 0.3)`.

| | Movements |
| --- | --- |
| moving | stand, walk, run, sneak, jump, fly, fall, dance, carry, push |
| talking | talk, wave, point, present, call, yes, no |
| feeling | cheer, idea, think, shrug, surprised, scared, sad, cry, angry, love, dizzy |
| doing | sit, type, read, sleep, stir, sweep |

After `act`, `tom.hands` ([left, right]), `tom.top` (above the head) and `tom.middle` are points on the page: `thing('phone', tom.hands[1], 0.5)`.
With a voice, `talk` moves the mouth by its loudness.

## Things

`thing('tree', [x, y], size, options)`: `[x, y]` is where it stands. Options for all: `color`, `k` (0 not there yet, 1 there), `turn` (degrees), `flip`.

- **Outdoors:** tree, pine, bush, flower, cactus, plant, mountain, rock, cloud, sun, moon, star, bolt, drop, fire, house, building, shop, tent, bridge, fence, flag, sign
- **Inside:** desk, chair, sofa, bed, lamp, door, window, shelf, board, clock, ladder
- **Moving:** car, bus, bike, boat, plane, rocket, balloon
- **Animals and creatures:** cat, dog, bird, fish, robot, ghost, brain, bone, face
- **Objects:** laptop, phone, tv, camera, bulb, lock, key, chart, magnifier, megaphone, gear, book, letter, box, bag, gift, bottle, umbrella, ball, bomb
- **Food and money:** cup, burger, pizza, cake, apple, coin, money, piggy, trophy
- **Signs:** heart, arrow, tick, cross

Own options: `text` on board, sign, phone, laptop, tv, shop and coin · `open` 0–1 on door and lock · `on` for lamp, bulb and rocket · `hot: t` for steam on cup · `wind: t` on flag · `flap: t` on bird · `t` on bomb · `turns` on clock · `grow` 0–1 on chart · `floors` and `lights` on building · `wave` on robot · `height` on ladder · `spin` on sun · `look`, `mood`, `talk`, `closed`, `brows` on face (for a moon or a cup with a face).
A wrong name stops the scene with a message that lists all names.

## Around them

| Command | Does |
| --- | --- |
| `sky(top, bottom)` | the background, one colour or a gradient. The big words change their colour by themselves when it would make them hard to read |
| `ground(y, color, bumps)` | everything below y; `bumps` makes hills |
| `view(x, y, zoom)` | the camera, for everything drawn after it: this point in the middle |
| `bubble('Hi!', tom.top, { k, dx, size, think: true })` | a speech or thought bubble; `\n` for a new line |
| `burst(x, y, n)` | rays that fly out while n goes from 0 to 1 |
| `confetti(t, t0)` | confetti from second t0 |

**Your own things:** `object([x, y], size, k, () => { ... }, turn)` with these inside, measured from [x, y]:
`rect(x, y, width, height, color, corner)`, `oval(x, y, rx, ry, color)`, `shape([[x, y], ...], color, { soft: true })`, `bar([[x, y], [x, y]], thickness, color)`, `mark(points, thickness, color)` for a line, `dot(x, y, r, color)`, `words('text', x, y, size, color)`.

**Colours:** names, so that a look can translate them: `accent-1 accent-2 ink paper white cream dark gray metal red orange yellow green leaf grass blue sky water glass purple pink brown wood sand wall floor street night skin skin2 skin3 hair`. `C.accent1` and `#RRGGBB` work too.

**Numbers over time:** `linear(t, start, seconds)` and `smooth(...)` go from 0 to 1, `spring(t, start, seconds)` overshoots a little, `hop(t, start, seconds, height)` goes up and down, `mix(a, b, n)` is a value or point between two, `keys(t, [[second, value], ...])` runs through a list, `rand(i)` is a fixed random number.

## Helper parts

- `<part name="timer">`: `countdown(second, 3)` shows a ring that runs out. Place it with `#<scene>-timer { left: …; top: … }`. Include it before a part that moves it.
- `<part name="three">` (skill `vlow-threejs`) for a real 3D object, as in `product-spotlight`.

## Names that are taken

The parts share one space with your scene. Do not declare: `sin cos abs exp pi rad clamp linear smooth spring hop mix keys rand color shade page clock steps ink beat view render animate ops shape oval rect bar thick mark dot words object trace look sky ground actors Actor face wear body star blob wheel thing bubble burst confetti staged noise grain stroke fill detail lens orbit put sharp`, nor `DUR WORDS BLOCKS C tl $ find at end enter pop pulse hide count`, which every scene has.

## The 3D looks

`cartoon realistic anime lowpoly voxel stopmotion plush balloon statue hologram retro puppet`. All draw the same models, each in its own way. The commands above work with the same pixels; new are:

| Command | Does |
| --- | --- |
| `orbit(turn, up, near)` | turns the camera around the scene: degrees to the side, degrees higher, and 0 to 1 closer (negative: further away). Call it first in `animate`. A slow turn, `orbit(-8 + 4 * t)`, is what makes a scene feel like 3D |
| `view(x, y, zoom)` | the picture itself moves: `view(540, 860)` pushes everything 100 pixels down, away from the words |
| `thing(name, at, size, { up: 300 })` | in the air: `at` is where one sees it, `up` how many pixels above the ground it hangs. Its shadow falls on the ground below |
| `put(name, [x, y, z], size, options)` | a thing at a place in the world: to the right, away, up. `[0, 0, 0]` is the ground under pixel 540, 1450; a character is about 2.9 tall |
| `sharp([x, y, z])` or `sharp([x, y])` | what the lens is focused on; the rest gets softer |
| `sky(top, bottom)` | dark colours also dim the light |
| `ground(y, 'floor')` | with `floor`, `wood`, `brown` or `metal` a room: a wall and a skirting board stand at the back |

- More options for things: `face` (degrees it turns to the side) · `open` on box (cardboard flaps) · `text` on bowl and coin · `empty` on bowl.
- `cat`: `pose` sit, stand or sleep · `t` moves tail and eyelids · `look: [x, z]` from -1 to 1 · `closed`, `squint`, `tilt` · `mood: 'open'` opens its mouth · `iris` colour. `dog`: `t`, `look`, `closed`, `tilt`.
- All things of the flat looks exist in 3D; a wrong name stops the scene with a message that lists them.
- A thing in a hand: `thing('cup', tom.hands[1], 0.5)`. After `act`, `tom.o` is the Three.js object, so `tom.o.position.z += 1` lifts a character onto something, `tom.face = -40` before it turns them, and `tom.mouth('grin')` after it changes the mouth.
- `object(...)`, `words`, `bubble`, `confetti` and `burst` stay flat, in front of the picture.
- `realistic` shows people as wooden figures in real clothes, on purpose: a face that is almost real looks strange. Let animals and things act there. `bars([[width, depth, height, x, y, z], ...])` puts invisible bars before the sun, for the light of a window.
- `statue`: call `act` with a fixed second, so the figure stands still. `retro` has very large pixels: keep things big. `hologram` needs the dark: a light sky becomes night by itself.

**A new thing** is a list of shapes, 100 pixels to a unit, `[to the right, away, up]`, the ground at 0. All looks can draw it, melted, folded or in cubes:

```js
THINGS.mushroom = (o) => [S.tube([[0, 0, 0, 0.25], [0, 0, 1, 0.2]], 'cream'), S.ball([0, 0, 1.1], [0.8, 0.8, 0.5], o.color || 'red', { cut: [[0, 0, 1, 1]] })];
```

`S.ball(middle, radius or [x, y, z], colour)` · `S.tube([[x, y, z, radius], ...], colour)`, thick or thin along the way · `S.box(middle, [width, depth, height], colour, { corner })` · `S.plate([[x, z], ...], depth, colour)`, an outline with a thickness · `S.turned([[radius, z], ...], colour)`, as on a potter's wheel · `S.ring(middle, [radius, thickness], colour)`.
Options: `turn: [x, y, z]` in degrees · `cut: [[nx, ny, nz, d]]` keeps only the side the arrow points to · `minus: true` takes the shape away · `alone: true` does not melt with its neighbours · `at` for plate and turned. Text: `{ text, at, size, color }`.
Something that moves by itself goes into `ALIVE` with `make` and `pose`; look at `cat` in `parts/solid.html`.

**A new 3D look** is one file `parts/look-<name>.html`: include `solid`, change `STYLE` (smooth, folded or cubes, the material of a colour, the light), and set the camera with `photo()`. The shortest example is `look-lowpoly.html`. Wood, cloth, marble, cardboard, clay and fur are in `parts/surface.html`.

Also taken in 3D: `S STYLE skin facets cubes form build THINGS ALIVE BRICKS HAIR EXTRAS SIDES UNIT PX MIDDLE BACK HIGH TILT N inks take used shelf world3 depth ray cap eye mouths around across wheels flaps px built settled popping inside flat along overlay front onPage write skies behind`, and with `surface`: `NOISE SURFACES surface fur`.
A name that is declared twice leaves the scene empty.

## Puppets by lamplight

`look-puppet` has a 3D stage and lamps, but its people are flat drawings: each one is drawn anew on a sheet that stands upright and faces the front, takes the light and casts a shadow. So keep the camera in front of them. A light sky becomes evening by itself. Places are written as in `put()`: to the right, away, up.

| Command | Does |
| --- | --- |
| `lantern([x, y, z], { on, power, color, swing, length, shade })` | a hanging lamp that lights everything around it. `on` 0 to 1 · `power` 100 to 400 · `swing` degrees · `length` of the wire · `shade` its colour, or `false` for light without a lamp. Call it in every picture, always in the same order; the first two cast shadows. Without any, one lamp shines from above |
| `shot([x, y, z], [x, y, z], lens, sharp)` | the camera at the first place, looking at the second. `lens` in mm, larger is closer · `sharp`: the place in focus |
| `journey(t, [[second, from, to, sharp], ...], lens, speed)` | the camera through several views in one flowing move. `speed: [[x, y, z], [x, y, z]]` is how fast it already moves at the first view and still moves at the last, so the next scene can take over without a stop |
| `grey(k, [x, y, z], [tom])` | 1 is black and white; on the way to 0 the colour travels through the space from this place, a lamp for example: near things first, the far end last. With `[x, y]` it spreads around a pixel instead. Actors in the list keep their colours |
| `drawing3(k, [x, y, z], [tom], { grow })` | the stage as a blue technical drawing. On the way to 0 the real stage is laid over it from this place, one six-sided tile after the other. `grow: true` with `k` from 0 to 1 lets the drawing itself spread. Actors in the list stay real. `mesh.userData.grid = 0.46` draws tiles on a floor of your own |
| `new Actor({ world: true, at: [x, y] })` | stands at a place in the world instead of a pixel. In `act` the places are then meant in the same way |
| `tom.up = 0.95` | stands that much higher, on a stool for example |
| `detail: 340` | pixels per unit of a person's drawing. Raise it for somebody seen very close |
| `cloth` | jacket, uniform, apron, plaid, stripes, plain |
| `tom.mood = 'suspicious'` | the face: calm, suspicious, shocked, happy, tired, pleading, weary. `''` leaves it to the movement |
| `tom.feel(t, [[0, 'calm'], [1.2, 'shocked']])` | the same, changing in time, with a blink in between. Call it in every picture, before `act` |
| `speaks: true` | the mouth moves with the words of the script |

- The face follows the body by itself: a raised or stretched hand pulls the eyes, turns and tips the head a moment later, and the body leans the other way. An action on the `left` is mirrored completely. An action of your own does the same through `spread`, `arms`, `look`, `turn` and `lean`.
- `thing('box', { world: tom.hands[0].world, scale: 1 }, 0.5)` puts something exactly into a hand.
- `mood({ ambient, sun })` after `sky()` sets the moonlight, for a scene in which the lamps are still out.

Also taken here: `outline3 hung LANTERNS halo lantern shot journey effects overlaid HOLE3 FULL3 disguise swap grey drawing3 HX HY HZ BR BLOW BTOP FLAT MOODS heed sided drawFace dressed WIDE3 TALL3 SOLE3 INK3 RIM3 sheet3 paper3 HATS drawPerson`, and the names of `surface`.

## Horror

`look-horror` paints every video dark by itself: dim colours, haze, grain, a dark edge. New are the light and the close pictures. They only work in this look and in `look-ink`, which draws the same pictures with a pen.

```html
<part name="look">
<script>
  const nan = new Portrait({ size: 0.98, cut: 'bun', hair: '#B0A99B', shirt: 'brown', cloth: 'flowers', age: 1 });
  animate((t) => {
    view(540, 1100, 1 + 0.02 * t); chamber({ y: 1180 }); hanging([330, -200], 420, 1, 3 * sin(t * 1.4));
    doorway([800, 1190], 1, { behind: 'head' });
    nan.draw(t, { at: [310, 760], turn: 0.7, look: [0.9, 0], open: 1.3, brows: 0.9, mouth: 'o' });
    sink(1110);
  });
</script>
```

| Command | Does |
| --- | --- |
| `darkness('lamp')` | the kind of dark: `lamp`, `moon`, `memory` (black and white), `fire`. Call it first |
| `light([x, y], reach, strength, tint)` | a light in the room. Faces and hands are shaded from its side. Without one, a weak light falls from above |
| `flicker(t)` | a dying lamp: multiply a strength with it |
| `chamber({ y, wall, floor, panel })` | a room: wall, dark lower part, floor boards from `y` on |
| `hanging([x, y], length, strength, swing)` | a bulb on a wire, which is also a light |
| `new Portrait({ at, size, skin, hair, cut, shirt, cloth, age, side })` | a close face with shoulders; a head is about 400 pixels tall. `cut`: short, long, bun, curly, bald, wet · `cloth`: plain, plaid, flowers, dots, stripes · `age` 0 to 1 · `side: -1` looks left |
| `.draw(t, { view, turn, tilt, look, open, brows, mouth, eyes, tears, k })` | `view`: front, side, back · `mouth`: flat, smile, sad, o, grin, scream · `eyes`: dark, white (they glow), black · `open` 0 to 1.6 · `brows` -1 angry to 1 afraid |
| `claw([x, y], [x, y], size, { dir, spread, curl, flip })` | a long bony arm from the first point to the wrist, and its hand. `dir`: where the fingers point, 90 is down |
| `doorway([x, y], size, { open, behind, eyes, glowing })` | a door with a curtained window. `behind`: head, bun, ears, hands, or a function that paints · `open` 0 to 1 · `eyes` in the gap |
| `wallclock([x, y], size, hour, minute, t)` | an old clock with a pendulum |
| `shadowOf(() => { ... }, blur, strength)` | only the shadow of what is drawn inside: `shadowOf(() => claw(...), 18, 0.7)` |
| `sink(y)` | the picture fades to black from here down, for words that stand low |

- **Black ink:** `look-ink` turns light into paper, half shadow into pen lines and night into solid black, so plan every picture as light against dark: a pale face before a dark wall, a black tree before the moon. `red(() => thing('balloon', [300, 700], 0.6))` keeps one thing red; in `horror` it is drawn as usual. `look.tone = 2.8` makes everything lighter. White eyes become black ones with a white point.
- Words low and small, like in a film, are a few lines of CSS in `scenes/parts/cast.html` of `horror-story`. They stand at 1050–1246: lower down the apps put their own texts. That is why the scenes look at `view(540, 1100)`, which lifts the picture, and `sink(1110)` makes the dark behind the words.
- `Actor` and `thing` work as always and suit wide pictures; use `Portrait` for the moment that counts.
- `night-camera` is a 3D look with a filter on top. `since(2, 14, 5)` sets its clock, `static2(t, second, seconds)` breaks up the picture.

Also taken here: `layer edge glow onGlow stains DARKNESS gloom faded lights darkness light flicker toLight painted boxOf sink within2 area stripe cloud2 inside2 taper curve CLOTH3 HEAD SIDE BUST BUST_SIDE sitters Portrait claw chamber doorway GHOSTS hanging wallclock shadowOf edge2 wasBegin wasEnd red`, and with `ink`: `tones halo onTones PAPER BLACK pen darkEnd darkBegin`.

## Block world

- 55 of the things exist as blocks; a missing one is named in the error. Build it from boxes or take another.
- Shapes drawn with `object(...)` stay flat, in front of the 3D picture.
- `view(x, y, zoom)` moves the 3D camera. Things with a smaller y stand further back.
