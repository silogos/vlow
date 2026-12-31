# Checking and watching

Part of the skill `vlow-studio`; read `SKILL.md` first.

## Warnings of `check`

- `line_unread` for all closing text at once is sometimes wrong. `snap` the last seconds; if the text is there, ignore it.
  For a subtitle in the middle, the block passes too quickly: merge it with its neighbour (remove one `|`) or lower `voice.rate`.
- A contrast warning naming a background colour that is not behind the text is sometimes wrong too: run `check` again and look at a `snap`.
- `composition_file_too_large` comes with every 3D scene, because the engine is included. It does not affect the result.
- `outside_safe_zone` by a few pixels while text is entering can be ignored. Limits differ per size, so check again after changing the size.

## A lighter preview

**Light preview, only when the user wants it.** A heavy 3D scene stutters in Studio, because every picture is calculated while it plays. `preview <p> --light` draws 3D at half the size, without motion blur and other effects of `photo()`; places, camera and times stay the same. Offer it when the user says Studio is slow; the normal preview has full quality.
- While they watch the light version, rebuild with `build <p> --light`. Any other command (`build`, `check`, `snap`, `render`) puts full quality back.
- It is for judging movement. Judge the look with `snap`, and never export with the button in Studio while it is light: `studio.py render` always has full quality.
- Scenes without 3D do not change.
