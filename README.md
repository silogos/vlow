# VLOW

Make videos from a text file, with any AI agent, any voice engine and any picture tool.

```
# hook
This video was not *dragged* by hand|on a timeline.
Its only source is|_one text file_.
```

You write a script. The studio takes care of layout, text, background, voice and the time of every word. Pictures
are made per scene, and their motion is tied to words: `pop('#number', at('slow'))`. When the script or the voice changes,
the motion follows.

You choose the video type, the theme with its size, and the tools. The studio fixes only where files go and how words set the timing.
The tools inside are examples: use them, or bring your own.

## Requirements
- Python 3.10 or newer. The studio itself needs no packages.
- Node.js 22 or newer, for [HyperFrames](https://hyperframes.heygen.com).
- FFmpeg, for voice and rendering.
- Internet, because GSAP and HyperFrames are loaded from the network.
- A voice engine, any you like. `python3 studio.py tools` shows which built-in ones are ready and how to install the default one; for your own, see [Any tool](#any-tool).

## Get it
```bash
git clone https://github.com/silogos/vlow.git
cd vlow
```
Run every command from this folder. Your videos go into `videos/`, which git leaves out, so they stay on your computer.

## Try an example
```bash
python3 studio.py media one-text-file
python3 studio.py preview one-text-file
```
It has music and SFX, but no narration until you run `voice`.
The other folders in `examples/` show other video types and picture tools. Some need the program they are named after.

## Make your own video
```bash
python3 studio.py new first-video type=explainer theme=paper
```
Then open this folder in your AI agent and say, for example:

> Help me write a script about how a cache works for the project first-video.

It works without an agent too: edit `script.txt` and `scenes/`, then run `build`. `python3 studio.py` shows how to start, and `--help` lists every command.

## Skills Included

| Skill | Covers |
| --- | --- |
| **vlow-studio** | the workflow, commands, script format, writing scenes, changing the code |
| **vlow-type-...** | one skill per video type: layout, script and motion. `python3 studio.py types` lists them |
| **vlow-ideas** | finding what to make a video about |
| **vlow-series** | the same characters, place, voices and look in every episode |
| **vlow-first-viewer** | a reader who knows nothing tells you if the script is clear, before voice and animation |
| **vlow-visuals** | what a scene shows, and which skill to use for 3D |
| **vlow-tools** | voice, sounds, music and visuals with any tool |
| **vlow-themes** | size, colours, fonts and background |
| **vlow-config** | every setting in one command, and video sizes |
| **vlow-thumbnail** | the thumbnail or cover |
| **vlow-posting** | uploading: title, description, caption, hashtags, sources, subtitle file, AI label |
| **vlow-results** | reads your channel: the newest video, which videos worked, what to make next |

There are more in `skills/`, such as those for a single 3D tool.

![Explainer and promo](docs/types.jpg)

A new video type is one skill folder: [how to add a type](skills/vlow-studio/ADDING-TYPES.md).
The studio makes videos from scripts. It does not cut camera footage.

## How It Works

Your agent loads a skill when your request matches its description:

- I don't know what to make a video about → `vlow-ideas`
- make a video about something → `vlow-studio` and the skill of its type
- make another episode with the same characters → `vlow-series`
- is this script clear, or boring? → `vlow-first-viewer`
- make a thumbnail for it → `vlow-thumbnail`
- write the title and description, or get it ready to upload → `vlow-posting`
- this is my channel, what should I make next? Or: why do my videos stay stuck? → `vlow-results`
- change the size for YouTube, or another setting → `vlow-config`
- use my brand colours → `vlow-themes`
- use another TTS, another tool, or my own recordings → `vlow-tools`
- show it as a diagram, a clip or in 3D → `vlow-visuals`

The skills live only in `skills/`. Each agent looks in its own folder, which holds small pointers to `skills/`:

| Agent | Folder it reads |
| --- | --- |
| Codex, Gemini CLI, Cursor, OpenCode | `.agents/skills` |
| Claude Code | `.claude/skills` |
| GitHub Copilot | `.github/skills` |
| Others | `AGENTS.md`, which points straight to `skills/` |

The pointers come with the repo and are not meant to be edited. After adding a skill, refresh them with `python3 studio.py agents`.
If your agent does not read `AGENTS.md` by itself, start with: "Read AGENTS.md, then help me make a video."

To use the studio in another repo, copy `skills/`, `studio.py` and `AGENTS.md` there, then run `python3 studio.py agents`.

## Settings
```bash
python3 studio.py config first-video
python3 studio.py config first-video theme=newspaper voice=say language=id
```
The first shows the current settings and their choices, the second changes them. With an agent, just say
"make it YouTube size" or "use the Mac voice". `config defaults ...` changes the defaults for new projects.
`language` is the language of your script (`en` by default). It picks a matching voice and reading pace.

### Video size
Size is written in the theme, together with its colours and fonts. Pick one or write your own, such as `format=1200x1500`:

```bash
python3 studio.py theme newspaper-youtube --theme newspaper format=landscape
python3 studio.py config first-video theme=newspaper-youtube
```

| `format` | Size | For |
| --- | --- | --- |
| `vertical` | 1080×1920 | Reels, Shorts, TikTok |
| `portrait` | 1080×1350 | Instagram feed |
| `square` | 1080×1080 | feeds, presentations |
| `landscape` | 1920×1080 | YouTube, presentations |

![Available sizes](docs/formats.jpg)

When the size changes, the layout adapts and scenes need no rewrite.

## Any tool
```bash
python3 studio.py needs first-video
```
This lists every voice, sound, music and picture file the video needs: its path, the text to speak, its size and length. Make them with anything
(an app, an API, a connector of your agent, a microphone), save them there, and run the command it prints. Nothing has to be programmed.
For a voice engine the studio does not know, first set `voice=recordings`. With an agent, just say "use my TTS for the voice".

## Built-in tools
```bash
python3 studio.py tools
```
This shows which tools are ready and what is missing. Choose one with `config`, then run `python3 studio.py voice <project>` for narration
and `python3 studio.py media <project>` for sounds, music and visuals. The same result is never made twice.
Every tool with its options is in the skill [vlow-tools](skills/vlow-tools/SKILL.md).

- **Cost:** paid tools do not run until you agree with `--yes`.
- **Data:** online tools send your script or sound description to their service.
- **API keys** are environment variables, never in `video.json`.
- **Voice clones:** only your own voice, or that of someone who gave permission.

Using the same program often, such as a local TTS? Describe it once in a `tool.json`: [how to add a tool](skills/vlow-tools/tools/README.md).

## Themes
```bash
python3 studio.py themes
python3 studio.py theme my-brand --theme paper
```
![Built-in themes](docs/themes.jpg)

The first lists the themes, the second makes your own from one of them. A theme is one JSON file, and its text contrast is checked automatically.

## Change the studio
Every script, tool, theme and format is inside `skills/`, so an agent can read the guide and change it in one go:

> Add a clapping sound to the generated sounds.
> Make a theme from `newspaper`, but with a green accent.
> Make a new video type for quotes: one sentence in the middle and a name below it.
> Give the background larger dots.

## Inside a project
```
script.txt    the script
video.json    title, theme and tools
scenes/       the picture of each scene
recordings/   voice files, one per sentence, if you bring your own
assets/       music, sfx/, visual/ and other files, from any tool
<tool>/       sources of a visual tool, if used
```
`index.html`, `compositions/`, `data/` and `assets/gen/` are generated. Do not edit them.

## License
[MIT](LICENSE). Three.js, included in `skills/vlow-threejs/lib/` and `skills/vlow-blender-live/lib/`, is MIT too: [its license](skills/vlow-threejs/lib/LICENSE).
HyperFrames, voice engines and other tools have licenses of their own.
