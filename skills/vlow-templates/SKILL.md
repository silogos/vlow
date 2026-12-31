---
name: vlow-templates
description: "Ready-made short videos to change into your own: 31 looks with characters (drawn: stick man, crayon, chalkboard, whiteboard, paper, shadow theatre, pixel game, neon, comic, stickers, clay, felt, watercolour, x-ray, letters, horror by lamplight, black ink, flat cartoon; in 3D: cartoon like an animated film, realistic like a photo, anime, low poly, voxels, stop motion, plush, balloons, statues, hologram, old game console, block world, stick puppets by lamplight) and 46 formats (quiz, chat story, would you rather, top three, tier list, versus, timeline, map, bar race, iceberg, detective board, breaking news, myth or fact, before and after, pop-up book, snow globe, toy box, dollhouse, a night drive, a last message, a night camera and more). Use when the user names one of these, says Roblox, Minecraft, LEGO, 3D cartoon, horror, ghost story, doodle or template, wants to start quickly, asks what kinds of videos are possible, or wants an existing template video in another look."
---

# Templates

A template is a finished small video: script, scenes, colours and sounds. Start from one and change the words and pictures.
All of them have the type `short`: one tall picture with big words above it, readable without sound.

[Every template in one picture](../../docs/templates.jpg) · [One scene in every look](../../docs/looks.jpg) · [All of them moving](https://silogos.github.io/vlow/), and `https://silogos.github.io/vlow/#quiz` opens a single one. Show the user these pictures instead of describing styles.

## Quick Start

```bash
python3 studio.py templates                               # the list, always complete
python3 studio.py new nap template=stick-man              # start from one
python3 studio.py new nap template=stick-man look=crayon  # the same video in another look
python3 studio.py config nap look=blocks                  # change the look later; the size stays
```

Then: `build`, `preview`, and show it to the user before changing much.

## Choosing

- The user names a style ("a stick man video") → a look. They name a kind of video ("a quiz") → a format. Both → start from the format and draw its pictures in that look, see "Another look" in [LOOKS.md](LOOKS.md).
- They only have a topic → suggest two or three from the short lists below, with the picture.
- A look carries the feeling, the script carries the video. When in doubt, choose by how the topic should feel: funny → `stick`, warm → `paper`, `clay` or `felt`, serious → `whiteboard` or `flat`, loud → `comic`, frightening → `horror` or `ink`. The user says 3D: a story → `cartoon`, a product or a pet → `realistic`, technology → `hologram` or `lowpoly`, children → `plush` or `stopmotion`, a stick man that should look rich and lit → `puppet`.
- Not here? The nearest template is still a good start. A shape needed again and again can become a template of its own: [ADDING.md](ADDING.md).

## What there is

Names only, to choose from. What each one looks like and suits is in [LOOKS.md](LOOKS.md) and [FORMATS.md](FORMATS.md): open the one you need, and only when the name does not settle it. A look is given as `template` (`look`) where the two differ.

**Looks, drawn:** `black-ink` (`ink`), `chalkboard` (`chalk`), `clay`, `comic`, `crayon`, `felt`, `flat-cartoon` (`flat`), `horror-story` (`horror`), `letters`, `neon`, `paper-cutout` (`paper`), `pixel-game` (`pixel`), `shadow-theatre` (`shadow`), `stick-man` (`stick`), `stickers` (`sticker`), `watercolor`, `whiteboard`, `x-ray` (`xray`)

**Looks, 3D:** `cartoon-3d` (`cartoon`), `lamplit-puppets` and `night-platform` (`puppet`), `realistic-3d` (`realistic`), `anime-3d` (`anime`), `low-poly` (`lowpoly`), `voxel`, `stop-motion` (`stopmotion`), `plush`, `balloon`, `statue`, `hologram`, `retro-3d` (`retro`), `block-world` (`blocks`)

**Formats:**

| For | Templates |
| --- | --- |
| games and comments | `quiz`, `guess-the-picture`, `spot-the-difference`, `would-you-rather`, `reply-to-a-comment` |
| ranking and comparing | `top-three`, `tier-list`, `versus`, `before-after`, `size-comparison`, `decision` |
| numbers | `big-number`, `bar-race`, `hundred-people`, `receipt` |
| explaining | `myth-or-fact`, `iceberg`, `parts-of-a-thing`, `timeline`, `travel-map`, `checklist`, `recipe`, `flashcards` |
| telling a story | `chat-story`, `detective-board`, `pop-up-book`, `dollhouse`, `photo-album`, `typewriter-letter` |
| fright | `house-rule`, `last-message`, `night-camera`, `night-drive` |
| words | `quote`, `big-words`, `audio-clip` |
| news and jokes | `breaking-news`, `newspaper`, `old-computer`, `toy-box` |
| products and code | `app-demo`, `product-spotlight`, `ask-ai`, `code-screen` |
| greetings | `invitation`, `snow-globe` |

## Read when needed

| File | When |
| --- | --- |
| [LOOKS.md](LOOKS.md) | choosing a look, or putting a template in another one |
| [FORMATS.md](FORMATS.md) | choosing a kind of video |
| [DRAWING.md](DRAWING.md) | before drawing something new: every command for characters, things, camera |
| [HORROR.md](HORROR.md) | anything frightening |
| [PUPPETS.md](PUPPETS.md) | `lamplit-puppets`, `night-platform`, or the look `puppet` |
| [MIXING.md](MIXING.md) | several templates in one video |
| [ADDING.md](ADDING.md) | a new template for everybody |

## Making it yours

1. **Script first.** Replace the words in `script.txt`, scene by scene. The first line in it says what matters in this template. Follow the normal workflow in `vlow-studio`: approval, then motion, then voice.
2. **Scenes.** Each file has a few lines. Sounds and movements hang on words, such as `at('kitchen')`, so after a change in the script `build` names every word that is gone. Move each to its new word.
3. **Shared pictures** are in `scenes/parts/`: the characters in `cast.html`, the place, the phone, the board. Change them there once.
4. **More scenes?** Copy a scene file, give it a new name, replace the scene name inside it (ids and classes begin with it), and add the scene to the script.
5. **Other sizes**: `config <p> format=landscape` or `square`. The words move beside the picture. The pictures are drawn for 9:16, so look at every scene.
6. **Colours** are in the project's `theme.json`. A ready theme works too: `config <p> theme=pop`.

Invented facts, prices, names, dates and messages in the templates are examples, and the scripts say so. Replace them, and give real numbers a source.

### Writing new scenes

The commands for characters, movements, things, camera and countdowns are in [DRAWING.md](DRAWING.md). Read it before drawing something new: 83 things and 34 movements are ready, in 3D too. Its last part is about the 3D looks: camera, light, and building a new thing from a few round shapes.
Something else is missing? Draw it with a few shapes, or use any picture, 3D model or clip as in every other video (`vlow-visuals`).

## Block world

`block-world` is a world of toy blocks with our own figures. Do not copy characters, logos, names, sounds or maps of Roblox, Minecraft, LEGO or other games, and do not write their names in the video as if it came from them.
If the user says one of those names, they mean the style: offer this template and call it a block world; `voxel` is the same idea in much smaller cubes. In the same way, `cartoon-3d` is "like an animated film", without the name or the characters of a film studio. For a wide video with moving camera, more figures and soft light, go to `vlow-threejs` or `vlow-blender`.

## Common Mistakes

- Changing only the words and keeping pictures that no longer fit → every picture should show its new sentence.
- Three templates in one video without a reason → one look, one format. On purpose? See [MIXING.md](MIXING.md).
- Longer sentences than the template has → the words fill three lines and touch the picture. Split them with `|`.
- `const sin`, `view`, `keys`, `face`, `ink` … in a scene → `build` works but the scene stays empty, because the drawing part already uses the name. The list is in DRAWING.md.

## See Also

- `vlow-type-short` — sizes and safe areas of these videos
- `vlow-ideas` — what the video should be about
- `vlow-themes` — other colours and fonts
- `vlow-series` — the same characters again next week
