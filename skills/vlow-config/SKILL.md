---
name: vlow-config
description: "Show and change every setting of a video or of the studio: video type, language, style or theme including size (9:16, 4:5, 1:1, 16:9 or custom), subtitle motion, TTS and voice, SFX, music, visuals, avatar, title, and defaults for new projects. Use when the user wants to configure, switch or view any setting, such as \"config\", \"make it YouTube size\", \"use ElevenLabs\", \"change the style\" or \"turn off the music\"."
---

# Studio Config

All settings of a video live in its `video.json`. One command shows and changes them.

## Quick Start

```bash
python3 studio.py config <p>                                  # current settings, choices, and tools that are ready
python3 studio.py config <p> theme=newspaper title=Cache      # change
python3 studio.py config <p> voice=say voice.name=Samantha music.volume=0.1 sfx=false
python3 studio.py config defaults type=promo voice=say         # defaults for new projects
python3 studio.py new <p> type=promo theme=newspaper             # while creating a project
```

- Quote values with spaces: `"title=How a cache works"`. The value `null` removes a key.
- If one value is wrong, nothing is saved and the message lists the right choices.
- Switching tools drops the old tool's options. `pronounce`, `volume`, `sounds` and `items` stay.
- `false` clears that section. The old value is printed on the `changed` line, so it can be restored.

## Workflow

1. Run `config <p>`. Without a project name, ask whether it is for one video or for the defaults (`defaults`).
2. If the user already said what they want, change it. If they only say "configure it", ask once:
   **type, style with its size, voice, SFX and music**, with your recommendation first. Offer only what `config` prints.
3. Change everything in one command.
4. Run what the table below asks for, then `check` and `snap`, and look at the images before reporting.

| Changed | Run afterwards | Details |
| --- | --- | --- |
| `theme` (size included) | `build`; `media` if there are Blender visuals | `vlow-themes` |
| `voice`, `language` | `voice` | `vlow-tools` |
| `sfx`, `music`, `visual` | `media` | `vlow-tools`, `vlow-visuals` |
| `title`, `subtitle`, `ending` | `build` | `vlow-studio` |
| `toggle`, `avatar` and other type-only keys | `build` | the type's skill |
| `type` | adapt script and scenes, then `build` | the type's skill |

Paid tools, online tools, package installs and API keys follow the permission rules in `vlow-tools`. Choosing one in `config` does not use it yet.

## Video size
Size is part of the style, so it is written in the theme as `format`. A video has one size and follows its theme.

```bash
python3 studio.py theme newspaper-youtube --theme newspaper format=landscape   # a new style with its own size
python3 studio.py config <p> theme=newspaper-youtube
```

| `format` | Size | For |
| --- | --- | --- |
| `vertical` | 1080×1920 (9:16) | Reels, Shorts, TikTok |
| `portrait` | 1080×1350 (4:5) | Instagram feed |
| `square` | 1080×1080 (1:1) | feeds, presentations |
| `landscape` | 1920×1080 (16:9) | YouTube, presentations |
| `1200x1500` | custom size, even numbers 480–3840 | anything |

- `config <p> format=square` makes one video differ from its theme. `format=null` returns it to the theme's size.
- Scenes need no rewrite when the size changes. The picture area gets smaller in `square`, so follow the minimum text size in the type's skill.
- A custom size uses the layout of the closest shape, scaled and centred. Check with `snap`.
  To place parts yourself, add the size (such as `"1200x1500"`) to `layout.json` in the type's skill.
- To name your own size, add `formats/<name>.json` in this skill's folder.

## Style
Pick an existing theme with `theme=`. For your own size, colours or fonts:

```bash
python3 studio.py theme <name> --theme paper format=portrait font=Poppins radius=20 colors.accent-2=#1D4ED8
```
`--theme` names the theme to start from, which stays unchanged. The same command without `--theme` edits an existing theme.
The meaning of each colour and an example with brand colours are in `vlow-themes`.

## Language
`language=id` says which language the script is in (`en` by default). `edge` and `say` then use a standard voice of that language, unless `voice.name` picks one.
For a studio that always works in one language: `config defaults language=id`.

## Subtitles
`subtitle.motion=soft` fades words in without a bounce, `instant` shows them at once, `bounce` is the default. `subtitle.size` sets the font size.
`ending=3` holds the last image for 3 seconds after the last word (2 by default).

## Not a setting
Background patterns, layout, transitions and other behaviour are changed in the code. See `skills/vlow-studio/CODE.md`.
If the tool the user wants is not in `config`, it can still be used: `voice=recordings`, `sfx=file`, `music=file` and `visual=file` take finished files from anything. `needs <p>` lists them; the skill `vlow-tools` explains it.

## Every key of `video.json`

- `type`: video type. `title`: title or product name. `series`: the series this episode belongs to.
- `language`: language of the script, such as `en`, `id` or `pt-BR`. It sets the reading pace of the estimate and the standard voice.
- `theme`: the look, including the size. See `vlow-themes`.
- `format` (optional): only for a video whose size should differ from its theme. See "Video size" above.
- `ending`: how long the last image stays after the last word, 2 seconds by default.
- `subtitle`: `motion` (`bounce`, `soft`, `instant`) and `size`.
- Keys of one type only, such as `avatar` and `toggle` for explainer: see that type's skill.
- `voice`, `sfx`, `music`, `visual`: see `vlow-tools`.

## Common Mistakes

- Changing `format` in a built-in theme for one video → create a theme with `theme <new> --theme <old>`: the edit would resize every video using it.
- Making the same video in several sizes unasked → one video, one size. If the user does ask: `copy <p> <new> theme=<other theme>`,
  and `copy <p> <new> --replace` to refresh the copy. Its old version moves to `videos/.old/`, and edits made directly in the copy are replaced.
- Reporting right after `config` → run the command from the table first: `config` only saves the choice.

## See Also

- `vlow-themes` — creating a theme
- `vlow-tools` — tools and their options
- `vlow-studio` — the workflow
