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

- The user names a style ("a stick man video") → a look. They name a kind of video ("a quiz") → a format. Both → start from the format and draw its pictures in that look, see below.
- They only have a topic → suggest two or three from the lists, with the picture.
- A look carries the feeling, the script carries the video. When in doubt, choose by how the topic should feel: funny → `stick`, warm → `paper`, `clay` or `felt`, serious → `whiteboard` or `flat`, loud → `comic`, frightening → `horror` or `ink`. The user says 3D: a story → `cartoon`, a product or a pet → `realistic`, technology → `hologram` or `lowpoly`, children → `plush` or `stopmotion`, a stick man that should look rich and lit → `puppet`.
- Not here? The nearest template is still a good start. A shape needed again and again can become a template of its own, see below.

## Looks

People, animals and things that move. All looks understand the same commands, so any of these videos can wear any look.

Drawn and flat:

| Template | Look | What it is | Good for |
| --- | --- | --- | --- |
| `black-ink` | `ink` | Black pen lines, solid night and a single red, like an old engraving or a horror comic | ghost stories, mysteries, crime, old legends, a serious or bitter thought |
| `chalkboard` | `chalk` | Chalk drawings on a blackboard | lessons, science, history, one idea from school |
| `clay` | `clay` | Soft clay models under a warm light | gentle stories, food, kindness, brands for families |
| `comic` | `comic` | A printed comic book: thick ink, dots and big sound words | heroes and jokes, sports, launches, anything loud |
| `crayon` | `crayon` | A child's drawing in wax crayon, scribbled in | children, family, memories, a sweet or honest message |
| `felt` | `felt` | Felt and stitches, like a handmade children's book | bedtime stories, nursery songs, holidays, small children |
| `flat-cartoon` | `flat` | Clean, friendly cartoon people in flat colours | work, teams, services, how a product helps |
| `horror-story` | `horror` | Painted faces in dark rooms: one warm lamp or the moon, long shadows, bony hands | ghost stories, folk tales, mysteries, true scary moments, a series in parts |
| `letters` | `letters` | Pictures made of typed characters on an old screen | programming, hackers, computer history, mystery |
| `neon` | `neon` | Glowing neon tubes on a dark wall | night life, food and drinks, music, openings, offers |
| `paper-cutout` | `paper` | Coloured paper cut with scissors, moved by hand | stories, nature, brands that want something warm and handmade |
| `pixel-game` | `pixel` | A little game with big pixels, levels, hearts and a final boss | daily life as a game, challenges, tips in levels, gaming |
| `shadow-theatre` | `shadow` | Black puppets on sticks before a lit cloth | legends, history, mysteries, bedtime stories |
| `stick-man` | `stick` | Black marker figures on a white page, one spot of colour each | funny little stories, everyday problems, explaining with a joke |
| `stickers` | `sticker` | Pictures as stickers with white borders, stuck on one by one | lists, packing and shopping, favourites, recommendations |
| `watercolor` | `watercolor` | Soft watercolour on rough paper | calm words, travel, nature, poems, a thought for the day |
| `whiteboard` | `whiteboard` | A hand draws every picture with a marker, line by line | explaining step by step, courses, money, work, health |
| `x-ray` | `xray` | Glowing bones on a dark film: people seen from the inside | the body, health, how things look inside, spooky facts |

In 3D, drawn in the browser while the video plays, so no 3D program is needed:

| Template | Look | What it is | Good for |
| --- | --- | --- | --- |
| `cartoon-3d` | `cartoon` | Round 3D characters with big eyes and soft light, like an animated film | family stories, children, brands with a mascot, a little adventure |
| `lamplit-puppets` | `puppet` | Flat drawn stick puppets, like cut paper, on a painted 3D stage at night; the lamps really light the floor, the walls and the people | little stories with a twist, markets, stations and streets, history, before and after, one hero in a series |
| `night-platform` | `puppet` | The same puppets on a railway platform at night: one shot without a cut: black and white until the lamps come on, a camera that flies past the hero to the people behind and back, a train that leaves, the whole stage as a blue drawing that becomes real tile by tile, and a typed last line | three reasons for something, how something is made, launches, a call to comment |
| `realistic-3d` | `realistic` | Like a photograph of a miniature room: real wood, cardboard, cloth and fur, and a blurred background | pets, products, cosy stories, quiet jokes, anything that should look real |
| `anime-3d` | `anime` | 3D figures drawn like an animation series: flat shades, dark outlines, speed lines | action, exaggeration, school and sports, fans of series |
| `low-poly` | `lowpoly` | A world folded from flat triangles, clear and calm | travel, nature, motivation, technology, a quiet thought |
| `voxel` | `voxel` | Everything built from hundreds of tiny cubes | building something step by step, games, progress, start-ups |
| `stop-motion` | `stopmotion` | Clay models with fingerprints, moved by hand twelve times a second | funny little stories, food, growing things, brands that make things by hand |
| `plush` | `plush` | Soft toys with short fur and button eyes on a felt meadow | bedtime, babies, comfort, kindness, gifts, winter |
| `balloon` | `balloon` | Everything blown up like a balloon, tight and shiny | birthdays, parties, openings, sweets, happy announcements |
| `statue` | `statue` | Marble statues in a quiet museum, with a little gold | humour about everyday life, history, art, praise, proverbs |
| `hologram` | `hologram` | Glowing blue figures of light above a dark grid, scanned and measured | technology, science, security, facts about an object, launches with a wink |
| `retro-3d` | `retro` | An early 3D console game: few triangles, few colours, big pixels | games, nostalgia, jokes about the nineties, challenges |
| `block-world` | `blocks` | A 3D world of toy blocks and block people, like a building game | game stories, challenges, funny lessons, children and teenagers |

## Formats

| Template | What it is | Good for |
| --- | --- | --- |
| `app-demo` | A phone in the middle, a finger that taps, and what happens | apps, websites, how-to, new features |
| `ask-ai` | A question typed to an AI assistant, and the answer line by line | prompts, tips for AI tools, funny answers, search demos |
| `audio-clip` | A voice with a moving sound wave and big words, for recordings without a picture | podcasts, interviews, voice notes, radio, testimonials |
| `bar-race` | Bars that grow and overtake each other month by month | numbers over time, sales, sports, countries, channels |
| `before-after` | A line sweeps over the picture and changes before into after | tidying, repairs, design, fitness, editing, any result |
| `big-number` | One number counts up and fills the screen | results, milestones, amazing facts, donations |
| `big-words` | Only words, huge, on colours that change with every line | quotes, openings, lyrics, speeches, announcements without pictures |
| `breaking-news` | A news desk with a red banner and a running line of text, for jokes | funny announcements, launches, office news, school events |
| `chat-story` | A story told in chat messages, one bubble at a time | suspense, jokes, love stories, customer questions |
| `checklist` | A list that ticks itself off, and the one thing everybody forgets | preparation, travel, routines, onboarding, safety |
| `code-screen` | Code typed in an editor, then run in a terminal | programming lessons, tips, releases, jokes for programmers |
| `decision` | Questions with yes and no that lead to one answer | advice, choosing a product, rules, service questions |
| `detective-board` | Photos and red string on a cork board, closing in on the answer | mysteries, finding a cause, explaining connections, true stories |
| `dollhouse` | A house cut open like a dollhouse; the camera moves from room to room | family life, neighbours, services at home, moving, meet the team |
| `flashcards` | Cards that turn over: the word in front, its meaning behind | languages, school, terms and definitions, exam practice |
| `guess-the-picture` | A picture in big blocks that slowly becomes sharp, with a countdown | guessing games, comments, teasers for a product |
| `house-rule` | An old house rule as a poster, and what happens to the one who breaks it | superstitions, taboos, urban legends, folk horror in parts, funny warnings too |
| `hundred-people` | A hundred little people, and the ones it is about light up | percentages, surveys, health, society |
| `iceberg` | An iceberg: what people see above the water, everything else below | hidden work, costs, history, feelings, business |
| `invitation` | An envelope opens and a card slides out | birthdays, weddings, openings, school and community events |
| `last-message` | A message at night from someone who cannot write any more, on a phone in the dark | ghost stories in messages, suspense, teasers, a series in parts |
| `myth-or-fact` | A claim, a red or green stamp, then what is really true | health, science, history, wrong ideas about your work |
| `newspaper` | A front page spins in and the camera reads the headline | announcements, jokes, history, birthdays, launches |
| `night-camera` | A security camera at night: a still picture in which something has moved | ghost stories, funny pet videos, what happens when nobody is there, teasers for a shop |
| `night-drive` | A drive at night, seen through the windscreen, and somebody at the roadside | ghost stories, urban legends, true scary moments, road safety with a chill |
| `old-computer` | An old desktop where windows keep popping up | computer jokes, work stress, nostalgia, warnings |
| `parts-of-a-thing` | A technical drawing that comes apart, with a name for every part | machines, products, tools, how something is built |
| `photo-album` | Photos dropped on a table one after the other, with a few words | memories, travel, thank-you videos, birthdays, a look back |
| `pop-up-book` | A book opens and a paper world stands up from its pages | bedtime stories, legends, history, brand stories, invitations |
| `product-spotlight` | A product in 3D on a turntable, with labels pointing at its parts | products, launches, shops, showing one object from all sides |
| `quiz` | One question, four answers, a countdown, then the right one lights up | general knowledge, school, products, getting comments |
| `quote` | One sentence, a rising sun and a lot of quiet space | proverbs, wisdom, a thought for the day, respect and thanks |
| `receipt` | A receipt that prints line by line, with the total at the end | prices, budgets, what something really costs, hidden costs |
| `recipe` | Ingredients and steps, one picture per step | cooking, drinks, crafts, any short how-to |
| `reply-to-a-comment` | A viewer's comment on a sticker, and your answer below it | answering viewers, questions and objections, a next episode |
| `size-comparison` | The camera moves back as bigger and bigger things appear | animals, planets, buildings, money, anything with a size |
| `snow-globe` | A glass globe with a little world inside; shake it and it snows | winter, holidays, memories of a place, greetings, travel |
| `spot-the-difference` | Two almost equal pictures, a countdown, then circles around the differences | games, children, attention, a product with a new version |
| `tier-list` | Things sorted into rows from S to C, with an opinion for each | rankings with a discussion, food, games, films, tools |
| `timeline` | Years on one line, travelling from the oldest to today | history, the story of a company, a life, an invention |
| `top-three` | A countdown from three to one, the best at the end | rankings, tips, favourites, products, places |
| `toy-box` | A person as a toy figure in its package, with everything that belongs to them | introductions, jobs, thank-you videos, team pages, jokes about yourself |
| `travel-map` | A route drawn on a map, stop by stop | trips, deliveries, history, finding a place |
| `typewriter-letter` | A letter typed on paper, sign by sign | messages from the heart, stories, history, advice to yourself |
| `versus` | Two rivals side by side, round by round, with a score | comparing products, places, habits, tools, teams |
| `would-you-rather` | The screen split in two choices, with a countdown to decide | comments and discussions, games, getting to know an audience |

In 3D: `pop-up-book`, `snow-globe`, `toy-box`, `dollhouse`, `product-spotlight`, `night-camera`.

## Making it yours

1. **Script first.** Replace the words in `script.txt`, scene by scene. The first line in it says what matters in this template. Follow the normal workflow in `vlow-studio`: approval, then motion, then voice.
2. **Scenes.** Each file has a few lines. Sounds and movements hang on words, such as `at('kitchen')`, so after a change in the script `build` names every word that is gone. Move each to its new word.
3. **Shared pictures** are in `scenes/parts/`: the characters in `cast.html`, the place, the phone, the board. Change them there once.
4. **More scenes?** Copy a scene file, give it a new name, replace the scene name inside it (ids and classes begin with it), and add the scene to the script.
5. **Other sizes**: `config <p> format=landscape` or `square`. The words move beside the picture. The pictures are drawn for 9:16, so look at every scene.
6. **Colours** are in the project's `theme.json`. A ready theme works too: `config <p> theme=pop`.

Invented facts, prices, names, dates and messages in the templates are examples, and the scripts say so. Replace them, and give real numbers a source.

### Another look

- A look template, or your own video with `scenes/parts/look.html`: `config <p> look=<look>`. It brings its colours. Colours you changed by hand are kept in `theme.before.json`.
- A format that draws things (its part file contains `<part name="look-flat">` or another `look-*`): change that name in the file.
- Look at a `snap` of every scene afterwards. Thin things can get lost in `letters`, and `shadow` shows only outlines.
- From flat to 3D: pictures drawn with `object(...)` stay flat in front of the 3D scene. `pop-up-book`, `snow-globe`, `toy-box` and `dollhouse` can wear every 3D look except `blocks`; that is one line in their `cast.html`.

### Several templates in one video

One story can go through many templates, a new one in every scene: a parody, a "same story in ten styles", a channel trailer. For everything else, one look and one format is calmer.

1. Start a project of the type `short` and write one story first. Then give each sentence the template that tells it best: a question → `quiz`, a list → `checklist`, a doubt → `versus`, "it broke my heart" → `x-ray`.
2. In every scene file: `<theme name="<template>">` for its colours and fonts, and its drawing. Copy the template's part into `scenes/parts/` under a name of its own (`quiz.html`), since several are called `cast.html`, and rename `<part name="look">` inside it to the real look, such as `<part name="look-crayon">`.
3. Keep something the same all the way through, or the story falls apart: one character with the same clothes, one thing that returns, one voice, one tune. Put them in one shared part and include it after the look; `Actor` and `thing` draw them in the style of each scene.
4. Short scenes need short silences: `(pause between scenes 0.3)` on top of the script.
5. The 3D looks take a few seconds more before the first picture, once per look. Shapes are kept and used again by all scenes, so twenty 3D scenes in one video still play smoothly.

### Writing new scenes

The commands for characters, movements, things, camera and countdowns are in [DRAWING.md](DRAWING.md). Read it before drawing something new: 83 things and 34 movements are ready, in 3D too. Its last part is about the 3D looks: camera, light, and building a new thing from a few round shapes.
Something else is missing? Draw it with a few shapes, or use any picture, 3D model or clip as in every other video (`vlow-visuals`).

## Block world

`block-world` is a world of toy blocks with our own figures. Do not copy characters, logos, names, sounds or maps of Roblox, Minecraft, LEGO or other games, and do not write their names in the video as if it came from them.
If the user says one of those names, they mean the style: offer this template and call it a block world; `voxel` is the same idea in much smaller cubes. In the same way, `cartoon-3d` is "like an animated film", without the name or the characters of a film studio. For a wide video with moving camera, more figures and soft light, go to `vlow-threejs` or `vlow-blender`.

## Horror

Six templates: `horror-story` and `black-ink` tell a story, `house-rule` is a poster with a rule, `night-camera` a found recording, `night-drive` a legend of the road, `last-message` a chat. `horror` is warm and dark, `ink` is hard and black and white. What makes them work, as advice:

- **Say little, show less.** One short sentence per picture. The last one changes the meaning of the first: six plates, five people, and tonight only five plates.
- **Hold still.** Pictures of three or four seconds, one slow movement, and one sudden thing at most, near the end. Silence before it does more than a loud sound.
- **One light.** `darkness('lamp')` for a warm room, `'moon'` for blue nights, `'memory'` for a black and white look back, `'fire'`. What the light does not reach, the viewer fills in.
- **A series in parts** suits it: `PART 1`, a question left open, "To be continued". Same family, same house: `vlow-series`.
- Fright comes from shadows, hands, eyes and doors, not from blood and wounds. Many platforms limit gore, and videos with children in danger.
- A custom, a legend or a "true story" shown as real needs a source, as any other fact. Made up? Then say so in the caption. No real person, address or accident as a ghost story without a good reason.
- Every template with characters can wear these looks: `look=horror` or `look=ink` turns the stick man or the chalkboard lesson into a dark one. The other way round it does not work: `horror-story`, `black-ink`, `house-rule`, `night-drive` and `last-message` use close faces that exist only in `horror` and `ink`, and the studio says so when another look is asked for.

Close faces, hands, doors, lamps and clocks are commands of their own, see "Horror" in [DRAWING.md](DRAWING.md).

## Puppets by lamplight

`lamplit-puppets` is a flat, drawn stick man on a real 3D stage: the people are 2D, the place and the light are 3D. Three things make it look alive, as advice:

- **Lamps that light.** Hang one a little before the hero, so that the face is lit, and one further back. Dark first and lit later is a story of its own: `lantern(..., { on })` with `grey(k, lamp)`.
- **Everybody behind has a job.** Stirring, sweeping, carrying: two or three people, each in their own rhythm and in a gap where the hero does not cover them.
- **The face follows the story.** Calm at first, then `suspicious`, then `shocked`. One change per scene, and together with the body: he throws himself back when he is shocked, and looks up at what he points at.

`night-platform` tells a longer story in the same look: a question, three reasons, how it is made, and what to write below. The scenes follow the blocks of the script (`|`), so it works in every language as long as the number of blocks stays. `SIGN` in `cast.html` is the text on the sign.
The whole video is one shot. `ROUTE` in `cast.html` says where the camera is at the end of every scene, and the next scene goes on from there with the same speed. Change a view there, not in two scenes. `seen(far, x, turn)` is a view of the hero: a wide lens (`LENS`) at the height of his head, a little to the right and turned to the train, so that he stands low in the picture under a lot of roof and the platform looks deep. A long lens straight in front of him makes the same stage flat. What runs on across scenes, such as swinging lamps and steam, uses `T(t)`, the second in the whole video.

The place, its people and their jobs are in `scenes/parts/cast.html`. Build your own place there: a station, a kitchen, an office at night. Every other template with characters can wear `look=puppet` too and gets one lamp by itself. The other way round it does not work, because the lamps and the camera of these templates exist only here.

## Adding a template

A folder `templates/<name>/` with `script.txt`, `video.json`, `scenes/`, `theme.json` (or `"theme"` in video.json) and `template.json`:

```json
{"about": "What one sees, in one line", "group": "format", "for": "topics it suits"}
```

Pictures that only some looks can draw? Begin `scenes/parts/look.html` with a comment such as `<!-- looks: horror, ink -->`, and any other look is refused instead of leaving the scenes empty.

`group` is `look` or `format`. A look also needs `"look": "<name>"`, the part `parts/look-<name>.html`, and `scenes/parts/look.html` in the template with the single line `<part name="look-<name>">`.
Keep it short (5 to 10 seconds, two or three scenes), free of private things and of anybody's brand. Then try it: `new test template=<name>`, `check`, `snap`.
`check` also warns about things that lie on top of each other or leave the screen on purpose. Mark those elements with `data-layout-allow-occlusion` (may cover text), `data-layout-allow-overlap` (this text may be overlapped) or `data-layout-allow-overflow` (may leave the screen), and fix the others. What people must read stays between 560 and 1248 from the top and left of 888; `outside_safe_zone` names the texts that do not, and in which app. A note about TikTok alone is fine for a wide centred line. The part below is for floors, tables, legs and other things without words, and wordless filling such as a keyboard keeps it from looking empty. A text nobody has to read can take `data-layout-allow-safe-zone`.
For the web page of this repository, also add its line to `VIDEOS` in `docs/index.html`, and `docs/clips/<name>.mp4` (360×640, no sound) with a still `<name>.jpg`.
A user's own finished video can become one too. Their characters and series stay in `videos/series/` (`vlow-series`).

## Common Mistakes

- Changing only the words and keeping pictures that no longer fit → every picture should show its new sentence.
- Three templates in one video without a reason → one look, one format. On purpose? See "Several templates in one video".
- Longer sentences than the template has → the words fill three lines and touch the picture. Split them with `|`.
- `const sin`, `view`, `keys`, `face`, `ink` … in a scene → `build` works but the scene stays empty, because the drawing part already uses the name. The list is in DRAWING.md.

## See Also

- `vlow-type-short` — sizes and safe areas of these videos
- `vlow-ideas` — what the video should be about
- `vlow-themes` — other colours and fonts
- `vlow-series` — the same characters again next week
