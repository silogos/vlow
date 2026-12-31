# Sound

Part of the skill `vlow-realistic`; read `SKILL.md` first.

Every guide ends with its sounds. They are calculated from the same words and functions as the picture. Write `videos/<p>/sound/make.py`, and run it again whenever the script or the voice changes:
```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "skills/vlow-realistic/scripts"))
from scene_time import scene, linear, smooth, rand
import race_sound as rs, weather_sound as ws, room_sound as room

s = scene("<p>")                                             # or scene("<p>", "<scene>") when there are more
pour = lambda t: smooth(t, s.at("rain"), 1.5)                # the same line as in the scene
rs.save(s.sfx / "rain.wav", *ws.rain(pour, s.seconds), fade=0.5)
```
In the scene: `<sfx name="rain" at="0" volume="0.5">`. This `volume` replaces the one in `video.json`, and a file in `assets/sfx/` is used whatever `sfx` tool is set.
- `rs.save` makes the loudest moment of every file equally loud. A drizzle is therefore as loud as a downpour until you lower its `volume`, to about 0.3.
- A video without a voice: `studio.py config <p> voice=false`. The estimated times are then final. Give a scene that needs more time `ending=3` in the settings, or a pause in the script.
