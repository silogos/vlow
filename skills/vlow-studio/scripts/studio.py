#!/usr/bin/env python3
"""studio.py - from a text script to a video. Without a command it shows how to start.

  python3 studio.py new <name> [key=value ...]     create a project, such as: new cache type=promo theme=newspaper voice=say
  python3 studio.py new <name> template=<template> [look=<look>]   start from a finished small video, such as: new nap template=stick-man look=crayon
  python3 studio.py copy <project> <name> [key=value ...]   copy a project
  python3 studio.py series              the series there are. A series keeps characters, place and voices the same in every episode
  python3 studio.py series <name> from=<project> [file ...]   start a series from an episode, or bring its files into the series
  python3 studio.py series <name> to=<project> [file ...]     bring the shared files into an episode that already exists
  python3 studio.py series <name>       its shared files and episodes. New episode: new <name> series=<series>
  python3 studio.py build <project>     assemble the video from script.txt and scenes/
  python3 studio.py voice <project>     make the voice for changed sentences, then rebuild
  python3 studio.py media <project>     make missing SFX, music and visuals, then rebuild
  python3 studio.py needs <project>     list every voice, SFX, music and visual file with its path and size, to make with any tool
  python3 studio.py words <project>     list the words and their times
  python3 studio.py viewer <project>    print the script as a viewer gets it, with questions for a fresh reader
  python3 studio.py check <project>     build, then check with HyperFrames
  python3 studio.py snap <project> 1,4  take images at those seconds
  python3 studio.py preview <project>   open Studio and close it for your other videos (add --keep to leave those open, --stop to close this one)
  python3 studio.py render <project>    make an MP4
  python3 studio.py thumbnail <project> draw thumbnail.html as thumbnail.png, in the video's theme and size
  python3 studio.py posting <project>   prepare upload/: the subtitle file, and a check of the titles and captions in post.md. Uploads nothing
  python3 studio.py results @name       read the public videos and views of a YouTube channel (or a link, TikTok too), then say what is normal, what were hits and what to make next
  python3 studio.py results             the same from videos/results.csv, without the internet. "results update" reads the known channels again

  python3 studio.py config <project>    show settings: language, format, theme, voice, SFX, music, visual
  python3 studio.py config <project> theme=newspaper voice=say language=id music.volume=0.1   change settings
  python3 studio.py config defaults ...   change the defaults for new projects

  python3 studio.py config <project> look=crayon   another look for a project made from a template with characters

  python3 studio.py templates           finished small videos to start from, and the looks characters can have
  python3 studio.py types               available video types
  python3 studio.py formats             available video sizes
  python3 studio.py tools               available tools and which are ready
  python3 studio.py themes              available themes
  python3 studio.py agents              install skill pointers for Claude Code, Codex, Gemini CLI, Cursor, Copilot and OpenCode
  python3 studio.py theme <name> [--theme paper] [format=landscape colors.accent-2=#1D4ED8 ...]   create or change a theme

<project> = a name in videos/, a name in examples/, or the path of its folder.
voice and media stop before using a paid service, unless given --yes. needs, words, tools and results can print --json.
"""
import argparse
import difflib
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
from pathlib import Path

if sys.version_info < (3, 10):
    newer = next((p for p in map(shutil.which, ["python3.%d" % n for n in range(19, 9, -1)] + ["/opt/homebrew/bin/python3", "/usr/local/bin/python3"]) if p and p != sys.executable), None)
    sys.exit("VLOW needs Python 3.10 or newer. This is %d.%d (%s)." % (*sys.version_info[:2], sys.executable) + ("\n  Use this one instead: " + newer + " studio.py ..." if newer else ""))

from kit import agents, channel, tools, formats, kinds, needs, programs, settings, paths, media, script, assemble, posting, results, series, templates, thumbnail, viewer, voice, themes, timing

ROOT = paths.WORK
HYPERFRAMES = "hyperframes@0.10.46"
COMMANDS = ("new", "copy", "series", "build", "voice", "media", "needs", "words", "viewer", "check", "snap", "preview", "render", "thumbnail", "posting", "results", "config", "templates", "types", "formats", "tools", "themes", "theme", "agents")
START = """VLOW: from a text script to a video.

  1. python3 studio.py new my-video type=explainer     create it. Types: {types}
  2. write your text in videos/my-video/script.txt
  3. python3 studio.py preview my-video                watch it, before there is a voice
  4. python3 studio.py voice my-video                  make the voice
  5. python3 studio.py render my-video                 make the MP4

Or open this folder in your AI agent and say: "Make a 30 second explainer about coffee."
{projects}
Tools that are ready on this computer: python3 studio.py tools
Use any other tool for the voice, sounds or pictures: python3 studio.py needs my-video
Every command: python3 studio.py --help"""


def projects():
    return sorted(p.parent.name for p in (ROOT / "videos").glob("*/video.json"))


def closest(word, choices):
    near = difflib.get_close_matches(word, choices, 1, 0.6)
    return f" Did you mean \"{near[0]}\"?" if near else ""


def start():
    print(START.format(types=", ".join(kinds.names()), projects=f"\nYour videos: {', '.join(projects())}\n" if projects() else ""))


def project(name):
    for p in (Path(name), ROOT / "videos" / name, ROOT / "examples" / name):
        if (p / "script.txt").exists() and (p / "video.json").exists():
            return p.resolve()
    if (ROOT / "videos" / name).is_dir():
        lost = [f for f in ("script.txt", "video.json") if not (ROOT / "videos" / name / f).exists()]
        sys.exit(f"videos/{name} is there, but without {' and '.join(lost)}. A project needs both.")
    known = projects() + sorted(p.parent.name for p in (ROOT / "examples").glob("*/video.json"))
    sys.exit(f"Project \"{name}\" not found.{closest(name, known)}\n  Projects: {', '.join(known) or 'none yet'}\n  Create it with: python3 studio.py new {name}")


def check_name(name):
    if not re.fullmatch(r"[a-z0-9][a-z0-9-]*", name or ""):
        sys.exit("Names may only use lowercase letters, digits and hyphens.")
    if name == "series":
        sys.exit("videos/series/ is the folder for what episodes share. Choose another name.")


def new(name, theme, values):
    check_name(name)
    show, ready, wanted = (next((v.partition("=")[2] for v in values if v.startswith(k)), None) for k in ("series=", "template=", "look="))
    values = [v for v in values if not v.startswith(("template=", "look="))]
    if ready:
        return new_from_template(name, templates.load(ready), wanted, theme, values, show)
    if wanted:
        sys.exit(f"look= goes with a template, such as: new {name} template=stick-man look={wanted}")
    shared = series.load(show) if show else {}
    dest = ROOT / "videos" / name
    if dest.exists():
        sys.exit(f"videos/{name} already exists.")
    base = json.loads(paths.DEFAULTS.read_text(encoding="utf-8"))
    shared = settings.edit(shared, [v for v in values if v.startswith("type=")])  # another type for one episode drops the settings only the old type has
    kind = kinds.load({**base, **shared}.get("type", kinds.DEFAULT))
    start = kind["dir"] / "starter"
    own = json.loads((start / "video.json").read_text(encoding="utf-8"))
    cfg = {"type": kind["name"], **shared, **{k: v for k, v in own.items() if k in series.EPISODE}} if show else {**base, "type": kind["name"], **own}
    cfg = settings.edit({**cfg, "type": kind["name"]},
                      [f"theme={theme}"] * bool(theme) + [v for v in values if not v.startswith("type=")])
    verify(cfg, series.HOME / show if show else start)
    shutil.copytree(start, dest)
    if show:
        series.fill(show, dest)
    shutil.copy(paths.KIT / "hyperframes.json", dest / "hyperframes.json")
    write(dest / "video.json", cfg)
    write(dest / "meta.json", {"id": name, "name": name})
    engine = settings.check(cfg)["voice"]
    with_tool = f" (made by {engine['tool']}; for any other voice engine first: python3 studio.py config {name} voice=recordings)" if engine and engine["tool"] != "recordings" else ""
    if show:
        print(f"Episode of {show}, with {len(series.files(show))} shared files. Read videos/series/{show}/{series.NOTES} first: who is in it, how they talk and what happened before.")
        if series.empty(show):
            print(f"  Note: nobody has filled in {series.NOTES} yet. Do that before writing this episode, or the characters will drift.")
    print(f"Project created: videos/{name} ({kind['name']}, language {cfg.get('language', script.LANGUAGE)})\n  1. Write the script in videos/{name}/script.txt (replace the example in it)"
          f"\n  2. Watch it:       python3 studio.py preview {name}\n  3. Make the voice: python3 studio.py voice {name}{with_tool}\n  Files to make:     python3 studio.py needs {name}\n  Settings:          python3 studio.py config {name}, such as \"title=My video\"")


def new_from_template(name, source, wanted, theme, values, show):
    if show or any(v.startswith("type=") for v in values):
        sys.exit("A template brings its own type and characters, so leave out " + ("series=" if show else "type=") + ".")
    dest = ROOT / "videos" / name
    if dest.exists():
        sys.exit(f"videos/{name} already exists.")
    base, own = (json.loads(f.read_text(encoding="utf-8")) for f in (paths.DEFAULTS, source["dir"] / "video.json"))
    cfg, chosen = {**base, **own}, theme or next((v for v in values if v.startswith("theme=")), None)
    if (source["dir"] / "theme.json").exists():
        cfg.pop("theme", None)
    clothes = templates.look(wanted) if wanted else None
    if clothes and not source["look"]:
        sys.exit(f"The template {source['name']} has no characters, so it takes a theme instead of a look.")
    if clothes:
        templates.fits(source["dir"], clothes)
    cfg = settings.edit(cfg, [f"theme={theme}"] * bool(theme) + values)
    verify(cfg, source["dir"])
    templates.start(source, dest)
    if clothes:
        cfg = settings.edit(cfg, templates.wear(dest, clothes, cfg, not chosen))
        if cfg.get("theme"):
            (dest / "theme.json").unlink(missing_ok=True)
    shutil.copy(paths.KIT / "hyperframes.json", dest / "hyperframes.json")
    write(dest / "video.json", cfg)
    write(dest / "meta.json", {"id": name, "name": name})
    dressed = f" in the look {clothes['look']}" if clothes else ""
    print(f"Project created: videos/{name}, from the template {source['name']}{dressed}\n  It is a finished small video. Look at it first: python3 studio.py preview {name}"
          f"\n  Then make it yours: script.txt, then the scenes one by one. What to change: skills/vlow-templates/SKILL.md")


def copy(p, name, values, replace=False):
    """Copy a project. Finished voice and media come along, so nothing is made or charged again."""
    check_name(name)
    dest = ROOT / "videos" / name
    if dest.exists() and not replace:
        sys.exit(f"videos/{name} already exists. To refresh it from {p.name}, add --replace (the copy keeps its settings).")
    if dest.resolve() == p.resolve():
        sys.exit("The copy cannot be the same project.")
    cfg = settings.edit(json.loads(((dest if dest.exists() else p) / "video.json").read_text(encoding="utf-8")), values)
    verify(cfg, p)
    if dest.exists():
        old = ROOT / "videos" / ".old" / f"{name}-{time.strftime('%Y%m%d-%H%M%S')}"
        old.parent.mkdir(exist_ok=True)
        dest.rename(old)
        print(f"The old version moved to videos/.old/{old.name}.")
    shutil.copytree(p, dest, ignore=shutil.ignore_patterns(".hyperframes", ".thumbnails", ".waveform-cache", ".transcode-cache", "compositions", "index.html", "renders"))
    write(dest / "video.json", cfg)
    write(dest / "meta.json", {"id": name, "name": name})
    print(f"Copied to videos/{name}. If {p.name} changes again, repeat with --replace.")
    build(dest)


def list_series():
    for n in series.names():
        print(f"  {n:<14} {series.load(n).get('type', kinds.DEFAULT)}, {len(series.files(n))} shared files, episodes: {', '.join(p.name for p in series.episodes(n)) or 'none'}")
    if not series.names():
        print("  No series yet. Start one from a finished episode: python3 studio.py series <name> from=<project>")


def show_series(name, values):
    """Start or extend a series with from=<project> and files, update an episode with to=<project>, or show what it shares and which episodes differ."""
    check_name(name)
    wrong = next((v for v in values if "=" in v and not v.startswith(("from=", "to="))), None)
    if wrong:
        sys.exit(f"\"{wrong}\" is not known here. To change the settings of a series, edit videos/series/{name}/video.json.")
    source, target = (next((project(v.partition("=")[2]) for v in values if v.startswith(k)), None) for k in ("from=", "to="))
    chosen = [v for v in values if "=" not in v]
    if source and target:
        sys.exit("Use from= to bring files of an episode into the series, or to= for the other way round, not both.")
    if any(p and p.parent != ROOT / "videos" for p in (source, target)):
        sys.exit("Episodes are projects in videos/.")
    if target:
        series.load(name)
        done, old = series.update(name, target, chosen)
        for f, state in done.items():
            print(f"  {state:<8} {f}")
        if old:
            print(f"  The versions before are kept in {paths.short(old)}. Clips made from a changed file will be made again: look with python3 studio.py needs {target.name}")
        return
    if chosen and not source:
        sys.exit(f"From which episode? python3 studio.py series {name} from=<project> {' '.join(chosen)}")
    if source:
        created, done, old = series.share(name, source, chosen)
        if created:
            print(f"Series created: videos/series/{name}/, with the settings of {source.name}.\n  Fill in {series.NOTES}: who is in it, how they talk, the place, and what happened. Everything in it is for the next episode.")
        for f, state in done.items():
            print(f"  {state:<8} {f}")
        if old:
            print(f"  The versions before are kept in {paths.short(old)}. Episodes keep their own copy, so nothing in them changed.")
        for f, need in series.missing(name, source):
            print(f"  Note: {f} needs {need}, which is not shared yet.")
        if not chosen:
            found = series.candidates(source)
            print("  Files that may belong to the whole series. Choose the ones every episode needs and add them to this command:" if found else "  No files that are clearly shared. Name them yourself, such as assets/logo.svg.")
            for f, why in found:
                print(f"    {f:<34} {why}")
        return
    cfg = series.load(name)
    print(f"  {name}: {cfg.get('type', kinds.DEFAULT)}, theme {cfg.get('theme', 'its own')}. Notes: videos/series/{name}/{series.NOTES}{' (not filled in yet)' if series.empty(name) else ''}\n  shared: {', '.join(series.files(name)) or 'only the settings'}")
    for p in series.episodes(name):
        states = series.compare(name, p)
        odd = [f"{f} is {s}" for f, s in states.items() if s != "same"]
        print(f"  {p.name:<20} {'; '.join(odd) or 'has the shared files as they are'}")


def write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def verify(cfg, p):
    """Check every choice before saving. -> (full settings, theme, format)"""
    full = settings.check(cfg)
    theme = themes.load(p, cfg)
    return full, theme, formats.load(formats.chosen(cfg, theme), kinds.load(cfg.get("type", kinds.DEFAULT)))


def config(p, values, name):
    """Show a project's settings, or change them with key=value. Nothing is saved if one value is wrong."""
    path = p / "video.json" if p.is_dir() else p
    wanted = next((v.partition("=")[2] for v in values if v.startswith("look=")), None)
    values = [v for v in values if not v.startswith("look=")]
    old = json.loads(path.read_text(encoding="utf-8"))
    if wanted and p.is_dir():
        clothes = templates.look(wanted)
        values = templates.wear(p, clothes, old, not any(v.startswith("theme=") for v in values)) + values
        print(f"  changed look: {clothes['look']}, with its colours. For other colours: theme=<theme>")
    cfg = settings.edit(old, values)
    full, theme, shape = verify(cfg, p)
    if cfg != old:
        write(path, cfg)
        for k in {**old, **cfg}:
            if old.get(k) != cfg.get(k):
                print(f"  changed {k}: {json.dumps(old.get(k), ensure_ascii=False)} -> {json.dumps(cfg.get(k), ensure_ascii=False)}")
    if old.get("type") != cfg.get("type") and p.is_dir():
        print("  Note: the scenes and script were made for the previous type and need adapting.")
    if old.get("theme") != cfg.get("theme") and cfg.get("format") and formats.size(theme.get("format", formats.DEFAULT))["name"] != cfg["format"]:
        print(f"  Note: the theme's size ({theme.get('format', formats.DEFAULT)}) is not used because \"format\" is set. To follow the theme: format=null")
    if old.get("language") != cfg.get("language") and isinstance(cfg.get("voice"), dict) and cfg["voice"].get("name"):
        print(f"  Note: the voice is still {cfg['voice']['name']}. For the standard voice of the new language: voice.name=null")
    now = cfg.get("type", kinds.DEFAULT)
    print(f"  type    {now}  choices: {', '.join(kinds.names())}\n  title   {cfg.get('title', '')}\n  language {full['language']}\n  format  {shape['name']} ({shape['width']}x{shape['height']}), {'this video only' if cfg.get('format') else 'from the theme'}  choices: {', '.join(formats.names())}, or a custom size such as 1200x1500")
    print(f"  theme   {theme['name']}  choices: {', '.join(themes.names())}")
    for k in kinds.load(now)["keys"]:
        print(f"  {k:<7} {json.dumps(cfg[k], ensure_ascii=False) if k in cfg else '-'}")
    sub = cfg.get("subtitle", {})
    print(f"  subtitle motion {sub.get('motion', 'bounce')}, size {sub.get('size', shape['subtitle']['size'])}  motion choices: {', '.join(settings.MOTION)}\n  ending  {cfg.get('ending', script.TAIL):g} seconds after the last word")
    for kind in tools.KINDS:
        now = full[kind]
        if not now:
            print(f"  {kind:<7} off")
        else:
            tool = tools.load(kind, now["tool"])
            lack, rest = tools.missing(tool), {k: v for k, v in now.items() if k != "tool" and v not in ({}, "")}
            print(f"  {kind:<7} {now['tool']} ({'not ready: ' + ', '.join(lack) if lack else 'ready'}{', paid' if tool['paid'] else ''})"
                  + (f" {json.dumps(rest, ensure_ascii=False)}" if rest else ""))
            if tool.get("options"):
                print(f"{'':10}options: {', '.join(tool['options'])}")
        print(f"{'':10}choices: {', '.join(tools.names(kind))}, false")
    if cfg != old and name != "defaults":
        changed = [k for k in ("voice", "sfx", "music", "visual") if old.get(k) != cfg.get(k) and full[k]]
        spoken = "voice" in changed or full["voice"] and old.get("language") != cfg.get("language")
        steps = ["voice"] * bool(spoken) + ["media"] * any(k != "voice" for k in changed)
        print("  Continue with: " + ", then ".join(f"python3 studio.py {s} {name}" for s in steps or ["build"]))


def edit_theme(name, base, values):
    """Create a theme from a copy of another, or change an existing one with key=value."""
    check_name(name)
    exists = name in themes.names()
    if exists and (base or not values):
        sys.exit(f"Theme \"{name}\" already exists. To change it: python3 studio.py theme {name} colors.accent-2=#1D4ED8")
    base = name if exists else base or "dark-tech"
    data = json.loads((themes.ROOT / f"{base}.json").read_text(encoding="utf-8")) if base in themes.names() else themes.load(ROOT, {"theme": base})
    if not exists:
        data["about"] = f"Made from {base}."
    data = settings.edit(data, values)
    themes.validate(data, name)
    write(themes.ROOT / f"{name}.json", data)
    touched = {v.partition("=")[0].removeprefix("colors.") for v in values}
    for accent in ("accent-1", "accent-2"):
        left = [c for c in (f"{accent}-text", f"{accent}-background", f"on-{accent}") if c not in touched]
        if accent in touched and left:
            print("  Note: the colour " + accent + " changed, but these did not: " + ", ".join(f"{c} ({data['colors'][c]})" for c in left))
    print(f"Theme {'changed' if exists else 'created'}: {paths.short(themes.ROOT)}/{name}.json\n  Use it with: python3 studio.py config <project> theme={name}")


def list_templates():
    known = [templates.load(n) for n in templates.names()]
    for group, title in templates.GROUPS.items():
        print(f"{title}")
        for t in (t for t in known if t["group"] == group):
            print(f"  {t['name']:<18} {t['about']}" + (f"  look: {t['look']}" if t["look"] else "") + f"\n{'':21}for: {t['for']}")
    print(f"Start with: python3 studio.py new <name> template=<template>\nEvery template with a look can wear another: add look=<look>. Looks: {', '.join(sorted(templates.looks()))}")


def list_kinds():
    for n in kinds.names():
        k = kinds.load(n)
        print(f"  {n:<12} {k['about']}\n{'':15}format: {', '.join(k['layout'])}" + (f"  own settings: {', '.join(k['keys'])}" if k["keys"] else ""))


def list_formats():
    bad, default = 0, formats.DEFAULT
    for n in formats.names():
        try:
            f = formats.size(n)
            print(f"  {n:<16} {f['width']}x{f['height']}  {f.get('about', '')}{' (default)' if n == default else ''}")
        except formats.FormatError as e:
            print(f"  {n:<16} NEEDS FIXING: {e}")
            bad = 1
    print("  Custom sizes work too, such as 1200x1500. Write them in the theme: python3 studio.py theme <theme> format=landscape")
    return bad


def list_themes():
    bad = 0
    for n in themes.names():
        data = json.loads((themes.ROOT / f"{n}.json").read_text(encoding="utf-8"))
        try:
            themes.validate(data, n)
            print(f"  {n:<16} {data.get('format', formats.DEFAULT):<10} {data.get('about', '')}")
        except themes.ThemeError as e:
            print(f"  {n:<16} NEEDS FIXING: {e}")
            bad = 1
    return bad


def list_tools(as_json):
    rows = []
    for kind in tools.KINDS:
        for n in tools.names(kind):
            t = tools.load(kind, n)
            rows.append({"kind": kind, "name": n, "ready": not tools.missing(t), "missing": tools.missing(t), "paid": t["paid"],
                         "online": t["online"], "dir": paths.short(t["dir"]), "about": t.get("about", ""), "options": t.get("options", {}), "setup": t.get("setup", "")})
    if as_json:
        return print(json.dumps(rows, indent=2, ensure_ascii=False))
    wrong = programs.node()
    print("base\n  " + (wrong or f"Node.js {'.'.join(map(str, programs.version()))} ready: {shutil.which('node')}"))
    print("  " + (f"FFmpeg ready: {shutil.which('ffmpeg')}" if shutil.which("ffmpeg") else "FFmpeg was not found, on PATH or in the usual folders. Installed somewhere else? Add its folder to PATH."))
    for kind in tools.KINDS:
        print(kind)
        for r in (x for x in rows if x["kind"] == kind):
            state = "ready" if r["ready"] else "not ready: " + ", ".join(r["missing"])
            tags = ["paid"] * r["paid"] + [f"online ({r['online']})"] * bool(r["online"])
            print(f"  {r['name']:<12} {state}{' | ' + ', '.join(tags) if tags else ''}\n{'':15}{r['about']}")
        better = next((r for r in rows if kind == "voice" and r["name"] == "edge" and not r["ready"]), None)
        if better:
            print(f"  For a video to publish, suggest edge: natural and free. Ask the user, then: {better['setup']}")


def install_agents():
    if paths.SKILLS != ROOT / "skills":
        sys.exit(f"These skills already live in {paths.short(paths.SKILLS)}, so no pointers are needed.")
    changed, skipped, locked = agents.install(everywhere=True)
    for folder, who in agents.FOLDERS.items():
        print(f"  {folder:<16} {who}")
    print(f"  {len(agents.skills())} skills, {len(changed)} pointers changed. Other agents read AGENTS.md.")
    for s in skipped:
        print(f"  Skipped: {s} already exists and was not made by this studio.")
    if locked:
        sys.exit(f"  Not allowed to write: {', '.join(locked)}. Run this command once outside the sandbox: python3 studio.py agents")


def build(p, force_script=False, light=False):
    r = assemble.build(p, force_script, light)
    for s in r["scenes"]:
        print(f"  {s['start']:6.2f}s  {s['id']:<14} {s['dur']:.2f}s")
    print(f"  {r['kind']['name']}, {r['total']:.1f} seconds, timing from {'the voice' if r['voiced'] else 'the script estimate'}, theme {r['theme']['name']}, {r['shape']['name']} {r['shape']['width']}x{r['shape']['height']}"
          + "".join(f", {x}" for x in r["parts"]))
    for f in r["made"]:
        print(f"  New scene skeleton: {f}")
    for n in r["notes"]:
        print(f"  Note: {n}")
    if light:
        print("  Light preview: 3D is drawn smaller, without motion blur. Not for the final video: render with studio.py render, not with the button in Studio." if any(s["libs"] for s in r["scenes"]) else "  Note: --light changes nothing here, because this video has no 3D scene.")
    return r["total"]


def make_voice(p, yes):
    full = settings.load(p)
    cfg = full["voice"]
    if not cfg:
        sys.exit("The voice is turned off in video.json (\"voice\": false).")
    made, cached, total, again = voice.make(p, script.parse(p / "script.txt"), cfg, full["language"], yes)
    print(f"  {made} sentences made, {cached} from cache, {total:.1f} seconds")
    if cfg.get("tool") == "say":
        print("  Note: say is a test voice, plain and not licensed for published videos. Suggest edge to the user, natural and free: python3 studio.py config " + p.name + " voice=edge")
    if again:
        print("  Listen to these again, and make them again if you hear it too:\n" + "\n".join(f"    {x}" for x in again))
    build(p)


def make_media(p, yes):
    items = assemble.read(p)["media"]
    print(f"  {media.make(p, items, yes)} made, {sum(i['ready'] for i in items.values())} already there")
    build(p)


def words(p, as_json):
    cfg = settings.load(p)
    scenes, total, _, voiced, _ = timing.load(p, cfg["voice"] is False, cfg.get("ending", script.TAIL), cfg["language"])
    if as_json:
        return print(json.dumps({"seconds": total, "timing": "voice" if voiced else "estimate", "scenes": [{"id": s["id"], "start": s["start"], "seconds": s["dur"],
                                 "words": [[w["w"], w["t0"], w["t1"]] for w in s["words"]]} for s in scenes]}, ensure_ascii=False))
    for s in scenes:
        print(f"# {s['id']}  (start {s['start']:.2f}s, length {s['dur']:.2f}s)")
        print("  " + "  ".join(f"{w['w']}@{w['t0']:.2f}" for w in s["words"]))


def show_viewer(p):
    text, notes = viewer.prompt(p)
    print(text)
    if notes:
        print("\n---\nNot for the reader:\n" + "\n".join(f"- {n}" for n in notes))


def hyperframes(p, *args, force_script=False, light=False, log=None):
    wrong = programs.node()
    if wrong:
        sys.exit(wrong)
    if "--stop" not in args:
        total = build(p, force_script, light)
        late = [t for t in args[2].split(",") if args[0] == "snapshot" and re.fullmatch(r"[\d.]+", t) and float(t) >= total] if len(args) > 2 else []
        if late:
            print(f"  Note: second {', '.join(late)} is past the end of the video ({total:.1f} seconds), so that image is not part of it.")
    sys.stdout.flush()  # otherwise the build summary lands after the output of HyperFrames when piped
    command = [shutil.which("npx"), "--yes", HYPERFRAMES, *args]
    return subprocess.run(command, cwd=p).returncode if log is None else brief(command, p, log)


def brief(command, p, log):
    """Run a command that prints a lot. The whole output goes to the file `log`; shown are each quarter done, warnings once, and the result."""
    log.parent.mkdir(parents=True, exist_ok=True)
    print(f"  Working. The full log: {paths.short(log)}", flush=True)
    seen, last, quarter, result = set(), [], 0, False
    with log.open("w", encoding="utf-8") as out, subprocess.Popen(command, cwd=p, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8", errors="replace") as run:
        for line in run.stdout:  # a progress bar ends its lines with \r, which counts as a new line here
            out.write(line)
            out.flush()
            text = re.sub(r"\x1b\[[0-9;?]*[A-Za-z]", "", line).strip()
            if not text:
                continue
            last = [*last, text][-30:]
            done = re.search(r"(?<![\d.])(\d{1,3})(?:\.\d+)?%", text)
            result = result or text.startswith("◇")  # HyperFrames marks the finished file with it
            if result or (re.search(r"warn|error|fail|missing|⚠|✗", text, re.I) and text not in seen):
                seen.add(text)
                print(f"  {text}", flush=True)
            elif done and quarter < int(done[1]) // 25 <= 4:
                quarter = int(done[1]) // 25
                print(f"  {quarter * 25}%", flush=True)
    if run.returncode:
        print("  It failed. The last lines:\n" + "\n".join(f"    {x}" for x in last))
    return run.returncode


def preview(p, keep=False, force_script=False, light=False):
    code = hyperframes(p, "preview", "--background", force_script=force_script, light=light)
    if code == 0 and not keep:  # only once the new one runs, so a failed start leaves the others open
        close_others(p)
    return code


def close_others(p):
    """Stop the Studio of every other project in videos/ and examples/. Servers of any other folder are left alone."""
    r = subprocess.run([shutil.which("npx"), "--yes", HYPERFRAMES, "preview", "--list", "--json"], cwd=p, capture_output=True, text=True, encoding="utf-8", errors="replace")
    try:
        sessions = json.loads(r.stdout)["result"]["sessions"]
    except (ValueError, KeyError, TypeError):
        return print("  Note: could not list the other Studio servers, so they were left open.")
    for s in sessions:
        folder, pid = Path(s["projectDir"]).resolve(), s.get("pid")
        if not pid or folder == p.resolve() or not any(folder.is_relative_to((ROOT / d).resolve()) for d in ("videos", "examples")):
            continue
        try:
            os.kill(pid, signal.SIGTERM)  # not preview --stop: that cannot find a project whose folder was renamed or removed
            print(f"  Closed the Studio of {folder.name} (port {s['port']}). To keep several open: --keep")
        except ProcessLookupError:
            pass
        except OSError as e:
            print(f"  Note: could not close the Studio of {folder.name} (port {s['port']}): {e}")


def prepare_posting(p):
    r = posting.prepare(p)
    print(f"  {paths.short(r['srt'])}  {r['count']} subtitles, times from the {'voice' if r['voiced'] else 'estimate'}")
    print(f"  {paths.short(r['post'])}" + ("  new, still empty. Fill it in (skill vlow-posting), then run this again." if r["new"] else ""))
    if not r["new"]:
        print("".join(f"    {x}\n" for x in r["lines"]) + "".join(f"  Fix: {x}\n" for x in r["fix"]) + "".join(f"  Note: {x}\n" for x in r["notes"]), end="")
    if not r["voiced"]:
        print("  Note: the subtitle times are a guess from the text. Run this again once the voice is final, before uploading.")
    return 1 if r["fix"] and not r["new"] else 0


def show_results(name, values, as_json):
    known = channel.parse(name) if name else None
    if known or name == "update":  # results @name [file.csv], results update [file.csv]
        file = Path(values[0]).expanduser().resolve() if values else results.FILE
        done, notes = results.update([known] if known else [], file)
        for who, added, updated in done:
            print(f"  {who}: {added} new, {updated} updated in {paths.short(file)}", file=sys.stderr)
        for n in notes:
            print(f"  Note: {n}", file=sys.stderr)
    else:
        file = Path(name).expanduser().resolve() if name else results.FILE
    if not file.exists():
        if name and (name.startswith("@") or "youtube." in name or "tiktok." in name): sys.exit(f"\"{name}\" is not a channel. Use @name, or a link such as youtube.com/@name or tiktok.com/@name")
        if name: sys.exit(f"There is no file {name}")
        results.create()
        return print(f"  New: {paths.short(file)}, still empty. Read a channel with \"results @name\", or add one row per uploaded video (skill vlow-results), then run this again.")
    data = results.report(file)
    if not data["places"] and not data["fix"]:
        return print(f"  {paths.short(file)} has no videos yet. Add one row per uploaded video (skill vlow-results).")
    print(json.dumps(data, indent=2, ensure_ascii=False, default=str)) if as_json else results.show(data)
    return 1 if data["fix"] else 0


def make_thumbnail(p):
    wrong = programs.node()
    if wrong:
        sys.exit(wrong)
    r = thumbnail.draw(p, lambda *args: subprocess.run([shutil.which("npx"), "--yes", HYPERFRAMES, "snapshot", *args], cwd=p, capture_output=True, text=True, encoding="utf-8", errors="replace"))
    if r["new"]:
        print("  New skeleton: thumbnail.html. Give it a picture and fewer words, then run this again.")
    print(f"  {paths.short(r['file'])}  {r['width']}x{r['height']}, {r['file'].stat().st_size / 1e6:.1f} MB")
    if r["check"]:
        print(f"  {paths.short(r['check'])}  look at this one. {'Everything important must be inside the red box' if r['height'] > r['width'] * 1.25 else 'Nothing important may be in the red corner'}, and the small copy must be readable")
    if r["previous"]:
        print(f"  The one before is kept as {paths.short(r['previous'])}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=COMMANDS, metavar="command", help=", ".join(COMMANDS))
    ap.add_argument("project", nargs="?")
    ap.add_argument("values", nargs="*", help="for snap: seconds, such as 1,4,8.5. For new, config and theme: key=value. For series: from=<project> and files")
    ap.add_argument("--theme", help="for new: the project's theme. For theme: the theme to copy")
    ap.add_argument("--replace", action="store_true", help="for copy: refresh an existing copy")
    ap.add_argument("--yes", action="store_true", help="for voice and media: agree to use paid services")
    ap.add_argument("--json", action="store_true", help="for tools, needs, words and results: JSON output")
    ap.add_argument("--estimate", action="store_true", help="ignore the voice, use timing estimated from the text")
    ap.add_argument("--stop", action="store_true", help="for preview: close Studio")
    ap.add_argument("--keep", action="store_true", help="for preview: leave the Studio of other videos open")
    ap.add_argument("--light", action="store_true", help="for preview and build: 3D scenes play smoother in Studio, at lower quality")
    ap.add_argument("--fps", help="for render: pictures per second, 1 to 240; 30 without it, 60 for fast movement")
    if len(sys.argv) == 1: return start()
    if not sys.argv[1].startswith("-") and sys.argv[1] not in COMMANDS:
        sys.exit(f"There is no command \"{sys.argv[1]}\".{closest(sys.argv[1], COMMANDS)}\n  Commands: {', '.join(COMMANDS)}")
    a = ap.parse_args()
    programs.extend()
    if a.fps is not None:
        if a.command != "render": sys.exit("--fps is only for render.")
        if not re.fullmatch(r"\d+", a.fps) or not 1 <= int(a.fps) <= 240: sys.exit("--fps must be a whole number from 1 to 240, such as 60.")
    if a.light and a.command not in ("preview", "build"): sys.exit("--light is only for preview and build, so that pictures and the final video always have full quality.")
    if paths.missing_skills(): sys.exit("These skills must be in the same folder: " + ", ".join(paths.missing_skills()))
    if a.command == "agents": return install_agents()
    changed, _, locked = agents.install()
    if changed: print("Skill pointers for AI agents updated.", file=sys.stderr)
    if locked: print(f"Skill pointers not updated, no permission to write: {', '.join(locked)}. Everything else works. To update them: python3 studio.py agents, outside the sandbox.", file=sys.stderr)
    if a.command == "tools": return list_tools(a.json)
    if a.command == "themes": return list_themes()
    if a.command == "formats": return list_formats()
    if a.command == "types": return list_kinds()
    if a.command == "templates": return list_templates()
    if a.command == "results": return show_results(a.project, a.values, a.json)
    if a.command == "series": return show_series(a.project, a.values) if a.project else list_series()
    if not a.project: sys.exit("Give a name, such as: python3 studio.py " + a.command + " first-video")
    if a.command == "new": return new(a.project, a.theme, a.values)
    if a.command == "theme": return edit_theme(a.project, a.theme, a.values)
    if a.command == "config": return config(paths.DEFAULTS if a.project == "defaults" else project(a.project), a.values, a.project)
    p = project(a.project)
    if a.command == "copy":
        if not a.values: sys.exit("Name the copy, such as: python3 studio.py copy " + a.project + " " + a.project + "-vertical format=vertical")
        return copy(p, a.values[0], a.values[1:], a.replace)
    if a.command == "build":
        build(p, a.estimate, a.light)
        return
    if a.command == "voice": return make_voice(p, a.yes)
    if a.command == "media": return make_media(p, a.yes)
    if a.command == "words": return words(p, a.json)
    if a.command == "viewer": return show_viewer(p)
    if a.command == "needs":
        data = needs.listing(p, a.project)
        return print(json.dumps(data, indent=2, ensure_ascii=False)) if a.json else needs.show(data)
    if a.command == "check":
        code = hyperframes(p, "check", force_script=a.estimate)
        print("  Which warnings can be ignored: skills/vlow-studio/CHECKING.md")
        return code
    if a.command == "snap":
        if not a.values: sys.exit("Give the seconds, such as: python3 studio.py snap " + a.project + " 1,4")
        code = hyperframes(p, "snapshot", "--at", ",".join(a.values), force_script=a.estimate)
        print("  A red box in a picture names a mistake in the code of that scene. A picture that is empty or lacks something? Run check, it sees more.")
        return code
    if a.command == "posting": return prepare_posting(p)
    if a.command == "thumbnail": return make_thumbnail(p)
    if a.command == "preview": return hyperframes(p, "preview", "--stop") if a.stop else preview(p, a.keep, a.estimate, a.light)
    return hyperframes(p, "render", "--gpu", *(["--fps", a.fps] if a.fps else []), force_script=a.estimate, log=None if sys.stdout.isatty() else p / "renders" / "render.log")  # the video chip writes the MP4; without one HyperFrames uses the processor


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (script.ScriptError, assemble.AssembleError, voice.VoiceError, tools.ToolError, themes.ThemeError, formats.FormatError, kinds.KindError, settings.SettingsError, agents.AgentError, thumbnail.ThumbnailError, series.SeriesError, templates.TemplateError, results.ResultsError, channel.ChannelError) as e:
        sys.exit(f"Failed: {e}")
    except json.JSONDecodeError as e:
        sys.exit(f"Failed: invalid JSON on line {e.lineno}: {e.msg}")
