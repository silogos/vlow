# Characters that talk

Part of the skill `vlow-blender-live`; read `SKILL.md` first.

A body whose arms, mouth and eyelids get a new shape in every picture does not need bones. Split it:

1. **Stiff parts come from Blender.** Head with hair, trunk, hands, shoes: `merge()` each around its own hinge, at the origin. Measurements the scene needs, such as shoulder positions, thickness of the arms or colours, go along as a custom property:
   `scene["rig"] = json.dumps({...})`, read with `JSON.parse(m.info.rig)`.
2. **Soft parts are calculated in the scene.** Arms and legs are tubes along a curve, the mouth is a small grid lying on the face, eyelids are half spheres that turn. Write them once as a part, `scenes/parts/<name>.html`, for all characters and scenes.
3. **Acting is a list with words as times**: pose, face, where to look, walk to, hold. Every picture calculates the whole body from `t` with that list, so a new recording moves everything along.

| Ready in every scene | What it is |
| --- | --- |
| `loud(t)` | How loud the voice is at second `t`, 0 to 1. Use it to open the mouth. Before the voice exists it follows the estimate |
| `SENTENCES` | `[[start, stop], ...]` for every sentence of the scene, to know who is talking: `loud(t)` belongs to the character whose sentence it is |
| `grain(material, strength, size, true)` | Fine bumps on a material of your own. With `true` they stick to a shape that is calculated anew, which then needs an attribute `rest`: a fixed place for every point |

- `m.part(name)` may be hung on a `pivot` of your own. Inside a GLB y points up; turn the part once by 90 degrees around x and all numbers from Blender fit again.
- The rig can be read only after loading. Build the characters in the first call of `animate`, not before it.
- A calculated shape needs `frustumCulled = false`, or it disappears when it leaves its first place.
- Moving a character over from rendered clips? Keep the same names and numbers, and put a picture of the clip next to a `snap` of the same second. Compare poses first, light last.
- Cloth with a pattern: give the tubes a `uv` as well, with one more column of points than sides, so the pattern closes. Take the picture from the material of the model with the same name.
- Black hair and leaves come out differently from Cycles: more `reflections()` for the hair, a darker `paint()` for leaves that shade each other in Blender.
