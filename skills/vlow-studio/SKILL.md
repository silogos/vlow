---
name: vlow-studio
description: "Turn a text script into a video in this studio: explainers, promos, full-screen films, interviews, short cartoons or a new type, for Reels, Shorts, TikTok, feeds or YouTube. Use when creating a video, writing or changing a script, building scenes, reviewing, rendering, changing the studio's code, or adding a video type."
---

# Studio

A text script decides what the video says and when. The **video type** decides layout and style, and each type is its own skill:

| Type (`type`) | For | Skill |
| --- | --- | --- |
| `explainer` | explaining one thing, with a card, an avatar and subtitles | `vlow-type-explainer` |
| `promo` | introducing a product, feature or event, full screen with big words | `vlow-type-promo` |
| `film` | images or 3D animation filling the screen, small subtitles, no avatar | `vlow-type-film` |
| `interview` | two characters talking, full vertical screen, subtitles coloured per speaker | `vlow-type-interview` |
| `short` | one tall picture that fills the screen, big words above it, one voice | `vlow-type-short` |

Read the type's skill before writing a script or a scene. `python3 studio.py types` lists every type, including ones added later.
Instead of an empty page, a video can start from a finished small one: skill `vlow-templates` (stick man, block world, quiz, chat story and many more).
The studio does not cut or edit camera footage.

Reply in the language the user writes in. Write the script in the language they want the video in, and set it with `config <p> language=id` (`en` by default).

## Quick Start

```bash
python3 studio.py                                    # how to start, and the videos there are
python3 studio.py new coffee type=promo theme=pop   # creates videos/coffee/
# write videos/coffee/script.txt, then the scenes
python3 studio.py build coffee
python3 studio.py check coffee
python3 studio.py snap coffee 1,4.5
python3 studio.py preview coffee
```

## Commands

Run everything from the repo root. `<p>` is the project name.

| Command | Does |
| --- | --- |
| `python3 studio.py new <p>` | create `videos/<p>/`; type and settings can be given at once: `new coffee type=promo theme=pop`. From a ready-made video: `new nap template=stick-man look=crayon` (skill `vlow-templates`) |
| `python3 studio.py copy <p> <new>` | copy a project, only when the user asks for a second version; `--replace` refreshes an existing copy |
| `python3 studio.py series <s>` | what a series shares and its episodes; `from=<p>` starts one or adds files, `new <p> series=<s>` starts an episode (skill `vlow-series`) |
| `python3 studio.py build <p>` | reassemble; `check`, `snap`, `preview` and `render` build first too |
| `python3 studio.py needs <p>` | every voice, SFX, music and visual file with its path, text, size and length, to make with any tool; `--json` for programs |
| `python3 studio.py words <p>` | every word of every scene with its time |
| `python3 studio.py viewer <p>` | only what a viewer hears and sees, without your notes (skill `vlow-first-viewer`) |
| `python3 studio.py check <p>` | HyperFrames checks |
| `python3 studio.py snap <p> 1,4.5` | images at those seconds |
| `python3 studio.py preview <p>` | open Studio, and close it for the other videos here. `--keep` leaves those open, `--stop` closes this one, `--light` plays heavy 3D smoother |
| `python3 studio.py voice <p>` | make the voice, then rebuild |
| `python3 studio.py media <p>` | make missing SFX, music and visuals, then rebuild |
| `python3 studio.py config <p>` | show or change settings (`key=value`) |
| `python3 studio.py types` / `templates` / `tools` / `themes` / `formats` | what is available |
| `python3 studio.py agents` | refresh the skill pointers of every agent after adding a skill or changing a `description` |
| `python3 studio.py render <p>` | MP4, only on request. Encoded by the GPU when there is one. `--fps 60` for fast movement; 30 without it |
| `python3 studio.py thumbnail <p>` | draw `thumbnail.html` as `thumbnail.png`, in the video's theme and size (skill `vlow-thumbnail`) |
| `python3 studio.py posting <p>` | write the subtitle file and check the texts in `upload/post.md` (skill `vlow-posting`); uploads nothing |
| `python3 studio.py results @name` | read a channel that is online: its newest video, what is normal, the hits, and what to make next (skill `vlow-results`). Without a name: from `videos/results.csv`; `update` reads the known channels again |

**Light preview, only when the user wants it.** A heavy 3D scene stutters in Studio, because every picture is calculated while it plays. `preview <p> --light` draws 3D at half the size, without motion blur and other effects of `photo()`; places, camera and times stay the same. Offer it when the user says Studio is slow; the normal preview has full quality.
- While they watch the light version, rebuild with `build <p> --light`. Any other command (`build`, `check`, `snap`, `render`) puts full quality back.
- It is for judging movement. Judge the look with `snap`, and never export with the button in Studio while it is light: `studio.py render` always has full quality.
- Scenes without 3D do not change.

`studio.py` at the repo root is a shortcut to `scripts/studio.py` in this skill. If only the skill folders were copied, run that
`scripts/studio.py` directly. The `vlow-*` skills need each other, so copy all of them.

## Workflow

No topic yet, or only a broad subject such as "coffee"? Find the idea first, with the skill `vlow-ideas`.
Another episode, or the same characters, place or voices as an earlier video? Start with the skill `vlow-series`.

0. **Choices.** For a new video, ask once: type or template, theme with its size, voice, SFX and music, visuals. Show what is ready from `tools` and `themes`
   and what you can do yourself (your own tools or connectors), and recommend something. Save the answers with `config` (skill `vlow-config`).
   Skip what the user already said, and what follows from it: where they will post it gives the size. Put all questions in one message, each with your suggestion, so that "as you suggest" is a full answer.
   If they leave it to you, use what is ready, free and allowed in a published video. The `say` voice is only for tests: suggest `edge` instead, and ask for its small install.
1. **Script.** Write `script.txt` with the user. Check every claim and name the simplifications you made.
   Then let a fresh reader go through it once, with the skill `vlow-first-viewer`: a sentence costs nothing to change now.
   Wait for the user to approve the script before animating.
2. **Motion.** Follow the type's skill. Do one scene per turn, starting with the first, on the timing estimated from the text.
   After each scene: `build`, `check`, `snap` at the key moments, and look at the images before reporting.
3. **Voice, sounds and pictures.** Once the motion is approved, run `needs`. Make the missing files with any tool, voice first, then run `voice` and `media` as it says.
   All scenes and SFX follow the voice automatically. Follow `vlow-tools` before using an online or paid tool.
   The voice stays one file per sentence. HyperFrames puts the sentences together: each is a clip of its own on the timeline, named after its words.
4. **Review.** Run `preview`, give the URL from its output and the seconds to look at. Collect the revisions, then build once. Studio may stay empty in the browser built into an agent's app, which can block its files: use a normal browser, and `snap` for your own checks.
5. **Render** only when asked.

## Script format

```
# hook
That deep,|*OFFSET* gets slow.
_Cursor_ stays fast.

This sentence comes after a longer pause.
(pause 1.2)
This one waits another 1.2 seconds.
```

- `# name` starts a scene. Its picture lives in `scenes/name.html`.
- `(pause 1.2)` on its own line adds silence before the next sentence or scene, to give something on screen time to land. After the last sentence, use `ending` in `video.json`.
- `(pause between scenes 0.3)` above the first scene sets the silence between scenes for the whole video; without it that is 0.75 seconds. Useful for many quick scenes. `(pause 1.2)` still comes on top of it.
- One line is one sentence. `|` splits the subtitle, ideally 2–5 words per block.
- `*word*` uses accent colour 1, `_word_` accent 2. The type's skill says what they mean. They may span several words inside one block.
- Lines starting with `//` are ignored. Use them for notes: `// Question:`, `// Answer:`, `// For:`, `// Source:`, `// Simplified:`, and `// Picture:` under a line that needs its picture.
- Length in English: about 4 seconds plus 0.4 seconds per word. So 16 words for 10 seconds, 40 for 20 seconds, 140 for 1 minute. Indonesian is slower, about 0.5 to 0.6 seconds per word.
  The four seconds cover the lead-in, the gaps between sentences and the ending. Many short sentences or scenes make it longer, so trust the number from `build`; the exact length exists only after `voice`.
  Still too long? Cut words first, then speed up the voice (`voice.rate`).
- The estimate follows `language`. English and Indonesian are tuned; other languages are rougher until `voice` has run.

## Writing scenes

`scenes/<id>.html` holds only `<style>`, the content of the picture area and `<script>`. Subtitles, background and title are added for you.
The size of the area depends on the type (explainer 768×820, promo 900×900, film 1920×1080, interview 1080×1920) and is the same in every format.
`build` creates a skeleton for scenes without a file. Complete examples are in `examples/`.

```html
<style>
  #hook-number { position: absolute; left: 20px; top: 300px; width: 728px; text-align: center; font-weight: 900; font-size: 112px; color: var(--accent-1-text); }
</style>
<div id="hook-number">0</div>
<script>
  pop('#hook-number', at('slow'));
</script>
```

Available in `<script>` (times are seconds since the scene started):

- `at('word')`, `end('word')`: when the word starts and stops being spoken. `at('word', 2)` for its second appearance in that scene.
  Case and punctuation are ignored. A word that is not in the script makes `build` fail and name the file.
- `loud(t)`, `SENTENCES`: how loud the voice is at second `t` (0 to 1), and `[[start, stop], ...]` of every sentence, for mouths and anything else that moves with the voice. Lips that form every sound: skill `vlow-lipsync`.
- `DUR`: length of the scene. `START`: the second at which it begins in the video, for things that run on from one scene to the next.
- `enter(sel, t)`, `pop(sel, t)`, `pulse(sel, t, size)`, `hide(sel, t)`
- `count(sel, from, to, t0, t1, format)`: a running number.
- `C`: theme colours, such as `C.accent1`, `C.accent2Text`. In CSS: `var(--accent-1)`, `var(--accent-2-text)`. The list is in the `vlow-themes` skill.
- `tl`: the GSAP timeline, for any other motion. `$`: `document.querySelector`.

Outside `<script>`: `<sfx name="pop" at="at('slow')">` places a sound, and `{{visual('name')}}` places a picture or clip: `assets/visual/<name>.mp4` or `.png` from any tool, or the result of a visual tool in `video.json`. In `<script>`, `loadModel('name')` opens a 3D model, `assets/visual/<name>.glb`: skill `vlow-blender-live`. `<theme name="chalkboard">` gives this one scene other colours and fonts: skill `vlow-themes`.

Drawings, styles or helpers shared by several scenes go in `scenes/parts/<name>.html` and are included with `<part name="<name>">`. Parts every video can use are in `vlow-visuals/parts/` (3D lines), `vlow-threejs/parts/` (3D in the browser) `vlow-blender-live/parts/` (3D models), `vlow-realistic/parts/` (outdoor places), `vlow-lipsync/parts/` (mouths) and `vlow-templates/parts/` (characters and things in 31 looks). A part may include other parts.
Inside them, write ids and classes with the prefix `@-` (such as `id="@-panel"`); `build` replaces it with the prefix of the scene using it.

## How a scene looks

Advice for every type; the type's skill has the exact sizes and may say otherwise.
- One big picture per sentence. Every element explains something; no decoration.
- Text is at least 28 px on screen. The type's skill gives the minimum inside a scene.
- An element enters when its word is spoken, not at a fixed second.
- What to draw, and with which tool: skill `vlow-visuals`.

## The first second

A suggestion, not a rule. The voice starts a moment after the picture, so when everything waits for its word, the video opens on an empty screen.
It often helps to show the main picture of the first scene from the start, still or dim, and to let it light up, move or break when its word is spoken.
- For that one element, write `opacity: 0.35` in its CSS and `tl.to('#hook-number', { opacity: 1, duration: 0.3 }, at('slow'))` instead of `enter` or `pop`. Everything else still comes with its word.
- In comedy, show the odd situation, not the joke.
- Look at it without sound: `snap <project> 0.5`. Is it clear what this is about?
- A quiet or dark opening on purpose is fine too.

## When the script changes

1. Edit `script.txt`, then `build`. The old voice is detached and timing falls back to the estimate until `voice` runs.
2. If `build` names a missing word, fix the `at()` in that scene.
3. Run `voice`. Only changed sentences are made again.
4. Finished clips, from any visual tool, do not follow the words by themselves: compare their seconds with `needs` and `words`, then make them again.
5. Run `check`. Do not render.

Changing word colours or the position of `|` needs no new voice.

## Changing the code

Every part of the studio may be changed. Look for the smallest level that is enough: `config`, then the scene, then the theme or format, and only then the code.
Paths below are relative to `skills/`.

| To change | File |
| --- | --- |
| Layout and motion of one video type | `vlow-type-<name>/scene.html`, `background.html`, `avatar.html` |
| Position and size of each part per format | `vlow-type-<name>/layout.json` |
| Script and assets of a new project | `vlow-type-<name>/starter/` |
| Default settings of new projects | `config defaults` (`vlow-studio/defaults.json`) |
| How words enter (`WORD_IN`), the helpers `enter`, `pop`, `pulse`, `hide`, `count` | `vlow-studio/scripts/kit/motion.js` |
| Background patterns | `vlow-studio/scripts/kit/patterns.js`, and `PATTERNS` in `themes.py` |
| Script format, pauses, timing | `vlow-studio/scripts/kit/script.py`, `timing.py` |
| Templates, their characters, movements and looks | `vlow-templates/templates/`, `vlow-templates/parts/` |
| 3D engine, models and block characters | `vlow-threejs/parts/`, `vlow-blender-live/parts/`, `vlow-blender/kit/` |
| Assembling scenes, SFX and visuals | `vlow-studio/scripts/kit/assemble.py`, `media.py` |
| Keys known in `video.json` | `vlow-studio/scripts/kit/settings.py`; for one type only: `keys` in `type.json` |
| Commands | `vlow-studio/scripts/studio.py` |
| Tools, themes, format sizes | skills `vlow-tools`, `vlow-themes`, `vlow-config` |

- Changes in `vlow-studio/` apply to **every** video, and in `vlow-type-<name>/` to every video of that type. Tell the user. For a single video, work in the scene or the project's `theme.json`.
- `%%NAME%%` in the HTML files is filled in by `assemble.py` and `formats.py`. Do not remove it, and do not write colour codes directly.
- Afterwards: `check` and `snap` an example of **each** affected type (`one-text-file`, `studio-promo`), then the user's project. If positions or sizes changed, try other formats too.
- Existing projects change as well the next time they are built.

If the user needs a shape no type offers, look at the templates first (quote, list, invitation and many more are there), then add a type instead of forcing an old one. Read [ADDING-TYPES.md](ADDING-TYPES.md).

## video.json

Change it with `config` or directly in the file.

- `type`: video type. `title`: title or product name. `series`: the series this episode belongs to.
- `language`: language of the script, such as `en`, `id` or `pt-BR`. It sets the reading pace of the estimate and the standard voice.
- `theme`: the look, including the size. See `vlow-themes`.
- `format` (optional): only for a video whose size should differ from its theme. See `vlow-config`.
- `ending`: how long the last image stays after the last word, 2 seconds by default.
- `subtitle`: `motion` (`bounce`, `soft`, `instant`) and `size`.
- Keys of one type only, such as `avatar` and `toggle` for explainer: see that type's skill.
- `voice`, `sfx`, `music`, `visual`: see `vlow-tools`.

## Common Mistakes

- `pop('#hook-number', 2.4)` → `pop('#hook-number', at('slow'))`: seconds drift as soon as the voice is made. Tie motion to words.
- `at(word)` with a variable → `at('slow')` as plain text, so `build` can check that the word exists.
- `color: #EB5A2C` → `color: var(--accent-1)`: with colour codes the video cannot change theme.
- `id="number"` → `id="hook-number"`: ids and classes start with `<scene id>-`, except the class `clip`. `build` rejects the rest.
- `id="hook-card"`, `hook-picture`, `hook-subtitle` → `hook-my-card`: the video type uses these ids itself. `build` names the ones that are taken.
- `:nth-of-type` → an id: counting goes wrong as soon as an element is added.
- A `<video>` without `class="clip"`, `data-start`, `data-duration` and `muted` → HyperFrames needs all four. The complete tag is in `vlow-visuals`.
- CSS `transform` on an element GSAP moves → `x`, `y`, `scale` in `tl`: GSAP overwrites the CSS.
- `Math.random`, `Date.now`, timers, `fetch`, `repeat: -1` → compute from the timeline: every render has to be identical.
- Several `fromTo` on the same property of one element → `tl.to` after the first `fromTo`.
- Editing `index.html`, `compositions/`, `data/` or `assets/gen/` → edit the sources: these are rebuilt every time.
  This also goes for moving a sentence in Studio: the next `build` puts it back. For more silence, write `(pause 0.5)` in the script.

Reading the warnings of `check`:

- `line_unread` for all closing text at once is sometimes wrong. `snap` the last seconds; if the text is there, ignore it.
  For a subtitle in the middle, the block passes too quickly: merge it with its neighbour (remove one `|`) or lower `voice.rate`.
- A contrast warning naming a background colour that is not behind the text is sometimes wrong too: run `check` again and look at a `snap`.
- `composition_file_too_large` comes with every 3D scene, because the engine is included. It does not affect the result.
- `outside_safe_zone` by a few pixels while text is entering can be ignored. Limits differ per size, so check again after changing the size.

## See Also

- `vlow-ideas` — what the video should be about
- `vlow-series` — the same characters, place and voices in every episode
- `vlow-thumbnail` — the thumbnail or cover
- `vlow-first-viewer` — is the script clear, before anything is made
- `vlow-posting` — title, description, caption, hashtags and subtitle file for the upload
- `vlow-results` — what the numbers of uploaded videos say about the next one
- `vlow-config` — every setting, in one command
- `vlow-tools` — voice, SFX, music and visuals with any tool
- `vlow-visuals` — what to draw in a scene
- `vlow-lipsync` — a mouth that takes the shape of every sound
- `vlow-threejs`, `vlow-realistic`, `vlow-blender`, `vlow-blender-live` — 3D
- `vlow-themes` — size, colours, fonts
