---
name: vlow-gnm
description: "Realistic 3D people for a video, made from a few lines of description with Google's GNM Body: height, build, man or woman, skin, hair or hijab, glasses, clothes. A wardrobe of outfits to mix and change: shirts, jeans, batik, gamis. They talk with lip sync, gesture, blink, look around and show moods, drawn live without rendering. Use when the user asks for GNM, a realistic 3D person, a presenter, an avatar without a photo, or a group of different people in a 3D scene, or clothes and batik on a 3D person."
---

# Studio GNM People

GNM Body is Google's model of the human body: numbers go in, the shape of a person comes out. It is not a generator that understands text or photos.
You turn the user's words ("a stout man in an orange shirt") into a small JSON file. The studio makes one GLB file of it, and the scene moves it by the words of the script.

## Before the first person

`python3 skills/vlow-gnm/scripts/person.py --model` says whether the model file is there, where it belongs and where to get it. It is one download of 75 MB, free, Apache-2.0, also for commercial use. **Ask the user before downloading.**
A file somewhere else: set the variable `GNM_BODY` to it. The script needs numpy, and uses the Python inside Blender when numpy is missing. The GNM package itself is not needed.

## Quick Start

`people/budi.json`. Everything is optional:
```json
{ "height": 168, "build": 0.5, "seed": 3, "skin": "#B98058", "hair": { "style": "short", "color": "#1B1411" }, "top": { "style": "tshirt", "color": "#EB5A2C" } }
```
`video.json`:
```json
"visual": { "tool": "gnm", "items": { "budi": { "source": "people/budi.json", "format": "glb" } } }
```
`scenes/<id>.html`:
```html
<part name="three">
<part name="three-model">
<part name="three-photo">
<part name="lipsync">
<part name="gnm-person">
<script>
  setup({ sky: '#59636F', ambient: 0.25, sun: 1.6, direction: [48, 0, -36], range: 30 });
  reflections(0.18); shadowFloor(120, 0, 0.35);
  photo({ samples: 4, sky: 0.5, tone: 'photo', exposure: 1.1 });
  const budi = person(loadModel('budi'), { at: [0, 0], turn: 0 });
  animate((t) => {
    budi.act(t, { pose: [[0, 'stand'], [at('hello'), 'wave'], [at('this'), 'explain']], face: [[0, 'smile']], look: 'camera' });
    aim([0, -24, 14.8], [0, 0, 14.5], 50);
  });
</script>
```
Then `python3 studio.py media <p>`. 10 units are 1 metre, so a person is about 17 high with the eyes near 15.5. The feet stand on 0, the face looks towards -y.

**Another shot, or another video type?** `vlow-camera` keeps the head clear of the words by itself: `aim(...framing(budi.top(), { show: 4 }))` inside `animate`. `top()` is the highest point of the person, hair included. The camera above fits a person of 170 cm in `short`.

**In a scene in metres**, such as `room()` and everything else in `vlow-realistic`: `person(model, { scale: 0.1, at: [0.4, 1.2] })`. `at`, the camera and `range` are then in metres too, so the camera above becomes `aim([0, -2.4, 1.48], [0, 0, 1.45], 50)`. Do not shrink `person.o` yourself: the threads of the cloth would become too coarse.
Someone who talks in a room, complete:
```html
<part name="three">
<part name="three-camera">
<part name="three-model">
<part name="three-photo">
<part name="three-world">
<part name="three-room">
<part name="lipsync">
<part name="gnm-person">
<script>
  setup({ ambient: 0.4, sun: 5, tint: '#FFE9CC', direction: [74, 0, -50], range: 6 }); air({ mist: 160 }); photo({ ...INDOOR, samples: 4 });
  land([60, 60], () => -0.5, matter('ground'));
  room([4, 4, 2.7], { floor: inside('boards', { along: 'y' }), walls: inside('plaster', { color: '#D9C9AE' }), windows: [{ wall: 'left', at: 0.2, sill: 0.85, size: [1.6, 1.4], curtain: '#B9A98C' }], bounce: 0 });
  shelf([1.05, 1.84, 0]); framed([0.6, 0.45], [-0.75, 1.99, 1.6]); potted([-1.1, 1.5, 0]);   // [x, y, height] in metres, 0 is on the floor; the back wall is at y = 2
  const budi = person(loadModel('budi'), { at: [0, 0.3], scale: 0.1 });
  animate((t) => {
    budi.act(t, { pose: [[0, 'explain']], look: 'camera' });
    aim(...framing(budi.top(), { show: 0.6, lens: 35 }));
  });
</script>
```
This is a start, not the room of every video: put in it what the words are about, so that a sentence about a lamp shows a lamp, and change the camera or the pose with it.
Here the sun passes behind the person and lands on the wall. If you turn it or move the person, look at a `snap`: an edge of sunlight across the body looks like a fault. `bounce: 0` because light that comes back from a sunny wall behind someone shines through them, as a white line under the chin.
More about rooms: `skills/vlow-realistic/ROOMS.md`. Your own things, such as a cup with `lathe`, also need the part `three-real`, before `three-room`. The order of all parts is in the `SKILL.md` beside it.

## The person

| Key | Values |
| --- | --- |
| `height` | centimetres. The model knows adults only; a small height gives a small adult, not a child |
| `build` | -2 thin, 0 average, 2 stout, 4 very heavy |
| `woman` | 0 man (default) to 1 woman: face, shoulders, waist and hips |
| `seed`, `variety` | another number is another person: face, proportions, hands. 0 is the average face. `variety` 0.5 is milder, 1.5 stronger |
| `head` | size of the head. 1 is real, 1.15 to 1.3 looks drawn |
| `skin`, `eyes` | colours. `lips` 0 to 1: how red |
| `hair` | `style`: `none`, `buzz`, `short`, `bob` (parted, to the shoulders), `bun`, `hijab` (covers the shoulders), and `color`, for the hijab too. With `hijab`: `long`: `true` is a khimar to the hips, longer behind; `veil`: `true` or a colour is a niqab from below the eyes to the chest, tied behind the head |
| `brows`, `glasses` | thickness of the brows, 0 for none. `glasses`: `true` or a colour |
| `outfit` | a finished set from the wardrobe, such as `casual`, `office`, `batik-parang`, `gamis`, `denim-jacket`. The list: [CLOTHES.md](CLOTHES.md) |
| `top` | `style`: `tshirt`, `longsleeve`, `polo`, `shirt` (collar, buttons, cuffs, pocket), `gamis` (a dress to the floor, worn without `bottom`), and `color`. `pattern`: a print, see [CLOTHES.md](CLOTHES.md). `fit`: `slim`, `regular`, `loose`. `sleeves`: `short` or `long`. For a shirt also `pocket`: `false`, and `buttons`: a colour |
| `bottom` | `style`: `trousers`, `shorts`, and `color`. `fit`: `slim`, `regular`, `loose` |
| `over` | worn over the top, a gamis too: `style`: `jacket` (zip, standing collar, pockets) or `cardigan`, and `color`. `open`: 1 as usual, 0.5 nearly closed, 0 closed |
| `shoes` | sneakers in this colour, or `null` for bare feet |
| `raw` | single numbers of the model: `{ "face_004": 1.5, "skel_neck": 0.1 }`. The useful range of `face_` and `body_` is -3 to 3 |

Colours can still change in the scene: `loadModel('budi').paint('Bottom', C.accent1)`. Only `Skin`, `Bottom` (its shadows and worn places stay), `Buttons`, `Glasses`, `Lashes` and `Veil` take a new colour that way. `Top`, `Over`, `Stitches`, `Hair`, `Brows`, `Shoes`, `Mouth` and `Eyes` keep their colours in their points: change those in the JSON.

**Clothes in detail**, in [CLOTHES.md](CLOTHES.md): every outfit, mixing parts, batik and other prints, fabrics, and changing clothes in the middle of a video. Without it people are dressed well too.

Looking for a face? Make a row of seeds and let the user choose. Keep the JSON in the series folder when the person returns in the next episode.

## Acting

`person(model, { at: [x, y], turn, scale, seed, sentences, say, language, own })`. `turn` is in degrees. Give everyone in a scene another `seed`, or they blink together. `sentences: [1, 3]` are the sentences of this scene that this person says, counted from 1; leave it out when only one person speaks, `[]` only listens, as in `vlow-lipsync`.

`act(t, {...})` inside `animate`:

| Setting | What it does |
| --- | --- |
| `pose` | `[[second, name], ...]`. The movement begins at that second; start it 0.1 to 0.2 before the word, as people do |
| `face` | `[[second, name], ...]`: `calm`, `smile`, `laugh`, `surprise`, `sad`, `angry`, `doubt`, `curious` |
| `look` | `'camera'`, a place `[x, y, z]`, or `[[second, place], ...]`. Someone else: `other.where('head')` |
| `takes` | seconds from one pose to the next, 0.55 |
| `talk` | 0 to 1: how much hands and head move along with the voice |
| `bones` | `{ spine_2: [nod, turn, tilt] }` in degrees, added at the end |
| `mouth` | `false`: the lips keep still, for a voice from off screen |

Poses: `stand`, `fold`, `open`, `explain`, `offer`, `me`, `point`, `side`, `idea`, `wave`, `think`, `hips`, `good`, `peace`, `hold`, `shrug`.
Breathing, blinking, small shifts of weight and lip sync happen by themselves. `vlow-lipsync` is needed only for several speakers or odd spellings.

**A pose of your own** says where the hands are, not how the joints turn, so it fits every body:
```js
{ right: { to: [0.1, -0.3, 0.6], elbow: [0.6, -1, 0], palm: [-1, 0, 0], fingers: [0, 0, 1], curl: [0, 0.1, 0.1, 0.1, 0.1] }, left: 'down', trunk: [4, 0, 0], head: [0, 0, 5] }
```
Each is `[outward, up, forward]` from the shoulder, for the left arm as for the right; 1 is the length of the arm. `to`: the wrist. `elbow`: where the elbow points. `palm`, `fingers`: where they face. `curl`: thumb to little finger, 0 straight to 1 closed.
Put it in the list instead of a name, or name it with `own: { poses: { ... } }`.

## Getting it right

- **Look at full-size pictures** of every pose from the camera of the scene, from the side too.
- **Hands stay out of the body by themselves.** The file holds the distance to the clothed trunk at every place around it; forearm, palm and fingers are pushed out the shortest way. The face, the other hand, other people and things in the scene are not part of that.
- **Not too close.** From about `show: 0.4` (in metres) the face looks natural; closer, hair and eyes give away that it is a model. End a video on a smile or a gesture instead of a close-up.
- **Best from the knees or the waist up.** The people stand; they do not walk or sit by themselves. Legs can be turned with `bones`, but the feet do not stay on the ground on their own.
- **Folds are made once**, with the arms down, and then move along with the bones. Arms high above the head pull the cloth in a less natural way.
- **Prints are for tops and the gamis only.** Trousers, jackets, hijab and shoes have one colour. Other garments, such as a blazer with lapels, a skirt or a hat: add one to `person.py`, or dress the GLB in Blender and export it with the same names of bones and shapes (`vlow-blender-live`).
- **Room between people.** Below 60 cm (6 units) apart, sleeves of neighbours go through each other.
- **Elbows and shoulders** lose some thickness when bent far. This version of GNM Body has no correction for that.
- **Size.** About 14 to 22 MB and 180,000 to 260,000 triangles each, a little more with a jacket. Making one takes 15 to 35 seconds on a laptop, and up to two minutes in a cloud sandbox. Far away or many people: fewer `samples` in `photo()`. Playing in Studio is smoother with `preview <p> --light`. Without a graphics chip, as in many cloud sandboxes, every picture takes seconds: work with `samples: 1` and a few `snap`s, and set it back before the render.
- `media` makes a person again when the JSON changes. After changing `person.py` itself, change the JSON too, or delete the old file in `assets/gen/`.

## Real people

The faces belong to nobody. Do not tune one until it looks like a real person without that person's permission, and do not present these people as real witnesses or customers.
GNM learned mostly from adults in North America and Europe, so other proportions may need `raw` and `height`.

## Changing it

A new garment, hairstyle, fabric, print or pose for everybody, or people that do not look real enough: [CHANGING.md](CHANGING.md) says which script does what, and what was learned.

## Related skills

- `vlow-blender-live`: `loadModel`, `photo()`, lamps and rooms
- `vlow-lipsync`: the sounds, `say`, and who says which sentence
- `vlow-realistic`: a place for the person to stand in
- `vlow-templates`: drawn characters, when real-looking is not needed
