# Looks

Part of the skill `vlow-templates`; read `SKILL.md` first.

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

## Another look

- A look template, or your own video with `scenes/parts/look.html`: `config <p> look=<look>`. It brings its colours. Colours you changed by hand are kept in `theme.before.json`.
- A format that draws things (its part file contains `<part name="look-flat">` or another `look-*`): change that name in the file.
- Look at a `snap` of every scene afterwards. Thin things can get lost in `letters`, and `shadow` shows only outlines.
- From flat to 3D: pictures drawn with `object(...)` stay flat in front of the 3D scene. `pop-up-book`, `snow-globe`, `toy-box` and `dollhouse` can wear every 3D look except `blocks`; that is one line in their `cast.html`.
