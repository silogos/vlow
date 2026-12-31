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
Include `three-room` and the other parts of the place before `lipsync` and `gnm-person`.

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
| `outfit` | a finished set from the wardrobe, see below |
| `top` | `style`: `tshirt`, `longsleeve`, `polo`, `shirt` (collar, buttons, cuffs, pocket), `gamis` (a dress to the floor, worn without `bottom`), and `color`. `pattern`: a print, see below. `fit`: `slim`, `regular`, `loose`. `sleeves`: `short` or `long`. For a shirt also `pocket`: `false`, and `buttons`: a colour |
| `bottom` | `style`: `trousers`, `shorts`, and `color`. `fit`: `slim`, `regular`, `loose` |
| `over` | worn over the top, a gamis too: `style`: `jacket` (zip, standing collar, pockets) or `cardigan`, and `color`. `open`: 1 as usual, 0.5 nearly closed, 0 closed |
| `shoes` | sneakers in this colour, or `null` for bare feet |
| `raw` | single numbers of the model: `{ "face_004": 1.5, "skel_neck": 0.1 }`. The useful range of `face_` and `body_` is -3 to 3 |

Colours can still change in the scene: `loadModel('budi').paint('Bottom', C.accent1)`. Only `Skin`, `Bottom` (its shadows and worn places stay), `Buttons`, `Glasses`, `Lashes` and `Veil` take a new colour that way. `Top`, `Over`, `Stitches`, `Hair`, `Brows`, `Shoes`, `Mouth` and `Eyes` keep their colours in their points: change those in the JSON.

### Clothes

`"outfit": "batik-parang"` dresses the person at once. `scripts/wardrobe.json` holds the sets, each with a line about it: `casual`, `street`, `office`, `striped-shirt`, `flannel`, `weekend`, `batik-parang`, `batik-kawung`, `batik-megamendung`, `gamis`, `gamis-batik`, `gamis-khimar`, `gamis-cadar`, `bomber`, `denim-jacket`, `leather-jacket`, `cardigan`, `gamis-cardigan`. Add sets of your own there.
Whatever the person names as well comes first, so parts mix freely:
```json
{ "outfit": "batik-kawung", "bottom": { "style": "shorts", "color": "#A39270" }, "top": { "color": "#1F3B3A" } }
```
A print on any top: `"pattern": { "style": "parang", "colors": ["#EAD8B2", "#A9672F"], "size": 26 }`. Styles: `kawung`, `parang`, `megamendung`, `stripes`, `check`. `colors` are the two colours over the cloth's own `color`; `size` is the width of one repeat in centimetres. The two batik sets in brown keep to the traditional colours; other colours are fine too.

`"fabric"` in `top`, `bottom`, `over` or `hair` says what it is made of. Each garment has a usual one, so name it only for something else:

| Fabric | Usual for | Looks like |
| --- | --- | --- |
| `cotton` | shirts | fine even weave |
| `jersey` | T-shirt, longsleeve | knitted ribs |
| `pique` | polo | small diamonds |
| `denim` | blue trousers | slanting threads, pale on thighs, knees and folds, orange seams, back pockets |
| `twill` | other trousers, jackets | slanting threads, plain |
| `crepe` | gamis, hijab | soft and matt |
| `wool` | cardigan | thick ribs |
| `leather`, `linen`, `satin` | | grain with a shine, uneven threads, smooth with a sheen |

`stitches`: a colour for the seams of `top` or `bottom`. Threads show from about the waist up or closer; farther away they fade out so that nothing flickers, and folds, seams and shadows carry the picture.

**Changing clothes in the video**: one JSON per outfit with the same `seed`, `height`, `build` and `skin`, all at the same place, and only the worn one visible:
```js
const people = [loadModel('casual'), loadModel('batik')].map((m) => person(m, { at: [0, 0], seed: 3 }));
/* in animate */ const now = t < at('batik') ? 0 : 1; people.forEach((p, i) => { p.o.visible = i === now; }); people[now].act(t, { ... });
```
Hide the change in a fast turn of `p.o.rotation.z`. Write every `loadModel('name')` out: the build looks for the names in the scene. Each outfit is a file of its own, so keep it to about four per scene.

**Made once, worn by everybody.** A T-shirt, longsleeve, polo or shirt is sewn and draped once, on a standard man and a standard woman, and kept beside the model file in `garments/`. After that it is only fitted, on any height and build. The first use of a cut (style, sleeves, fit, pocket) takes about 15 seconds longer; colour and print do not matter. A better pattern in the scripts makes it anew by itself.
`"sewn": true` in `top` drapes it for this body alone, for a very stout person whose shirt should hang straight from the belly instead of following it. A gamis, trousers and a hijab are always draped for the person, because long cloth hangs from the body.

Looking for a face? Make a row of seeds and let the user choose. Keep the JSON in the series folder when the person returns in the next episode.

## Acting

`person(model, { at: [x, y], turn, scale, seed, sentences, say, language, own })`. `turn` is in degrees. Give everyone in a scene another `seed`, or they blink together. `sentences: [1, 3]` are the sentences this person says, `[]` only listens, as in `vlow-lipsync`.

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
Breathing, blinking, small shifts of weight and lip sync happen by themselves.

**A pose of your own** says where the hands are, not how the joints turn, so it fits every body:
```js
{ right: { to: [0.1, -0.3, 0.6], elbow: [0.6, -1, 0], palm: [-1, 0, 0], fingers: [0, 0, 1], curl: [0, 0.1, 0.1, 0.1, 0.1] }, left: 'down', trunk: [4, 0, 0], head: [0, 0, 5] }
```
Each is `[outward, up, forward]` from the shoulder, for the left arm as for the right; 1 is the length of the arm. `to`: the wrist. `elbow`: where the elbow points. `palm`, `fingers`: where they face. `curl`: thumb to little finger, 0 straight to 1 closed.
Put it in the list instead of a name, or name it with `own: { poses: { ... } }`.

## Getting it right

- **Look at full-size pictures** of every pose from the camera of the scene, from the side too.
- **Hands stay out of the body by themselves.** The file holds the distance to the clothed trunk at every place around it; forearm, palm and fingers are pushed out the shortest way. The face, the other hand, other people and things in the scene are not part of that.
- **Best from the knees or the waist up.** The people stand; they do not walk or sit by themselves. Legs can be turned with `bones`, but the feet do not stay on the ground on their own.
- **Folds are made once**, with the arms down, and then move along with the bones. Arms high above the head pull the cloth in a less natural way.
- **Prints are for tops and the gamis only.** Trousers, jackets, hijab and shoes have one colour. Other garments, such as a blazer with lapels, a skirt or a hat: add one to `person.py`, or dress the GLB in Blender and export it with the same names of bones and shapes (`vlow-blender-live`).
- **Room between people.** Below 60 cm (6 units) apart, sleeves of neighbours go through each other.
- **Elbows and shoulders** lose some thickness when bent far. This version of GNM Body has no correction for that.
- **Size.** About 14 to 18 MB and 180,000 to 260,000 triangles each, up to 23 MB and 320,000 with a jacket, and 15 to 35 seconds to make. Far away or many people: fewer `samples` in `photo()`. Playing in Studio is smoother with `preview <p> --light`. Without a graphics chip, as in many cloud sandboxes, every picture takes seconds: work with `samples: 1` and a few `snap`s, and set it back before the render.
- `media` makes a person again when the JSON changes. After changing `person.py` itself, change the JSON too, or delete the old file in `assets/gen/`.

## Real people

The faces belong to nobody. Do not tune one until it looks like a real person without that person's permission, and do not present these people as real witnesses or customers.
GNM learned mostly from adults in North America and Europe, so other proportions may need `raw` and `height`.

## Changing it

- `scripts/person.py` makes the body, clothes and hair, and writes the GLB. Places are found on the average body, where a point has the same number on everybody.
- `scripts/cloth.py` drapes cloth without Blender: `Solid` is what cloth cannot enter, `Stance` the pose it is draped in, `drape` lets it fall.
- `scripts/closet.py` keeps the garments and fits them: every point moves as the skin points near it do, which have the same number on every body, and then out of the body where it is too close.
- Folds: `creases` in `cloth.py` lays each one where cloth is pulled or pushed together (armpit, elbow, waist, crotch, knee, ankle), from a list of places in `person.py`. The simulation alone smooths them away. `hollows` darkens the valleys, `stitches` sews a row of stitches along any line on the cloth where a number passes 0.
- A jacket is the loose longsleeve from the closet, fitted over body and top and cut open. What it covers is not drawn, so nothing comes through. Another open garment can be made the same way.
- Fabrics are calculated in the shader: one line each in `FABRICS` of `parts/gnm-person.html`, and the name in `FABRICS` of `person.py`. After changing the part, `build` the video.
- `scripts/patterns.py` draws the prints as one square that repeats without a seam. A new motif is one function there. `scripts/wardrobe.json` holds the outfits.
- `scripts/faces.json` holds the shapes of the face (sounds and moods) as numbers of GNM, `scripts/woman.json` the way from the average to a woman.
- `parts/gnm-person.html` holds arms, poses and moods: `ARMS`, `POSES`, `FACES`.

### What makes people and clothes look real

Learned by making people, looking closely and correcting. Keep to it when adding a garment or a hairstyle:

1. **Sew wide, then let it fall.** Cloth that is only the skin moved outward looks like rubber. Make a pattern with room in it, straight from the chest down, and drape it. Some extra length (7 to 11 % in sleeves and trouser legs) becomes the folds at elbow, wrist and ankle.
2. **Sew with the arms as the model stands, drape with them down.** That alone makes the folds at the armpit. A stout body needs the arms less far down, or the sleeve gets caught.
3. **From the inside out.** Shoes, trousers, top, hijab: each one falls over what is already there. Leave the waistband out, or it draws a line through the top.
4. **Parts sell it.** Collar, button strip, cuffs, pocket, neckband, soles and laces, each a separate thin piece on top with a slightly darker row of stitches, do more than finer folds.
5. **First roughly, then finely**: a drape on the coarse surface, then a short one on four times as many faces. Little weight: heavy cloth stretches and piles up on the hips.
6. **Hair, brows and lashes are single hairs** over a thin dark base, each lit like the surface below it. A closed shape is a helmet. Hair needs a parting or a direction.
7. **Eyes**: the white is not white, darker below the upper lid and red in the corners; the iris has a dark rim. Without lashes a face stares.
8. **Skin has places**: red on cheeks and nose, darker below the eyes, a shadow of a beard on men.
9. **A print belongs to the flat pattern, not to the draped cloth.** Measure where it goes before the cloth falls: around the body for the trunk, flat over chest and shoulders, along the bone for sleeves. Button strip and pocket continue the print of the cloth below them; the collar is a piece of its own. A check or stripe shows every mistake, so test with those first.
10. **A long skirt** grows out of the lower edge of the top, one column for every point, with uneven pleats that open downwards. It hangs from the hips; only a third of it follows the legs.
11. **Long cloth over the arms** falls on a smooth shell around everything (`Shell` in `cloth.py`: the farthest place in every direction and at every height), not on the body itself. On the real surface it gets caught between arm and body, and fingers pull its edge aside. Drape it with the arms as low as in `stand`.
12. **What is well covered is not drawn.** The dress below a khimar or hijab is left out, except near the edge. Then it cannot come through in any pose, and the file is smaller.
13. **Judge four people at once**, thin, stout, a woman, a hijab, from the front, the side and behind, and in the poses `fold`, `me`, `think`, `hips` and `wave`. What looks right on one body breaks on the next.

## Related skills

- `vlow-blender-live`: `loadModel`, `photo()`, lamps and rooms
- `vlow-lipsync`: the sounds, `say`, and who says which sentence
- `vlow-realistic`: a place for the person to stand in
- `vlow-templates`: drawn characters, when real-looking is not needed
