---
name: vlow-tools
description: "Make the voice, SFX, music and visuals of a video with any tool: your own tools or MCP connectors, any TTS, image, video or 3D program, own recordings, or the built-in examples (edge-tts, ElevenLabs, macOS voices, generated sounds, Blender). Use when the user names a tool, asks which tools are available, wants another voice, sound or picture tool, or wants to add one."
---

# Studio Tools

## Quick Start

The studio takes files, not tools. Any program, service, connector or person can make them.

1. If the user names a tool, use it, whether the studio knows it or not. Never replace it silently.
2. If they leave it to you, pick something **ready, free and allowed in a published video** and say which in one sentence: a tool of your own, or one from `python3 studio.py tools --json`. Nothing like that for the voice? Suggest `edge` and ask for its install; `say` is only for tests.
3. Tool in that list → save it with `config <p> voice=say`, then run `voice` or `media`. If it is not ready, pass on its `setup`.
4. Any other tool → the three ways below.

## Any other tool

| Way | When | How |
| --- | --- | --- |
| **Save the file** | you can call the tool yourself: a connector, an app, an API, a website the user works in | `needs <p> --json`, make each file, save it at its `save_as` |
| **One `tool.json`** | a command-line program the user will use again | describe the command in `tools/<kind>/<name>/tool.json`, no script needed |
| **`tool.json` and a script** | an API, or word times from the engine | the same folder with a small script; copy the closest example |

The last two are explained in [tools/README.md](tools/README.md). They let `voice` and `media` make only what changed.

What `needs` asks for, and what may be saved:

| Result | Save as |
| --- | --- |
| Voice | `recordings/<name>.wav`, one file per sentence, after `config <p> voice=recordings`. Also mp3, m4a, ogg, opus, flac, aac, aiff or webm. Speak the `text` of the row; `speaker` tells whose line it is |
| SFX | `assets/sfx/<name>.wav`, `.mp3` or `.m4a` |
| Music | `assets/music.mp3`, `.m4a` or `.wav`, with `music=file` |
| Image or video | `assets/visual/<name>.mp4`, `.webm`, `.png`, `.jpg`, `.webp` or `.svg`, shown with `{{visual('<name>')}}` |

- SFX and visual files saved this way win over the chosen tool, so one sound can be replaced without changing a setting.
- **Word times.** They are estimated from the loudness of the recording. If the engine or a transcriber gives real times, save `<same name>.json` next to the recording:
  `[["Late", 0.09, 0.32], ...]` (words as in the script, seconds).
- One long recording of the whole script → cut it into sentences first, for example at the pauses with FFmpeg.
- Do not join the sentences yourself. `voice` puts every sentence on the HyperFrames timeline as its own clip, with the pauses from the script between them.
- Voice first, then clips: `seconds` in `needs` is final only when `timing` is `voice`.

## A good voice from any engine

`voice` compares the finished sentences and lists what a listener would notice: a cut first or last letter, a long silence, one sentence much louder or
quieter, words missing or repeated, word times that do not match the script. It cannot hear a wrong word. So:

1. **Try one sentence first**, the hardest one, and let the user hear it before making the rest.
2. **Engines that sound different every time** (clones, most open models): make two or three takes of each sentence and keep the best. Keep the engine,
   voice, speed and settings the same for the whole video.
3. **Check the words.** If you have a transcriber, such as Whisper, compare its text with the script. It can be wrong about names and foreign words: let the user decide those.
4. **A short sentence sounds odd or its first letter is wrong?** Speak it together with the sentences around it, then cut it out at the pauses.
5. **A word is read wrongly?** Spell it for the engine as it sounds. For a tool, set `pronounce`; for files you make yourself, change only the text you send.
6. **Same loudness.** Bring all sentences to one level before saving them, without letting them clip.
7. Leave a little silence at both ends of a file. `voice` removes it and adds the pauses from the script.

Large local models: run one job at a time, and close the voice model before starting a transcriber. Two at once can fill the memory and make everything slow.

## Built-in tools

Working examples of the contract. They may be used as they are, changed, or copied for another tool.

| Kind | Tool | Good for | Options |
| --- | --- | --- | --- |
| `voice` | `edge` | natural voices, free, online, needs the `edge-tts` package. Follows `language` | `name` (`en-US-AndrewNeural`, `en-US-AvaNeural`, or any edge-tts voice), `rate` (`+10%`), `pitch` (`-14Hz`) |
| `voice` | `elevenlabs` | AI voices and voice clones, paid, online | `voice_id` (required), `model`, `language`, `settings` |
| `voice` | `say` | macOS, free, offline, basic quality; for tests, not for videos you publish (Apple's licence) | `name` (`Samantha`; list: `say -v '?'`), `rate` (`180`) |
| `voice` | `recordings` | finished files from any engine or the user's own voice, one per sentence | – |
| `sfx` | `synth` | generated sounds, free; names below | `prompt` |
| `sfx` | `elevenlabs` | any sound from a description, paid, online | `prompt`, `seconds`, `prompt_influence`, `model` |
| `sfx` | `file` | sounds from any tool in `assets/sfx/` | – |
| `music` | `synth` | simple background music, free | `prompt` (`calm`, `bright`, `playful`) |
| `music` | `elevenlabs` | music from a description, paid, online | `prompt` (required), `model` |
| `music` | `file` | music from any tool in `assets/music.mp3` | – |
| `visual` | `file` | images, videos and 3D models (`.glb`) from any tool in `assets/visual/` | – |
| `visual` | `blender` | 3D objects and motion as a clip, free | skill `vlow-blender` |
| `visual` | `blender-glb` | a 3D model the scene draws live, free | skill `vlow-blender-live` |
| `visual` | `gnm` | a realistic person who talks and gestures, free | skill `vlow-gnm` |

With `edge` and `elevenlabs`, word times come from the engine. With the others they are estimated from the audio and can be slightly off.
`edge` uses Microsoft's speech service through edge-tts, which is not an official Microsoft product.

Three.js is not in `tools`, because scenes draw it directly. See `vlow-threejs`.
Tools you add show up only in `tools`. If this table and `tools` disagree, follow `tools`.

## Ask first
- **Paid tools**, your own connectors included. `voice` and `media` stop and show what would be made. Show that to the user, and use `--yes`
  only after they agree. The approval covers that request only.
- **Online tools**, your own connectors included. Before the first use in a project, say that the script or the description is sent to that service.
- **Installing packages or programs.**
- **API keys** are set by the user as environment variables. Do not ask them to paste keys into the chat, and do not write keys to files.
- **Voice clones** only of the user's own voice, or with the owner's permission.

## video.json

```json
"voice":  { "tool": "elevenlabs", "voice_id": "...", "pronounce": { "SQL": "sequel" } },
"sfx":    { "tool": "synth", "volume": 0.5, "sounds": {
              "printer": { "tool": "elevenlabs", "prompt": "old printer starting up", "seconds": 2 } } },
"music":  { "tool": "elevenlabs", "prompt": "calm lo-fi, soft piano", "volume": 0.2 },
"visual": { "tool": "blender", "items": { "cube": { "source": "blender/cube.py", "seconds": 4 } } }
```

- Each sound or visual can use another tool through its own `tool`.
- Without `name`, `edge` and `say` use the standard voice of the video's `language`.
- Without options the tool's name is enough: `"voice": "say"`. `false` turns off `voice`, `sfx`, `music` or `visual`.
- The options of each tool are in `tools --json`. Misspelled keys or tool names are rejected with the right choices.
- `pronounce` fixes words that are read wrongly. The subtitle stays as written.
- `speakers` gives a voice to sentences marked entirely with `*...*` or `_..._`, using the same options as the tool:
  `"voice": {"tool": "edge", "speakers": {"*": {"name": "en-US-AvaNeural"}, "_": {"name": "en-US-AndrewNeural", "pitch": "-14Hz"}}}`.
  Other sentences use the normal options.
- Results are reused as long as the request is the same. Changing `volume` remakes nothing.

## Sound effects in a scene

```html
<sfx name="pop" at="at('index')">
<sfx name="printer" at="at('server', 2) + 0.2" volume="0.4">
```
Write it outside `<script>`. Use sound only for something visible, one or two per sentence at most.
With `synth`, `name` is one of these; other tools need a `prompt` in `sfx.sounds`:

| Name | Sound | Name | Sound |
| --- | --- | --- | --- |
| `click` | short click | `boing` | spring |
| `tap` | knock | `fall` | falling whistle |
| `pop` | pop | `crash` | hard hit |
| `whoosh` | something passing | `crumble` | falling apart |
| `ding` | bell | `chew` | chewing |
| `chime` | rising notes | `crickets` | crickets |
| `wrong` | error buzz | | |

## Changing a built-in tool
The scripts are in `tools/<kind>/<name>/run.py` (ElevenLabs: `tools/_lib/elevenlabs.py`) and may be changed. A new sound for
`synth` is one line in `SOUNDS` in `tools/sfx/synth/run.py`; its name then works in `<sfx name="...">`.
SFX, music and visuals from free tools are remade after the script changes: run `media`. Paid results are not, so nothing is charged again.
If choices or options were added, update `tool.json` and the tables above.

## Adding a tool
Read [tools/README.md](tools/README.md). Create `tools/<kind>/<name>/` with `tool.json` and its script, check the API's official documentation,
and try one sentence or one sound before using it for a whole video. Paths here are relative to this skill's folder.

## Common Mistakes

- Installing a built-in tool the user did not ask for → use what they or you already have, and save its files where `needs` says.
- Running `--yes` to get past the stop → show the user the list and wait for their answer: it spends their money.
- `voice` says "Listen to these again" → play those files. Make a sentence again if you hear it too; if it sounds right, leave it.
- Changing `voice` and only running `build` → run `voice` again; until then the old voice stays and `build` says so.
- Changing the voice under finished 3D clips → match them again: word times moved, and the clip's script holds seconds.

## See Also

- `vlow-config` — changing tools in one command
- `vlow-blender`, `vlow-blender-live`, `vlow-threejs` — 3D visuals
