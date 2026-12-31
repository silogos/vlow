# Building a place step by step

Part of the skill `vlow-realistic`; read `SKILL.md` first.

## When the user asks for a place

They only have to name it: "a Toraja house by a rice field, early morning". Fill in the rest yourself, say in a few lines what you chose, and start. Ask only when the answer changes everything, such as a real building that has to be recognised.

1. **Write the place down**, in metres: the main building with its parts, what it stands on, what grows there, what is far away, where the sun is, where the camera is.
   For a real kind of building, look up its shape first: roof form, number of posts, materials. Do not mix styles, and say what you simplified.
2. **Grey shapes first.** Build everything with `reveal({ pattern: 0, bumps: 0, age: 0 })` and `snap`. If it is not recognised in grey, no surface will save it. Compare the proportions with a picture if the user gave one.
3. **Add one trick at a time**, in the order of the nine tricks below, and look at a full-size picture after each. Changing five things at once hides which one is wrong.
   Nobody can look, because the browser does not start here? `build` still finds mistakes in the code. Say which seconds were never seen, and ask the user to look.
4. **Fix what looks false**, with the table "What looks false" in `SKILL.md`, then show the user.

## The nine tricks behind it

Each can be asked for, seen and corrected on its own, and `reveal` shows them one by one, for a video about how it is made.

| # | Trick | What it does | Call |
| --- | --- | --- | --- |
| 1 | Procedural geometry | Real parts instead of one box: a roof of thousands of tiles | `roof`, `land`, `boulder`, `tree`, `box` |
| 2 | Shadow mapping | What the sun does not see is dark; low sun from the side shows shape | `setup({ sun, direction, range })` |
| 3 | Procedural texture | Stone and wood are calculated, not a photo, so they never repeat | `matter('stone')` |
| 4 | Normal mapping | Joints and grain catch the light although the wall is flat | `matter(..., { bump })` |
| 5 | Weathering | Moss, streaks, and every tile a slightly other colour | `matter(..., { moss, stain, vary })` |
| 6 | Instancing | One twig, thousands of copies, almost free | `scatter`, `places` |
| 7 | Atmospheric fog | The further, the paler; gives depth and size | `air({ mist })` |
| 8 | Color grading | The final colours, like a film camera | `photo({ ...FILM })` |
| + | Planar reflection | The world is drawn once more, upside down, in the water | `water` |
