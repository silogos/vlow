"""Video types: layout and motion. One type = one skill, vlow-type-<name>/, with type.json, layout.json, scene.html and background.html.

Their content is described in ADDING-TYPES.md in the studio skill.
"""
import json

from .paths import SKILLS

DEFAULT = "explainer"
PREFIX = "vlow-type-"
KEYS = ("about", "keys", "parts", "visual", "logo", "full", "ask")


class KindError(Exception):
    pass


def names():
    return sorted(p.parent.name[len(PREFIX):] for p in SKILLS.glob(f"{PREFIX}*/type.json"))


def load(name):
    if name not in names():
        raise KindError(f"there is no video type \"{name}\". Choices: {', '.join(names())}")
    home = SKILLS / f"{PREFIX}{name}"
    lack = [f for f in ("layout.json", "scene.html", "background.html", "skeleton.html", "starter/script.txt", "starter/video.json") if not (home / f).is_file()]
    if lack:
        raise KindError(f"type {name}: these files are missing from {home.name}/: {', '.join(lack)}")
    data = json.loads((home / "type.json").read_text(encoding="utf-8"))
    bad = [k for k in data if k not in KEYS]
    if bad or not isinstance(data.get("parts"), dict) or "subtitle" not in data["parts"]:
        raise KindError(f"{home.name}/type.json: " + (f"unknown key \"{bad[0]}\"" if bad else "parts is required and must contain subtitle"))
    return {"keys": [], "visual": [900, 900], "logo": False, "full": False, "ask": {}, **data, "name": name, "dir": home,
            "layout": json.loads((home / "layout.json").read_text(encoding="utf-8"))}


def extra_keys():
    """video.json keys known only to certain types."""
    return {k for n in names() for k in load(n)["keys"]}
