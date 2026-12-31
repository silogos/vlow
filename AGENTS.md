# AGENTS.md

VLOW: make videos from a text script together with an AI agent, on top of HyperFrames. The script decides content and timing.
The user chooses the video type, the theme (video size included) and the tools, built-in or not.

This file holds only what is true for every video, every agent and every tool. Everything else is in the skills, `skills/<name>/SKILL.md`.
Before working on a video, read `skills/vlow-studio/SKILL.md`, then the skill of the video's type, then others as needed.
If your agent does not support skills, open those files directly.
A skill's main page is short. It names further files in its folder: open one when its moment comes, not all at the start.

Reply in the language the user writes in. The script can be in any language.

**You run the commands and edit the files, not the user.** They talk, watch and decide. `README.md` tells them only what they can say, so do not send them there for commands,
and do not answer with a command unless they ask for one. Say what you did in plain words, and show pictures or the Studio URL.

## Setup
Check this once, before the first video:
- Python 3.10 or newer. The studio itself needs no packages.
- Node.js 22 or newer, for [HyperFrames](https://hyperframes.heygen.com), and FFmpeg, for voice and rendering. Writing and building work without them; `check`, `snap`, `preview` and `render` do not, so find out before the first scene.
- `python3 studio.py tools` tells whether Node.js and FFmpeg are there, and which voices, sounds and picture tools are ready. It also looks outside PATH, in the usual folders.
- A voice worth publishing. `edge` is natural and free: when `tools` says it is not ready, offer its small install now, together with the choices for the video. `say` on macOS is only for tests.
- Internet, because HyperFrames is downloaded by itself the first time, and GSAP is loaded from the network. Mention it, no need to ask.

Something missing? Say what it is for and ask before installing it. Optional, to see that everything works: `python3 studio.py media one-text-file`, then `snap one-text-file 5`.

## Skills

| Skill | For |
| --- | --- |
| `vlow-studio` | the main workflow: script, scenes, commands, review, render, changing the code, adding types |
| `vlow-type-<name>` | one skill per video type: its layout, script and motion. `python3 studio.py types` lists them |
| `vlow-templates` | finished small videos to start from: looks with characters, and formats such as a quiz or a chat story |
| `vlow-ideas` | finding what a video should be about |
| `vlow-series` | the same characters, place, voices and look in every episode |
| `vlow-first-viewer` | is the script clear? A reader who knows nothing tells you, before voice and animation |
| `vlow-visuals` | what a scene shows. It leads to the skills for a single visual tool |
| `vlow-camera` | the camera of a 3D scene: nothing important behind the words, shot sizes, moves, cuts |
| `vlow-realistic` | anything realistic in 3D, made of code, also turns a plain 3D scene into a real-looking one: objects, rooms with window light, houses, stone, plants, palms and rice fields, mist, water, cars, a wet race track, rain, night and passing hours |
| `vlow-gnm` | realistic people made from numbers instead of a photo: any build, with clothes, hair, gestures, moods and a mouth that speaks |
| `vlow-lipsync` | a mouth that takes the shape of every sound, for any avatar and any voice |
| `vlow-tools` | voice, sounds, music and visuals with any tool |
| `vlow-themes` | the look: size, colours, fonts |
| `vlow-config` | seeing and changing every setting |
| `vlow-thumbnail` | the thumbnail or cover |
| `vlow-posting` | the texts and subtitle file for uploading |
| `vlow-results` | what the videos already online say about the next one |

`ls skills` shows all of them, including ones added later.

## Any agent, any tool

The studio fixes two things only: where files go, and how the script's words set the timing. `studio.py` reads those files and builds the video.
What makes the files is free: any AI agent, any voice engine, any sound, image, video or 3D tool.
The scripts, tools, types and themes in `skills/` are **reference**: working examples to use, change, replace or ignore. Nothing requires them.

1. Write `script.txt` and the scenes, and name the files you want in them.
2. `python3 studio.py needs <project> --json` lists every file: where to save it, the text to speak, the size and the length.
3. Make each file with whatever is at hand: your own tools, an MCP connector, a program, an API, or the user.
4. Run the commands under `next`.

Voice comes first: it sets the final length of every scene, and so of every clip.
Do not install a built-in tool only because it is the default. Writing and building need nothing but Python, plus FFmpeg once there is audio.
Commands that show, draw or render pictures start a browser and use the network, and reading a channel uses the network, so a sandboxed agent has to ask for that.

## Structure
```
studio.py                     the commands; a shortcut into skills/vlow-studio/
skills/<name>/                one skill each: SKILL.md, with the scripts, tools, layouts or themes it explains
.agents/ .claude/ .github/    pointers to skills/, generated: Codex, Gemini CLI, Cursor and OpenCode read the first, Claude Code the second, GitHub Copilot the third
examples/                     examples ready to build
docs/                         pictures for README.md, and the web page that shows every template (GitHub Pages)
videos/<name>/                the user's projects
  script.txt                  the script, source of truth
  video.json                  the settings
  scenes/                     the picture of each scene
  sound/                      the program that calculates sounds, if used
  recordings/                 finished voice files, one per sentence, if used
  assets/                     music, sfx/<name>, visual/<name> and other files, from any tool
  <tool>/                     sources of a visual tool, if used
  thumbnail.*                 the thumbnail and its source, if used
  upload/                     texts and subtitle file for uploading, if used
  renders/                    finished MP4 files
videos/series/<name>/         what the episodes of a series share, copied into every new episode
videos/*.md, videos/*.csv     notes about the whole channel, such as ideas and results, if used
tmp/<name>/                   tests, old backups and logs that may be looked at again; not in git
```
Nothing in a video may point to `tmp/` or anything else outside its own project folder: HyperFrames cannot read it.
Files that are no longer needed at all go to the system trash, not to `tmp/`.

## Rules
1. In a project, edit only the sources above. `index.html`, `compositions/`, `data/` and `assets/gen/` are generated.
2. Improvements that apply to every video go into the skill, not copied into a project. What one series shares goes into `videos/series/`.
3. Respect the tools the user chose, also when the studio does not know them. Do not use paid tools (`--yes`, or your own paid connectors) without their approval.
4. Do not make an MP4 (`render`) unless the user asks. They review in Studio, the page `preview` opens in a normal browser.
   Can the user not open your Studio, as in a chat with a remote sandbox? Show `snap` images instead and offer the MP4. Someone who asked for a finished video file has asked for the render.
5. Do not invent facts or numbers. Every number on screen needs a source.
6. Ask before installing packages or downloading files. Exception: HyperFrames, which `npx` downloads the first time a command runs.
7. Change skills in `skills/`, not in the pointer folders. After adding a skill or changing a `description`, run `python3 studio.py agents`.
   Keep this file and `README.md` general: whatever belongs to one type, tool, theme or scene goes into its skill. `README.md` is for people: what they can say, no commands.
8. API keys come only from environment variables. Do not write them to files or show them.
9. Use a cloned voice only if it is the user's own or its owner agreed. Never share voice recordings.
10. Run `check` after a large change; small ones do not need it. Take a `snap` only at the moments that changed, and look at the images.
11. Collect the user's revisions, then build once.
12. After any change that is visible or audible in the video, end the reply with the Studio URL and the seconds to look at.
    Take the URL from the output of `preview`, never guess it. Stop a preview (`--stop`) only if you started it.
    `preview` closes the Studio of the other videos in this studio; add `--keep` when the user wants to compare videos side by side.

Fixed are only these rules, the technical rules for scenes in `skills/vlow-studio/SCENES.md`, and what `build` refuses.
What the skills say about ideas, openings, style and motion is **advice**: what the user wants comes first, and a good reason is enough to do it differently.

## Workflow
No topic yet, or only a broad subject? Start with `vlow-ideas`. Another episode, or the same characters, place or voices as before? Start with `vlow-series`.
A style or a kind of video by name, such as a stick man or a quiz? Start with `vlow-templates`.

1. **Choices.** Settle who it is for and where it will be posted, then type, theme with its size, language, voice, sound and visuals. Ask once, in one message, with a suggestion for each; skip what was already said.
2. **Script.** Write it with the user, check every claim, and let a fresh reader go through it. Wait for the user's approval before animating.
3. **Motion.** One scene per turn, starting with the first. Timing is estimated from the text, so no voice is needed yet.
4. **Voice, sounds and pictures.** Once the motion is approved. Every scene follows the new word times.
5. **Review.** The user watches in Studio and sends revisions.
6. **Render.** Only when asked.
7. **Around the video**, when the user wants it: thumbnail, texts for uploading, and what the results say about the next one. The user uploads; never post for them unasked.

Details are in the `vlow-studio` skill.

## Commands
Run them from this folder. `python3 studio.py` shows how to start, `--help` lists every command, and the `vlow-studio` skill explains them.
```bash
python3 studio.py new <name> type=<type> theme=<theme> language=<language>
python3 studio.py new <name> template=<template>   # from a finished small video
python3 studio.py config <name>          # see settings; add key=value to change them
python3 studio.py build <name>
python3 studio.py check <name>
python3 studio.py snap <name> 1,4.5      # images at those seconds
python3 studio.py preview <name>
python3 studio.py needs <name> --json    # every file to make, with any tool
python3 studio.py types                  # also: templates, themes, formats, tools
```
