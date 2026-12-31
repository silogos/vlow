# Changing the code

Part of the skill `vlow-studio`; read `SKILL.md` first.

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
