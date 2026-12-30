"""The seconds of the words of a scene, for sound/make.py, so sounds follow the script just as the picture does. Usage is in the vlow-realistic skill."""
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


class Scene:
    """scene("project", "id"): at("word", nth) and end("word", nth) as in the scene, seconds: its length, start: when it begins in the video, sfx: the folder for the files"""
    def __init__(self, project, sid=None):
        run = subprocess.run([sys.executable, str(ROOT / "studio.py"), "words", project, "--json"], capture_output=True, text=True)
        if run.returncode: sys.exit(run.stdout + run.stderr)
        scenes = json.loads(run.stdout)["scenes"]; found = next((s for s in scenes if sid in (None, s["id"])), None)
        if not found: sys.exit(f"{project} has no scene \"{sid}\". Its scenes: {', '.join(s['id'] for s in scenes)}")
        self.words = [(self._key(w), t0, t1) for w, t0, t1 in found["words"]]; self.seconds, self.start = found["seconds"], found["start"]
        self.sfx = ROOT / "videos" / project / "assets" / "sfx"

    @staticmethod
    def _key(word): return re.sub(r"[\W_]+", "", word.lower())

    def _find(self, word, nth):
        hits = [w for w in self.words if w[0] == self._key(word)]
        if len(hits) < nth: sys.exit(f"The word \"{word}\"{f' (number {nth})' if nth > 1 else ''} is not in this scene. Its words: {' '.join(w[0] for w in self.words)}")
        return hits[nth - 1]

    def at(self, word, nth=1): return self._find(word, nth)[1]
    def end(self, word, nth=1): return self._find(word, nth)[2]


scene = Scene


def linear(t, start, length): return min(1, max(0, (t - start) / length))
def smooth(t, start, length): u = linear(t, start, length); return u * u * (3 - 2 * u)
def rand(i): n = math.sin(i * 127.1 + 311.7) * 43758.5453; return n - math.floor(n)  # the same numbers as rand() in the scene
