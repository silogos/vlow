---
name: vlow-type-interview
description: "The interview video type: two characters talking on a full vertical screen, subtitles coloured by speaker, no card or title. Use when the user asks for a comedy sketch, street interview or two-person dialogue, or when writing the script and scenes of a project whose \"type\" is interview."
---

# Video Type: interview

The workflow is in the `vlow-studio` skill. Characters and sets can come from any tool; ready-made 3D ones are in `vlow-blender` and `vlow-threejs`.

## Quick Start

```bash
python3 studio.py new <p> type=interview format=vertical
```

## Script
- One line = one person speaking. Mark every block: `*Sir, why*|*so relaxed?*` for the one asking, `_Keep a_|_cool head._` for the one answering, so their subtitles differ in colour.
- `|` blocks of 2–4 words. Short answers are funnier than explanations.
- Add `(pause 0.5)` to `(pause 1.5)` after a sentence whose joke is in the picture, so viewers have time to see it.
  Write under the sentence what happens, `// Picture: a block of ice falls on his head.`, so the script can be judged and animated.
- The joke: an expression taken literally, then shown. Create your own characters, names and jokes.

## Two voices
Fill in `voice.speakers` in `video.json`: `"*"` for the one asking, `"_"` for the one answering (example in `vlow-tools`). Different pitch and pace make them easy to tell apart.
Until it is filled in, both speak with the same voice. For real voices, or two different voice engines, use `voice=recordings`: `needs` gives the file name and speaker of each sentence.

## Picture
- The area is 1080×1920. Subtitles sit at top 1050–1240, the lower limit of the safe area of Reels, TikTok and Shorts. Keep faces and important events between 290 and 1040; below that, bodies and legs are fine.
- Change the camera angle with the speaker: both first, then close on the one answering. In a scene with `three`: `vlow-camera`.
- Set and characters stay the same within an episode. The same two people in another episode: `vlow-series`.

## Common Mistakes

- Rendering the 3D clips before the voice is final → choose the voice first: mouths and events follow the time of each word.
- A sentence with only some words marked → mark all of it, or `voice.speakers` treats it as neither speaker.

## See Also

- `vlow-tools` — voices per speaker and own recordings
- `vlow-series` — the next episode with the same characters, place and voices
- `vlow-blender` — characters, camera and timing
