# Tools

These folders are examples of one contract. A tool that is not here needs no folder at all: save its files where `python3 studio.py needs <project>` says.
Add a folder when a tool will be used again, so `voice` and `media` can run it and remake only what changed.

One tool is one folder: `tools/<kind>/<name>/`, where the kind is `voice`, `sfx`, `music` or `visual`.
A new tool shows up in `python3 studio.py tools` right away and can be chosen in `video.json`. No other code changes.

## tool.json

```json
{
  "about": "One sentence: what this tool is and when it fits.",
  "online": "name of the service, if data is sent to the internet",
  "paid": true,
  "needs": {
    "env": ["NAME_API_KEY"],
    "program": ["ffmpeg", "blender|/other/location/blender"],
    "python": { "module_name": "pip-package-name" },
    "os": "darwin"
  },
  "setup": "How to get it ready.",
  "options": { "prompt": "short explanation" },
  "ext": "wav",
  "run": ["{python}", "./run.py"]
}
```

- `paid: true` keeps the tool from running without `--yes`.
- `run` may use any program. `{name}` is replaced by that value of the request below, such as `{text}`, `{out}` or an option, and by the path of a program in `needs`.
- `ext` (optional, for audio) is the ending of `out`, for programs that choose the format by the file name.
- `./` and `../` are relative to the tool's folder. `{python}` is the Python in the studio's `.venv` if it
  has the packages the tool needs, or else the one running `studio.py`. For another Python (such as a local model with its own venv), write its path.
- `voices` (optional, for `voice`) is the standard voice per language, such as `{"en": "Name", "id": "Name"}`. It fills the option `name`
  when `video.json` does not name a voice.
- `theme: true` (optional, for `visual`) adds `colors`, the theme's colours, to the request. The result is remade when the theme changes.
- Only keys listed in `options` may be used in `video.json`, so list them all.
- API keys are read from environment variables. Do not store them in `tool.json` or `video.json`.

## Request and result

A tool receives one JSON object on stdin and runs in the video's project folder:

| Kind | Request, besides the options from video.json | File at `out` |
| --- | --- | --- |
| `voice` | `text` | audio of one sentence |
| `sfx` | `prompt`, `name` | short audio |
| `music` | `prompt`, `seconds` | audio |
| `visual` | `name`, `source`, `format`, `width`, `height`, `fps`, `seconds` | image, video or 3D model (`glb`) matching `format` |

Audio may be in any format FFmpeg reads. On failure, write the message to stderr and exit with a non-zero code.

A `voice` tool may print word times as its last line, in seconds:
```json
{"marks": [["Hello", 0.0, 0.42], ["world", 0.5, 0.9]]}
```
Without it, word times are estimated from the audio.

Any other tool may print `{"notes": ["..."]}` as its last line. `media` shows them, for a result that is usable but not complete.

## Smallest examples

A command-line program needs only `tool.json`, no script. This is a complete voice tool:
```json
{
  "about": "My TTS program.",
  "ext": "wav",
  "needs": { "program": ["my-tts"] },
  "options": { "name": "the voice" },
  "run": ["{my-tts}", "--voice", "{name}", "--output", "{out}", "{text}"]
}
```
An option used in `run` has to be set, here with `voice.name=...` in `config`. For optional ones, or an API, write a script:

```python
import json, subprocess, sys
req = json.load(sys.stdin)
subprocess.run(["tts-program", "--text", req["text"], "--output", req["out"]], check=True)
```
