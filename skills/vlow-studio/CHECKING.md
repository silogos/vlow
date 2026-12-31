# Checking and watching

Part of the skill `vlow-studio`; read `SKILL.md` first.

## Warnings of `check`

- A red box in the picture is a mistake in the code of that scene, in its own words. It is in `snap`, `preview` and the MP4 until it is fixed.
- `line_unread` for all closing text at once is sometimes wrong. `snap` the last seconds; if the text is there, ignore it.
  For a subtitle in the middle, the block passes too quickly: merge it with its neighbour (remove one `|`) or lower `voice.rate`. For the last block of a scene, `(pause 1)` under the sentence keeps it longer. In a short video with quick speech some of these always stay; mind the opening and the numbers, where people really have to read.
- A contrast warning or error is sometimes wrong too, even when it is the only reason for `Check failed`. `snap` the exact seconds it names.
  If the text is easy to read there, it is a false alarm: leave the colours as they are, and tell the user so. If it is not, change the colour.
- `composition_file_too_large` comes with every 3D scene, because the engine is included. It does not affect the result.
- `film_silent` and `audio_none` only say that there is no sound yet. They go away once the voice is made.
- `outside_safe_zone` by a few pixels while text is entering can be ignored. Limits differ per size, so check again after changing the size.

## A lighter preview

**Light preview, only when the user wants it.** A heavy 3D scene stutters in Studio, because every picture is calculated while it plays. `preview <p> --light` draws 3D at half the size, without motion blur and other effects of `photo()`; places, camera and times stay the same. Offer it when the user says Studio is slow; the normal preview has full quality.
- While they watch the light version, rebuild with `build <p> --light`. Any other command (`build`, `check`, `snap`, `render`) puts full quality back.
- It is for judging movement. Judge the look with `snap`, and never export with the button in Studio while it is light: `studio.py render` always has full quality.
- Scenes without 3D do not change.
