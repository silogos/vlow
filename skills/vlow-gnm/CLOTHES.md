# Clothes

Part of the skill `vlow-gnm`; read `SKILL.md` first.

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
