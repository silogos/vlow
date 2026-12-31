# Changing how people are made

Part of the skill `vlow-gnm`; read `SKILL.md` first.

- `scripts/person.py` makes the body, clothes and hair, and writes the GLB. Places are found on the average body, where a point has the same number on everybody.
- `scripts/cloth.py` drapes cloth without Blender: `Solid` is what cloth cannot enter, `Stance` the pose it is draped in, `drape` lets it fall.
- `scripts/closet.py` keeps the garments and fits them: every point moves as the skin points near it do, which have the same number on every body, and then out of the body where it is too close.
- Folds: `creases` in `cloth.py` lays each one where cloth is pulled or pushed together (armpit, elbow, waist, crotch, knee, ankle), from a list of places in `person.py`. The simulation alone smooths them away. `hollows` darkens the valleys, `stitches` sews a row of stitches along any line on the cloth where a number passes 0.
- A jacket is the loose longsleeve from the closet, fitted over body and top and cut open. What it covers is not drawn, so nothing comes through. Another open garment can be made the same way.
- Fabrics are calculated in the shader: one line each in `FABRICS` of `parts/gnm-person.html`, and the name in `FABRICS` of `person.py`. After changing the part, `build` the video.
- `scripts/patterns.py` draws the prints as one square that repeats without a seam. A new motif is one function there. `scripts/wardrobe.json` holds the outfits.
- `scripts/faces.json` holds the shapes of the face (sounds and moods) as numbers of GNM, `scripts/woman.json` the way from the average to a woman.
- `parts/gnm-person.html` holds arms, poses and moods: `ARMS`, `POSES`, `FACES`.

## What makes people and clothes look real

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
