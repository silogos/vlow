"""Every file a video needs, with its path and size, so any agent, program or person can make it with any tool."""
from . import assemble, media, script, thumbnail, tools, voice

FPS = 30


def listing(project, name):
    """-> {project, video, files: [{kind, name, ready, save_as, or, tool, ...}], next: [commands to run once the files are there]}. `tool` is None when nothing in the studio makes the file."""
    r = assemble.read(project)
    cfg, files, run = r["cfg"], [], f"python3 studio.py {{}} {name}".format
    video = {"width": r["shape"]["width"], "height": r["shape"]["height"], "fps": FPS, "seconds": round(r["total"], 2), "language": cfg["language"], "timing": "voice" if r["voiced"] else "estimate"}

    manual = cfg["voice"] and tools.load("voice", cfg["voice"]["tool"])["manual"]
    for s in script.sentences(r["scenes"]) if cfg["voice"] else ():
        hit = voice.recording(project, s) if manual else None
        row = {"kind": "voice", "name": voice.record_name(s), "ready": bool(hit) if manual else r["voice_current"], "tool": None if manual else cfg["voice"]["tool"],
               "save_as": f"recordings/{hit.name if hit else voice.record_name(s) + '.wav'}", "text": " ".join(voice.spoken(s, cfg["voice"].get("pronounce", {})))}
        files.append({**row, "speaker": voice.speaker(s)} if voice.speaker(s) else row)

    for (kind, key), item in r["media"].items():
        tool = item["tool"] and not item["tool"]["manual"] and item["tool"]["name"]
        row = {"kind": kind, "name": key, "ready": item["ready"], "tool": tool or None}
        if kind == "music":
            row |= {"save_as": "assets/music.mp3", "seconds": video["seconds"]}
        elif kind == "sfx":
            row |= {"save_as": f"assets/sfx/{key}.wav"}
        else:
            asked = item.get("options", {})
            row |= {"save_as": f"assets/visual/{key}.{asked.get('format', 'mp4')}", "width": asked.get("width", r["kind"]["visual"][0]), "height": asked.get("height", r["kind"]["visual"][1]),
                    "fps": asked.get("fps", FPS), "seconds": round(max(r["pictures"].get(key, 0), 0 if key in r["pictures"] else asked.get("seconds", 2)), 2)}
            if item["file"].endswith(media.MODEL):  # drawn live: no pixels, and its animation may be shorter than the scene
                row = {k: v for k, v in row.items() if k not in ("width", "height", "fps", "seconds")} | {"save_as": f"assets/visual/{key}.glb", "model": True}
        if item.get("options", {}).get("prompt"):
            row["prompt"] = item["options"]["prompt"]
        if item["ready"]:  # where it is now; a tool's result sits in assets/gen/
            row |= {"file": item["file"]} if tool else {"save_as": item["file"]}
        files.append(row)
    if cfg["music"] and ("music", "track") not in r["media"]:
        files.append({"kind": "music", "name": "track", "ready": False, "optional": True, "tool": None, "save_as": "assets/music.mp3", "seconds": video["seconds"]})
    files += [{"kind": "asset", "name": f.rsplit("/", 1)[1], "ready": False, "tool": None, "save_as": f, "used_in": where} for where, f in r["lost"]]

    cover, (_, w, h, scale) = thumbnail.finished(project), thumbnail.shape(cfg, project)
    files.append({"kind": "thumbnail", "name": "thumbnail", "ready": bool(cover), "optional": True, "tool": None, "save_as": cover.name if cover else "thumbnail.png", "width": w * scale, "height": h * scale})

    for f in files:
        ending = "." + f["save_as"].rsplit(".", 1)[1]
        f["or"] = [e for e in {"voice": voice.AUDIO, "visual": () if f.get("model") else media.VISUAL, "asset": (), "thumbnail": thumbnail.ENDINGS}.get(f["kind"], media.AUDIO) if e != ending]
    for f in files:  # here a file of your own counts only once the setting says so
        if f["tool"] and f["kind"] in ("voice", "music"):
            f["switch"] = run("config") + f" {f['kind']}={tools.MANUAL[f['kind']]}"
    spoken = [f for f in files if f["kind"] == "voice"]
    made = project / "data" / "voice.json"  # a recording saved after the last `voice` run is not in the video yet
    fresh = manual and made.exists() and any(p.stat().st_mtime > made.stat().st_mtime for p in (voice.recording(project, s) for s in script.sentences(r["scenes"])) if p)
    steps = [run("voice")] if spoken and (not r["voice_current"] or fresh) else []
    steps += [run("media")] * any(f["tool"] and not f["ready"] for f in files if f["kind"] != "voice")
    return {"project": name, "video": video, "files": files, "next": steps or [run("build")]}


def show(data):
    v = data["video"]
    print(f"{data['project']}: {v['width']}x{v['height']}, {v['fps']} fps, {v['seconds']:g} seconds, language {v['language']}, times from the {v['timing']}\n")
    for f in data["files"]:
        size = " ".join(([f"{f['width']}x{f['height']}"] if "width" in f else []) + ([f"at least {f['seconds']:g}s"] if "seconds" in f else []) + ["3D model"] * f.get("model", False))
        state = f"{'made' if f['ready'] else 'waits'}, {f['tool']}" if f["tool"] else "ready" if f["ready"] else "optional" if f.get("optional") else "MISSING"
        print(f"  {f['kind']:<9} {state:<16} {f.get('file', f['save_as'])}" + "".join(f"  {x}" for x in (size, f"{f.get('speaker', '')}\"{f['text']}\"" if "text" in f else "", f"used in {f['used_in']}" if "used_in" in f else "") if x))
    waiting = {f["tool"] for f in data["files"] if f["tool"]}
    switch = [f["switch"] for f in {f["kind"]: f for f in data["files"] if "switch" in f}.values()]
    lack = any(not f["ready"] and not f["tool"] and not f.get("optional") for f in data["files"])
    print(("\n  Make the MISSING files with any tool and save them at these paths." if lack else "\n  No file is missing.")
          + (f" Files marked with a tool ({', '.join(sorted(waiting))}) are made by the studio;\n  a file of your own at the same path is used instead"
             + (f", for these after: {', '.join(switch)}" if switch else "") + "." if waiting else ""))
    if lack:
        print("  Other endings work too, such as " + ", ".join(f"{', '.join(f['or'][:4])} for {k}" for k, f in {f["kind"]: f for f in data["files"] if f["or"]}.items()) + ".")
    print("  Then: " + ", then ".join(data["next"]))
