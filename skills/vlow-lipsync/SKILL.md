---
name: vlow-lipsync
description: "Lip sync: the mouth of an avatar or character takes the shape of every sound (closed on m, b and p, teeth on f and v, round on o and u) instead of only opening and closing. Works with the user's own avatar, a drawn mouth or a 3D face, with a voice from any tool, in English, Indonesian and other languages. Use when the user asks for lip sync or visemes, says the mouth does not match the voice, brings an avatar with mouth pictures, or when a talking face is large on screen."
---

# Studio Lip Sync

`loud(t)` opens a mouth when the voice is loud. That is enough for a small character. A face people look at needs more: they notice when the lips stay open on "m".

This skill gives a scene the right shape at every moment. It uses the words of the script, their times and how loud the voice is, and the studio has those for every voice.
Nothing is installed and nothing is sent anywhere. It works before there is a voice too, on the estimated times.

## Quick Start

With pictures. The face lies below, and on it one small picture of the mouth area for each shape:

```html
<part name="lipsync">
<style>
  #hook-me { position: absolute; left: 90px; top: 700px; width: 470px; height: 905px; }
  #hook-me img { position: absolute; left: 0; top: 0; width: 100%; height: 100%; }
  #hook-me [data-mouth] { left: 27.2%; top: 19.8%; width: 40.2%; height: 13.8%; } /* where the mouth is on the face */
</style>
<div id="hook-me">
  <img src="assets/me/face.png" alt="">
  <img data-mouth="A" src="assets/me/A.png" alt=""> <img data-mouth="M" src="assets/me/M.png" alt=""> <!-- and the other shapes -->
</div>
<script>
  lips('#hook-me');
</script>
```

Without pictures, a mouth is drawn in an empty SVG, over a face or on a thing that talks:

```html
<svg id="hook-mouth" viewBox="0 0 200 140"></svg>
<script>
  drawnLips('#hook-mouth', { lip: '#B4524A', inside: '#4A1518' });
</script>
```

Without either, for a drawing of your own, a 3D face or a puppet:

```js
const mouth = lipsync();
everyFrame((t) => { const m = mouth(t); jaw.rotation.x = 0.3 * m.open; lipsMesh.scale.x = 0.7 + 0.3 * m.wide; });
```

## The shapes

| Shape | Sounds | Looks like |
| --- | --- | --- |
| `A` | f**a**ther, c**u**p | wide open |
| `E` | b**e**d, c**a**t | half open |
| `I` | s**ee**, s**i**t | wide, teeth visible |
| `O` | g**o**, st**o**ry | round and open |
| `U` | t**oo**, **w**e | small and pushed forward |
| `M` | **m**, **b**, **p** | lips pressed together |
| `F` | **f**, **v** | upper teeth on the lower lip |
| `L` | **l**, **th** | half open, tongue behind the teeth |
| `S` | s, t, d, n, z, ch, j | teeth almost together |
| `rest` | short silence | closed, relaxed |
| `idle` | optional | the face in a pause of half a second or more, such as a smile |

All ten are best. Fewer also work: a missing shape is replaced by the closest one. For the biggest gain from a few, make `A`, `E`, `O`, `M` and `F`.
Pictures named `rest`, `shut`, `half` and `open` are understood as well, so an avatar with four mouths can start here and get more shapes later.

## Making the pictures

Use whatever is at hand: a drawing program, an image generator, a 3D program, photos the user took of their own mouth. What matters:
- Every picture of one face has the same size, light and head position. Only the mouth changes, with the chin and cheeks around it.
- Cut all shapes at the same rectangle, a little larger than the widest mouth, down to below the chin. Then one CSS rule places them all.
- With an image generator, give it the finished face and ask for one change at a time: "The same picture. Only the mouth changes: lips pressed together, as when saying M." Then cut out the rectangle and drop the rest, so the face itself never changes.
- If an edge shows, make the outer 10 to 20 pixels of the cut-out fade to transparent.
- One set per pose. A turned head needs its own set.

The face of a real person needs that person's permission. Their pictures belong in the project (`assets/`) or their series, not in `skills/`.

## Settings

`lips(sel, {...})`, `drawnLips(sel, {...})` and `lipsync({...})` take the same settings. All are optional.

| Setting | For |
| --- | --- |
| `sentences: [1, 3]` | this character says only the first and third sentence of the scene, for two people talking. One line of `script.txt` is one sentence. `[]`: only listens |
| `say: { VLOW: 'veelow' }` | how a name or an unusual word sounds. Spellings in `voice.pronounce` are used by themselves |
| `language: 'id'` | another language than the one in `video.json` |
| `lead: 0.03` | seconds the lips move before the sound, as they do in real life. Higher if the mouth looks late |
| `soft: 0.085` | seconds one shape takes to become the next. Lower is snappier, for fast speech or simple drawings |
| `blend: false` | only for `lips`: change at once, without mixing two pictures. For flat drawings with hard lines |

`mouth(t)` gives `open`, `wide`, `round`, `teeth` and `tongue` from 0 to 1, `loud`, `idle`, the two shapes `a` and `b`, and `mix`, how much of `b` is in it.
`lipsync.sounds('through')` gives the sounds of one word: `LuU`. Small letters are short, `-` is made in the throat and leaves the lips as they are.

## Languages

- **English**: a list of common words that are not said as written, and spelling rules for the rest. Good, not perfect; correct a word with `say`.
- **Indonesian and Malay**: read as written, with the usual English words in between.
- **Other languages with Latin letters**: read as written, close for Spanish, Italian, Portuguese or German, rougher for French.
- **Other alphabets**: the mouth follows the loudness, as before. For real shapes, give the words in Latin letters with `say`.

## Checking

1. Look at moments that must be right: `words <project>` lists the time of every word. Take a `snap` on an "m", an "o" and an "f". The lips must be closed, round, and on the teeth.
2. Watch the scene once with sound at normal speed. Single pictures never show whether the mouth is late.

- Mouth moves during silence, or stops too early: the word times are wrong. Correct them in `recordings/<sentence>.json`, if used, then `voice` again.
- Everything looks late or early: change `lead`.
- Mouth hardly opens: the voice is quiet there. Lips follow the loudness on purpose, so soft speech has small shapes.
- One word looks wrong: `lipsync.sounds('word')`, then `say`.

## Changing it

Everything is in `parts/lipsync.html`: the shapes as numbers (`SHAPE`), the word list (`ENGLISH`), the rules for each language, and the timing (`make`). To add a language, add a table of rules (the first one that fits is used, so put long spellings first) and choose it in `sounds`.

## Related skills

- `vlow-studio` — `at()`, `loud(t)`, `SENTENCES` and how a scene is written
- `vlow-templates` — ready characters. Their mouths follow the loudness, which suits their size
- `vlow-series` — keeping one avatar and its mouths for every episode
- `vlow-tools` — the voice, and word times from any engine
