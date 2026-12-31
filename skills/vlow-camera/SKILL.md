---
name: vlow-camera
description: "The camera of a 3D scene: keeps faces and things clear of the big words, subtitles and app buttons in every video type and size, with shot sizes from close-up to full body, two people in one picture, camera moves and cuts between angles. Use when a head or object is covered by text, cut off, too small or too far away, when the user asks for a close-up, zoom, orbit or another angle, or when placing the camera in a scene with the part three."
---

# Studio Camera

For every scene drawn with the part `three`: people, models, rooms, places. Blender clips have their own `aim` in `vlow-blender`, line drawings `cameraPath` in `vlow-visuals`, and the drawn 3D looks `shot` in `vlow-templates`.

## Quick Start

Include `three-camera` after `three`. Say where the top of the subject is and how much of it to show; the camera finds its own place:
```html
<part name="three">
<part name="three-camera">
<script>
  const head = [0, 0, 1.7];                      // top of the head: x, y, height
  animate((t) => {
    aim(...framing(head, { show: 0.4 }));        // from the waist up, below the words
  });
</script>
```
`build` knows where the words of this video type and size are, so the same line works in `short`, `film`, `interview`, `explainer` and `promo`, also inside `<full>`. It leaves a small gap at the edges: in `short`, where 560 to 1248 is safe, the head begins at 638.

## `framing(top, options)`

| Option | Meaning |
| --- | --- |
| `show` | How much below `top` is seen in the free area, in units of the scene. What is lower continues under the words or buttons |
| `wide` | How much has to fit from left to right, for two people or a long thing. `top` is then the middle between them |
| `turn`, `up` | Degrees around the subject (positive: seen from the right) and from above |
| `lens` | mm, 50 by default. 24 to 35 shows more of the place, 70 to 100 is calm and flat, good for faces |
| `area` | Another free area `[left, top, right, bottom]` in pixels of the picture. Needed when the scene moves or hides its subtitle with CSS, which `build` does not see. The one it uses is `clearArea` |

It gives `[position, target, lens]`, the values of `aim`. By hand, `aim(pos, target, lens, shake, t)` still does everything.

## Shot sizes, for a person of 1.7 metres

| Shot | `show` in a tall video | `show` in a wide one | For |
| --- | --- | --- | --- |
| Close | 0.25 | 0.35 | a feeling, a punchline |
| Waist up | 0.4 | 0.75 | talking to the viewer, hands that gesture |
| To the knees | 0.6 | 1.1 | more of the place |
| Whole body | 1.8 | 1.8 | walking, clothes, arriving in a place |

In a tall video less is enough, because the picture goes on under the app buttons: more than twice `show` is really visible.

One unit is a metre in `vlow-realistic`. People of `vlow-gnm` are 10 units a metre unless they have `scale: 0.1`, so there `show` is 4 instead of 0.4. `person.top()` gives their `top`, hair included; it works only inside `animate`.
For others, count hair, a hat or a raised arm in `top`. Five centimetres too low are clearly visible in a close shot.

## Things: a cup, a tool, a product

The same `framing`, with the top of the thing. `show` is about 1.5 times its height, so a cup of 9 cm wants 0.13; with the numbers of a person it becomes a dot. In a tall video more than half of the picture lies below the thing, so look down on it: `up: 30` to `50` fills that half with the table instead of the cupboard under it, and shows what is in a cup.
```js
aim(...framing([0, 1.2, 0.84], { show: 0.13, up: 48, turn: -15, lens: 70 }));    // a mug on a table of 75 cm
```
Is it large enough? In a `snap` the thing should fill at least a third of the width.

## Moves and cuts

```js
const far = framing(head, { show: 1.8 }), near = framing(head, { show: 0.4 });
aim(...mix(far, near, smooth(t, at('secret'), 1.5)));                            // moves closer on a word
aim(...framing(head, { show: 0.6, turn: -15 + 30 * linear(t, 0, DUR) }));       // slowly around
aim(...cutTo(t, [[0, both], [at('answer'), framing(ben, { turn: 25 })]]));       // cuts to who speaks
```
- With `photo()`, tell it where the cuts are, or the picture blurs across them: `photo({ cuts: [at('answer')] })`.
- Following someone who moves: calculate `top` from `t`, and give it to `framing` inside `animate`.

As advice:
- One move per scene, on the word that gives it a reason. Slow is enough: 5 to 10 percent closer already feels alive.
- Two people: both first, then the one who speaks, each from their own side. Keep the camera on one side of them, or they seem to change places.
- The end of one scene and the start of the next are the same shot, or clearly different ones. Slightly different looks like a mistake.

## Common Mistakes

- Still covered → the subtitle was moved with CSS, or `top` is lower than the hair. Look at a `snap` in the middle of a sentence.
- The lawn in front of a `room()` is in the picture, or furniture stands in the way → the camera is too far back. In a tall video it stands about `show` × `lens` ÷ 10 metres away: a whole body with 35 mm needs 6 metres. Show less, use a smaller `lens` (not below 24 for faces), or make the room deeper.
- `mix` between `turn: 0` and `turn: 180` goes straight through the subject → change `turn` itself inside `framing`.
