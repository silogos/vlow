# Several templates in one video

Part of the skill `vlow-templates`; read `SKILL.md` first.

One story can go through many templates, a new one in every scene: a parody, a "same story in ten styles", a channel trailer. For everything else, one look and one format is calmer.

1. Start a project of the type `short` and write one story first. Then give each sentence the template that tells it best: a question → `quiz`, a list → `checklist`, a doubt → `versus`, "it broke my heart" → `x-ray`.
2. In every scene file: `<theme name="<template>">` for its colours and fonts, and its drawing. Copy the template's part into `scenes/parts/` under a name of its own (`quiz.html`), since several are called `cast.html`, and rename `<part name="look">` inside it to the real look, such as `<part name="look-crayon">`.
3. Keep something the same all the way through, or the story falls apart: one character with the same clothes, one thing that returns, one voice, one tune. Put them in one shared part and include it after the look; `Actor` and `thing` draw them in the style of each scene.
4. Short scenes need short silences: `(pause between scenes 0.3)` on top of the script.
5. The 3D looks take a few seconds more before the first picture, once per look. Shapes are kept and used again by all scenes, so twenty 3D scenes in one video still play smoothly.
