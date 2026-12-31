# Adding a template

Part of the skill `vlow-templates`; read `SKILL.md` first.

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
