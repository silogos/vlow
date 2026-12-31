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

**A 3D person or place** (`vlow-gnm`, `vlow-realistic`): `short` for a tall video, `film` for a wide one, `promo` for an ad. In `explainer` 3D fits only inside the card, and its avatar is a set of flat pictures; `interview` is for two people. Templates have looks of their own and do not take a `vlow-gnm` person: borrow the format, such as `recipe`, and start with `type=short`.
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
| `python3 studio.py render <p>` | MP4, only on request. Encoded by the GPU when there is one. An agent sees only progress, warnings and the result; everything else is in `renders/render.log`. `--fps 60` for fast movement; 30 without it |
| `python3 studio.py thumbnail <p>` | draw `thumbnail.html` as `thumbnail.png`, in the video's theme and size (skill `vlow-thumbnail`) |
| `python3 studio.py posting <p>` | write the subtitle file and check the texts in `upload/post.md` (skill `vlow-posting`); uploads nothing |
| `python3 studio.py results @name` | read a channel that is online: its newest video, what is normal, the hits, and what to make next (skill `vlow-results`). Without a name: from `videos/results.csv`; `update` reads the known channels again |

`studio.py` at the repo root is a shortcut to `scripts/studio.py` in this skill. If only the skill folders were copied, run that
`scripts/studio.py` directly. The `vlow-*` skills need each other, so copy all of them.

## Workflow

No topic yet, or only a broad subject such as "coffee"? Find the idea first, with the skill `vlow-ideas`.
Another episode, or the same characters, place or voices as an earlier video? Start with the skill `vlow-series`.

0. **Choices.** For a new video, ask once: type or template, theme with its size, voice, SFX and music, visuals. Show what is ready from `tools` and `themes`
   and what you can do yourself (your own tools or connectors), and recommend something. Save the answers with `config` (skill `vlow-config`).
   Skip what the user already said, and what follows from it: where they will post it gives the size. Put all questions in one message, each with your suggestion, so that "as you suggest" is a full answer.
   If they leave it to you, use what is ready, free and allowed in a published video. The `say` voice is only for tests: suggest `edge` instead, and ask for its small install.
1. **Script.** Read [SCRIPT.md](SCRIPT.md), then write `script.txt` with the user. Check every claim and name the simplifications you made.
   Then let a fresh reader go through it once, with the skill `vlow-first-viewer`: a sentence costs nothing to change now.
   Wait for the user to approve the script before animating.
2. **Motion.** Read [SCENES.md](SCENES.md), and follow the type's skill. Do one scene per turn, starting with the first, on the timing estimated from the text.
   After each scene: `build`, `check`, `snap` at the key moments, and look at the images before reporting. Say what is really in the picture, not what the code should draw: is the thing large enough, does it have the right colour, does anything float or glare?
3. **Voice, sounds and pictures.** Once the motion is approved, run `needs`. Make the missing files with any tool, voice first, then run `voice` and `media` as it says.
   All scenes and SFX follow the voice automatically. Follow `vlow-tools` before using an online or paid tool.
   The voice stays one file per sentence. HyperFrames puts the sentences together: each is a clip of its own on the timeline, named after its words.
4. **Review.** Run `preview`, give the URL from its output and the seconds to look at. Collect the revisions, then build once. Studio may stay empty in the browser built into an agent's app, which can block its files: use a normal browser, and `snap` for your own checks.
5. **Render** only when asked.

## Read when needed

| File | When |
| --- | --- |
| [SCRIPT.md](SCRIPT.md) | **before writing or changing `script.txt`**: its format, pauses, length |
| [SCENES.md](SCENES.md) | **before writing the first scene**: the helpers, the technical rules, common mistakes |
| [CHECKING.md](CHECKING.md) | `check` gives a warning you do not know, or Studio stutters |
| [CODE.md](CODE.md) | changing the studio itself, for every video |
| [ADDING-TYPES.md](ADDING-TYPES.md) | a shape no type and no template offers |

Every key of `video.json` is in `vlow-config`.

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
