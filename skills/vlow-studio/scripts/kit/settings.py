"""Reads and checks video.json. Misspelled keys are rejected, so no choice is ignored silently."""
import difflib
import json
import re

from . import kinds, script, tools

MOTION = ("bounce", "soft", "instant")
TEXT = ("title", "name", "voice_id", "prompt", "model")  # always text, even when written like a number: title=2026
TOP = ("type", "title", "language", "format", "theme", "subtitle", "ending", "voice", "sfx", "music", "visual", "series")
DEFAULT_TOOL = {"voice": "edge", "sfx": "synth", "music": "file", "visual": "file"}
EXTRA = {"voice": ("tool", "pronounce", "speakers"), "sfx": ("tool", "volume", "sounds"), "music": ("tool", "volume"), "visual": ("tool", "items")}
ITEM = {"sfx": ("tool", "prompt"), "visual": ("tool", "source", "format", "seconds", "width", "height", "fps", "prompt")}


class SettingsError(Exception):
    pass


def _fail(text):
    raise SettingsError(f"video.json: {text}")


def _keys(data, allowed, where):
    if not isinstance(data, dict):
        _fail(f"{where} must be an object {{...}}")
    for k in data:
        if k not in allowed:
            near = difflib.get_close_matches(k, allowed, 1, 0.6)
            _fail(f"unknown key \"{k}\" in {where}." + (f" Did you mean \"{near[0]}\"?" if near else "") + f"\n  Allowed: {', '.join(sorted(allowed))}")


def _volume(data, where):
    v = data.get("volume", 0)
    if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 3.9:
        _fail(f"volume in {where} must be a number, 0 to 3.9 (1 = original loudness)")


def _tool(kind, data, default):
    try:
        return tools.load(kind, data.get("tool", default))
    except tools.ToolError as e:
        _fail(str(e))


def _section(cfg, kind, language):
    """false = off, "name" = short for {"tool": "name"}."""
    value = cfg.get(kind)
    if value is False:
        return False
    if isinstance(value, str):
        value = {"tool": value}
    data = {} if value is None or value is True else value
    if not isinstance(data, dict):
        _fail(f"{kind} must be an object, a tool name, or false")
    data = {"tool": DEFAULT_TOOL[kind], **data}
    tool = _tool(kind, data, None)
    own = tuple(tool.get("options", {}))
    if kind in ("voice", "music"):
        _keys(data, EXTRA[kind] + own, f"{kind} (tool {tool['name']})")
    else:
        _keys(data, EXTRA[kind], kind)
        field = "sounds" if kind == "sfx" else "items"
        entries = data.get(field) or {}
        if not isinstance(entries, dict):
            _fail(f"{kind}.{field} must be an object {{\"name\": {{...}}}}")
        data[field] = {}
        for name, item in entries.items():
            item = {"prompt": item} if isinstance(item, str) else item
            where = f"{kind}.{field}.{name}"
            if not isinstance(item, dict):
                _fail(f"{where} must be an object")
            its = _tool(kind, item, data["tool"])
            _keys(item, ITEM[kind] + tuple(its.get("options", {})), f"{where} (tool {its['name']})")
            data[field][name] = item
    if kind == "voice" and "voices" in tool and not data.get("name"):
        data["name"] = tool["voices"].get(language) or tool["voices"].get(language.split("-")[0])
        if not data["name"]:
            _fail(f"the tool {tool['name']} has no standard voice for language \"{language}\" (it has: {', '.join(tool['voices'])}). Choose one with voice.name=...")
    if not isinstance(data.get("pronounce", {}), dict):
        _fail("voice.pronounce must be an object {\"word\": \"spelling\"}")
    if "speakers" in data:
        if tool["manual"]:
            _fail(f"the tool {tool['name']} does not use voice.speakers, because every sentence already has its own file")
        _keys(data["speakers"], ("*", "_"), "voice.speakers")
        for mark, item in data["speakers"].items():
            _keys(item, own, f"voice.speakers.{mark} (tool {tool['name']})")
    _volume(data, kind)
    return data


def load(project):
    return check(json.loads((project / "video.json").read_text(encoding="utf-8")))


def edit(data, pairs):
    """Apply ["format=landscape", "voice.name=Damayanti", "music=false"]. The value null removes the key. -> new copy"""
    data = json.loads(json.dumps(data))
    before = data.get("type")
    for pair in pairs:
        path, eq, text = pair.partition("=")
        if not eq or not all(path.split(".")):
            _fail(f"\"{pair}\" must be written key=value, such as format=landscape or voice.name=Damayanti")
        if not text.strip():
            _fail(f"{path} has no value. To remove it, write {path}=null")
        try:
            value = json.loads(text)
        except json.JSONDecodeError:
            value = text
        *parents, last = path.split(".")
        if last in TEXT and isinstance(value, (bool, int, float)):
            value = text
        spot = data
        for k in parents:
            if not isinstance(spot.get(k), dict):  # expand a short form such as "voice": "say" first
                spot[k] = {"tool": spot[k]} if isinstance(spot.get(k), str) and k in tools.KINDS else {}
            spot = spot[k]
        if value is None:
            spot.pop(last, None)
        elif not parents and path in tools.KINDS and isinstance(value, (str, bool)) and value is not False:
            # switching tools: options of the old tool are dropped, common settings stay
            old = data.get(path) if isinstance(data.get(path), dict) else {}
            if value is True or value == old.get("tool"):
                data[path] = old or {}
            else:
                data[path] = {"tool": value, **{k: v for k, v in old.items() if k in EXTRA[path] and k not in ("tool", "speakers")}}
        else:
            spot[last] = value
    if data.get("type") != before and data.get("type") in kinds.names():  # the new type does not know the old type's own settings
        for k in kinds.extra_keys() - set(kinds.load(data["type"])["keys"]):
            data.pop(k, None)
    return data


def check(cfg):
    kind = kinds.load(cfg.get("type", kinds.DEFAULT))
    _keys(cfg, TOP + tuple(kind["keys"]), f"the settings of type {kind['name']}")
    if not isinstance(cfg.get("title", ""), str):
        _fail("title must be text")
    if not isinstance(cfg.get("series", ""), str):
        _fail("series must be the name of a folder in videos/series/")
    if not isinstance(cfg.get("avatar", True), bool):
        _fail("avatar is only true or false. To change its images, replace the files in assets/avatar/")
    language = cfg.get("language", script.LANGUAGE)
    if not re.fullmatch(r"[a-z]{2,3}(-[A-Za-z0-9]+)*", str(language)):
        _fail("language must be a code such as en, id, es or pt-BR")
    end = cfg.get("ending", 2)
    if isinstance(end, bool) or not isinstance(end, (int, float)) or not 0.5 <= end <= 10:
        _fail("ending must be a number, 0.5 to 10 seconds after the last word")
    sub = cfg.get("subtitle", {})
    _keys(sub, ("motion", "size"), "subtitle")
    if sub.get("motion", "bounce") not in MOTION:
        _fail(f"subtitle.motion must be one of: {', '.join(MOTION)}")
    size = sub.get("size", 54)
    if isinstance(size, bool) or not isinstance(size, (int, float)) or not 28 <= size <= 240:
        _fail("subtitle.size must be a number, 28 to 240")
    toggle = cfg.get("toggle")
    if toggle:
        _keys(toggle, ("labels", "moves"), "toggle")
        moves = toggle.get("moves")
        if not isinstance(toggle.get("labels"), list) or len(toggle["labels"]) != 2 or not isinstance(moves, list) or not moves:
            _fail('toggle needs two labels and at least one move, such as\n'
                  '  "toggle": {"labels": ["OLD", "NEW"], "moves": [{"scene": "hook", "word": "new", "side": 2}]}')
        for m in moves:
            _keys(m, ("scene", "word", "nth", "side"), "toggle.moves")
            if m.get("side", 1) not in (1, 2):
                _fail("side in toggle.moves must be 1 (accent-1) or 2 (accent-2)")
    return {**cfg, "language": language, **{k: _section(cfg, k, language) for k in tools.KINDS}}
