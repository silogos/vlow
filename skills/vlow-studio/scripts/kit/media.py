"""SFX, music and visuals. Files saved in assets/sfx/ and assets/visual/ come first, whatever made them, and assets/music.* with "music": "file".
The rest comes from the chosen tools: results are kept in assets/gen/ and reused while the request stays the same."""
import hashlib
import json
import math
import re
import shutil
import subprocess
import wave

from . import tools
from .paths import BLENDER_KIT

AUDIO = (".wav", ".mp3", ".m4a")
STILL = (".png", ".jpg", ".jpeg", ".webp", ".svg")
VISUAL = (".mp4", ".webm") + STILL
MODEL = (".glb",)  # 3D drawn live by a scene


def _hash(*parts):
    return hashlib.sha256(json.dumps(parts, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:10]


def _tool_print(tool):
    """Free tools are rerun when their code changes. Paid tools are not, so nothing is charged again."""
    if tool["paid"] or tool["manual"]:
        return ""
    return _hash([[p.name, p.read_text(encoding="utf-8")] for p in sorted(tool["dir"].iterdir()) if p.suffix in (".py", ".json")])


def _source_print(path):
    """Content of the source file plus every script it imports, directly or through another: from the same folder, or from the kit in the vlow-blender skill."""
    seen = set()

    def read(file):
        seen.add(file)
        data = file.read_bytes()
        if file.suffix == ".py":
            for name in sorted(set(re.findall(rb"^\s*(?:from|import)\s+(\w+)", data, re.M))):
                other = next((f for f in (path.with_name(name.decode() + ".py"), BLENDER_KIT / f"{name.decode()}.py") if f.is_file()), None)
                data += read(other) if other and other not in seen else b""
        return data

    return hashlib.sha256(read(path)).hexdigest()


def own(project, path, endings):
    """A file saved by the user, an agent or any other tool: assets/sfx/pop + .wav, .mp3, ... -> path in the project, or None"""
    return next((path + e for e in endings if (project / (path + e)).is_file()), None)


def _ready(kind, name, file):
    return {"kind": kind, "name": name, "file": file, "ready": True, "tool": None}


def _item(project, kind, name, tool, options, ext, what):
    if tool["manual"]:  # nothing makes this one: it waits for a file at this path
        return {"kind": kind, "name": name, "tool": tool, "options": options, "file": f"assets/{kind}/{name}.{ext}", "ready": False, "what": what}
    options = {k: v for k, v in options.items() if k not in ("tool", "volume")}
    source = ""
    if options.get("source"):
        path = project / options["source"]
        if not path.is_file():
            raise tools.ToolError(f"video.json: {kind} \"{name}\" uses {options['source']}, which does not exist")
        source = _source_print(path)
    key = _hash(tool["name"], _tool_print(tool), options, source)
    file = f"assets/gen/{kind}-{name}-{tool['name']}-{key}.{ext}"
    return {"kind": kind, "name": name, "tool": tool, "options": options, "file": file, "ready": (project / file).exists(), "what": what}


def plan(project, cfg, sfx_names, visual_names, total, colors, visual_size, models=()):
    """All media this video needs. -> {(kind, name): item}"""
    items = {}
    sfx = cfg["sfx"]
    for name in sorted(set(sfx_names)) if sfx else ():
        if file := own(project, f"assets/sfx/{name}", AUDIO):
            items["sfx", name] = _ready("sfx", name, file)
            continue
        entry = dict(sfx["sounds"].get(name, {}))
        tool = tools.load("sfx", entry.get("tool", sfx["tool"]))
        entry.setdefault("prompt", name)
        items["sfx", name] = _item(project, "sfx", name, tool, entry, "wav", f"SFX \"{entry['prompt']}\"")

    music = cfg["music"]
    if music:
        tool = tools.load("music", music["tool"])
        if tool["manual"]:
            if file := own(project, "assets/music", AUDIO):
                items["music", "track"] = _ready("music", "track", file)
        else:  # rounded up to 10 seconds so small changes do not make new music
            seconds = max(10, math.ceil(total / 10) * 10)
            items["music", "track"] = _item(project, "music", "track", tool, {"seconds": seconds, **music}, "m4a", f"music, {seconds} seconds")

    visual = cfg["visual"]
    for name in dict.fromkeys([*visual["items"], *sorted(visual_names), *sorted(models)]) if visual else ():
        value = visual["items"].get(name)
        model = name in models or (value or {}).get("format") == "glb"
        if file := own(project, f"assets/visual/{name}", MODEL if model else VISUAL):
            items["visual", name] = _ready("visual", name, file)
            continue
        if value is None and not tools.load("visual", visual["tool"])["manual"]:
            continue  # a tool cannot make what video.json does not describe; assemble.py explains it
        value = value or {}
        entry = {"width": visual_size[0], "height": visual_size[1], "fps": 30, "seconds": 2, "format": "glb" if model else "mp4", **value}
        tool = tools.load("visual", entry.get("tool", visual["tool"]))
        if tool.get("theme"):  # this tool uses theme colours, so it is rerun when the theme changes
            entry["colors"] = colors
        items["visual", name] = _item(project, "visual", name, tool, entry, entry["format"], f"visual \"{name}\"")
    return items


def _done(item, dest):
    """Name the result and delete old versions of the same kind of file, so a png preview does not cost a finished mp4. Paid results are never deleted."""
    print(f"    -> {item['file']}")
    if not item["tool"]["paid"]:
        for old in dest.parent.glob(f"{item['kind']}-{item['name']}-{item['tool']['name']}-*"):
            if old != dest and old.suffix == dest.suffix and re.fullmatch(r"[0-9a-f]{10}", old.stem.rsplit("-", 1)[1]) and old.stem.rsplit("-", 1)[0] == dest.stem.rsplit("-", 1)[0]:
                old.unlink()


def make(project, items, yes=False):
    """Make what is missing. -> how many were made"""
    todo = [i for i in items.values() if not i["ready"] and not i["tool"]["manual"]]
    for i in todo:
        tools.require(i["tool"])
    tools.ask_paid([(i["tool"], i["what"]) for i in todo], yes)
    for i in todo:
        print(f"  {i['what']} with {i['tool']['name']}")
        dest = project / i["file"]
        dest.parent.mkdir(parents=True, exist_ok=True)
        raw = project / ".cache" / "media" / f"{dest.stem}.{i['tool'].get('ext', 'raw') if i['kind'] != 'visual' else dest.suffix[1:]}"
        raw.parent.mkdir(parents=True, exist_ok=True)
        kit = {"kit": str(BLENDER_KIT)} if i["kind"] == "visual" else {}
        answer = tools.run(i["tool"], {**i["options"], **kit, "name": i["name"], "out": str(raw)}, project)
        for note in answer.get("notes", []):
            print(f"    ! {note}")
        if i["kind"] == "visual":
            raw.replace(dest)
            _done(i, dest)
            continue
        if not shutil.which("ffmpeg"):
            raise tools.ToolError("FFmpeg is not installed (macOS: brew install ffmpeg)")
        tmp = dest.with_name("tmp-" + dest.name)
        codec = ["-c:a", "pcm_s16le"] if i["kind"] == "sfx" else ["-c:a", "aac", "-b:a", "192k"]
        r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw), "-ar", "48000", "-ac", "2", *codec, str(tmp)], capture_output=True, text=True)
        if r.returncode:  # the raw result stays in .cache so a paid result is not lost
            raise tools.ToolError(f"the file from {i['tool']['name']} cannot be read ({raw}):\n{r.stderr.strip()[-500:]}")
        tmp.replace(dest)
        raw.unlink()
        _done(i, dest)
    return len(todo)


def seconds(path):
    if path.suffix == ".wav":
        try:
            with wave.open(str(path)) as f:
                return round(f.getnframes() / f.getframerate(), 3)
        except (wave.Error, EOFError):  # such as 32-bit float, which many tools write; FFmpeg reads those
            pass
    if not shutil.which("ffprobe"):
        raise tools.ToolError(f"FFmpeg is needed to read {path.name} (macOS: brew install ffmpeg)")
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(path)], capture_output=True, text=True)
    try:
        return round(float(r.stdout), 3)
    except ValueError:
        raise tools.ToolError(f"{path.name} is not an audio file that can be read:\n{r.stderr.strip()[-300:]}")
