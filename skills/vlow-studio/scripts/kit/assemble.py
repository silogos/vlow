"""Assembles the script + scenes/*.html into a HyperFrames project (index.html and compositions/)."""
import hashlib
import html
import json
import re
import shutil
import subprocess

from . import formats, kinds, settings, paths, media, script, templates, voice, themes, timing
from .paths import KIT

AVATAR = ("closed", "half", "open")


class AssembleError(Exception):
    pass


def key(word):
    return re.sub(r"[\W_]+", "", word.lower())


def js(value):
    return json.dumps(value, ensure_ascii=False).replace("</", "<\\/")


def fill(template, values):
    out = re.sub(r"%%([A-Z_]+)%%", lambda m: str(values[m[1]]), template)
    return out


def find(words, word, nth, where):
    if not key(word):
        raise AssembleError(f"{where}: \"{word}\" is not a word")
    hits = [w for w in words if key(w["w"]) == key(word)]
    if len(hits) < nth:
        spoken = " ".join(w["w"] for w in words)
        raise AssembleError(f"{where}: the word \"{word}\"{f' (number {nth})' if nth > 1 else ''} is not in the script.\n  The script: {spoken}")
    return hits[nth - 1]


# ---------- scene ----------
def skeleton(template, sid, words):
    """Skeleton of a new scene from its video type, filled with the first keyword."""
    w = next((w for w in words if w["c"]), words[0])
    word = w["w"].strip(".,?!:;\"'()")
    return fill(template, {"ID": sid, "TEXT": html.escape(word), "WORD": js(word)})


def outdated(template, sid, source, words):
    """Is this still the skeleton `build` wrote, for a word that has left the script? Only then is it written again; a scene somebody worked on never is.
    words=None: is it that skeleton at all? For the skeleton of another video type, after the type was changed."""
    bits = re.split(r"%%([A-Z_]+)%%", template)
    holes = [x for x in bits[1::2] if x != "ID"]
    m = re.fullmatch("".join(re.escape(x) if i % 2 == 0 else re.escape(sid) if x == "ID" else r"([^\n]*?)" for i, x in enumerate(bits)), source)
    if not m or "WORD" not in holes:
        return False
    try:
        word = json.loads(m[holes.index("WORD") + 1])
    except json.JSONDecodeError:
        return False
    same = all(m[i + 1] == {"WORD": js(word), "TEXT": html.escape(str(word))}[x] for i, x in enumerate(holes))
    return same and (words is None or key(str(word)) not in {key(w["w"]) for w in words})


def reserved(kind):
    """Ids the video type already uses in every scene, such as "card" in <scene>-card."""
    return set(re.findall(r'id="%%ID%%-([a-z0-9-]+)"', (kind["dir"] / "scene.html").read_text(encoding="utf-8")))


def parts(project, sid, source, where, inside=()):
    """<part name="system"> becomes the content of scenes/parts/system.html, or of a shared part in a skill (<skill>/parts/). Inside it, @- becomes the id prefix of the scene using it.
    A part may include other parts."""
    def load(m):
        if m[1] in inside:
            raise AssembleError(f"{where}: the part \"{m[1]}\" includes itself ({' -> '.join((*inside, m[1]))})")
        own = project / "scenes" / "parts" / f"{m[1]}.html"
        path = own if own.exists() else paths.part(m[1])
        if not path:
            raise AssembleError(f"{where}: there is no part \"{m[1]}\". Create it at scenes/parts/{m[1]}.html")
        text = re.sub(r"<!--.*?-->", "", path.read_text(encoding="utf-8"), flags=re.S)  # a comment may mention a part
        return parts(project, sid, text.replace("@-", f"{sid}-"), where, (*inside, m[1]))
    return re.sub(r"""<part\s+name=["']([a-z0-9-]+)["']\s*/?>(?:\s*</part>)?""", load, source)


def libraries(source, where):
    """<library name="three"> asks for a JavaScript library from <skill>/lib/. -> (source without the tag, [path])"""
    found = []
    for name in re.findall(r"""<library\s+name=["']([a-z0-9-]+)["']""", source):
        path = paths.library(name)
        if not path:
            raise AssembleError(f"{where}: no skill has the library \"{name}\" (<skill>/lib/{name}.min.js)")
        found.append(path)
    return re.sub(r"<library\b[^>]*>(?:\s*</library>)?\s*", "", source), found


def dress(source, project, where):
    """<theme name="chalkboard"> gives one scene its own colours and fonts. -> (source without the tag, theme or None)"""
    found = re.findall(r"""<theme\s+name=["']([a-z0-9-]+)["']""", source)
    try:
        theme = templates.colours(project, found[-1]) if found else None
    except (templates.TemplateError, themes.ThemeError) as e:
        raise AssembleError(f"{where}: {e}")
    return re.sub(r"<theme\b[^>]*>(?:\s*</theme>)?\s*", "", source), theme


def backdrop(page, sid, theme, look):
    """A scene with a theme of its own also has that background: its colour, and its pattern if there is one"""
    page = page.replace("#root {", "#root { background: var(--background);", 1)
    # HyperFrames only brings fonts whose names it can read: of a variable it knows the value of the whole video, not that of one scene
    page = page.replace("font-family: var(--font)", f"font-family: '{theme['font']}', sans-serif").replace("font-family: var(--font-code)", f"font-family: '{theme['font_code']}', monospace")
    if theme.get("pattern", "plain") == "plain":
        return page
    code = fill((KIT / "patterns.js").read_text(encoding="utf-8"), {**look, "PATTERN": theme["pattern"], "INK": rgb(theme["colors"]["text"]), "STRENGTH": theme.get("pattern_strength", 0.15)}).replace("background-grid", f"{sid}-backdrop")
    page = re.sub(r'(<div id="root"[^>]*>)', lambda m: f'{m[1]}\n    <canvas id="{sid}-backdrop" width="{look["W"]}" height="{look["H"]}" style="position: absolute; left: 0; top: 0"></canvas>', page, count=1)
    return page.replace("      window.__timelines = ", f"      {{\n{code.rstrip()}\n      const now = {{ t: 0 }}; tl.fromTo(now, {{ t: 0 }}, {{ t: DUR, duration: DUR, ease: 'none', onUpdate: () => draw(now.t) }}, 0); draw(0);\n      }}\n      window.__timelines = ", 1)


def split_scene(source, where):
    parts = {}
    for tag in ("style", "script"):
        found = re.findall(rf"<{tag}>(.*?)</{tag}>", source, re.S)
        parts[tag] = "\n".join(x.strip("\n") for x in found)
        source = re.sub(rf"<{tag}>.*?</{tag}>", "", source, flags=re.S)
    if re.search(r"<(script|style)\b", source):
        raise AssembleError(f"{where}: use plain <style> and <script> without attributes")
    full = "\n".join(re.findall(r"<full>(.*?)</full>", source, re.S))
    source = re.sub(r"<full>.*?</full>", "", source, flags=re.S)
    source = re.sub(r"<!--.*?-->", "", source, flags=re.S)
    return parts["style"], source.strip(), full.strip(), parts["script"]


def check_scene(sid, body, script, words, where, taken=()):
    for i in re.findall(r"""\bid=["']([^"']+)["']""", body):
        if not i.startswith(sid + "-"):
            raise AssembleError(f"{where}: id \"{i}\" must start with \"{sid}-\" so scenes do not clash")
        if i[len(sid) + 1:] in taken or re.fullmatch(r"kb\d+", i[len(sid) + 1:]):
            raise AssembleError(f"{where}: the video type already uses the id \"{i}\". Choose another, such as \"{sid}-my-{i[len(sid) + 1:]}\"")
    for names in re.findall(r"""\bclass=["']([^"']+)["']""", body):
        for c in names.split():
            if c != "clip" and not c.startswith(sid + "-"):
                raise AssembleError(f"{where}: class \"{c}\" must start with \"{sid}-\" so scenes do not clash")
    for bad in ("Math.random", "Date.now", "setTimeout", "setInterval", "fetch("):
        if bad in script:
            raise AssembleError(f"{where}: {bad} is not allowed, every render must be identical")
    code = re.sub(r"/\*.*?\*/|^\s*//[^\n]*", "", script, flags=re.S | re.M)
    for _, word, nth in re.findall(r"""\b(?:at|end)\(\s*(["'])(.+?)\1\s*(?:,\s*(\d+)\s*)?\)""", code):
        find(words, word, int(nth or 1), where)


def helpers():
    """{name: part} of what the shared 3D parts offer, such as lathe: three-real"""
    found = {}
    for path in sorted(p for pattern in ("three*", "gnm-person", "lipsync") for p in paths.SKILLS.glob(f"*/parts/{pattern}.html")):
        for name in re.findall(r"^  (?:const|let|function) (\w+)", path.read_text(encoding="utf-8"), re.M):
            found.setdefault(name, path.stem)
    return found


def check_parts(project, source, script, where):
    """A helper whose <part> is not included would only show as an empty picture. Only looks at code of the project itself, and only when nothing there gives the name another meaning."""
    used = set(re.findall(r"""<part\s+name=["']([a-z0-9-]+)["']""", source))
    own, queue, seen = source, list(used), set()
    while queue:
        name = queue.pop()
        path = project / "scenes" / "parts" / f"{name}.html"
        if name not in seen and path.exists():
            text = path.read_text(encoding="utf-8")
            own += text
            queue += re.findall(r"""<part\s+name=["']([a-z0-9-]+)["']""", text)
        seen.add(name)
    code = "\n".join(re.findall(r"<script>(.*?)</script>", own, re.S))
    code = re.sub(r"""/\*.*?\*/|(?<!:)//[^\n]*|'(?:\\.|[^'\\\n])*'|"(?:\\.|[^"\\\n])*"|`(?:\\.|[^`\\])*`""", " ", code, flags=re.S)
    for name, part in helpers().items():
        if not re.search(rf"(?:(?<![\w$.])|(?<=\.\.\.)){name}\b" + ("" if name.isupper() else r"\s*\("), code):
            continue
        if re.search(rf"(?<![\w$.]){name}\s*=(?!=)|\bfunction\s+{name}\b", script) or not name.isupper() and re.search(rf"(?<![\w$.]){name}\b(?!\s*\()", code):
            continue
        raise AssembleError(f"{where}: {name} belongs to the part \"{part}\", which this scene does not include. Add <part name=\"{part}\">; the order of the parts is in skills/vlow-realistic/SKILL.md")


def expr(text, words, dur, where):
    """Time in an HTML attribute: at('word'), end('word', 2), DUR and numbers, joined with + or -."""
    total, sign, rest = 0.0, 1, text.strip()
    pattern = re.compile(r"""\s*(?:(at|end)\(\s*(["'])(.+?)\2\s*(?:,\s*(\d+)\s*)?\)|(DUR)|(\d+(?:\.\d+)?))\s*([+-]|$)""")
    while rest or sign is not None:
        m = pattern.match(rest)
        if not m:
            raise AssembleError(f"{where}: cannot read the time \"{text}\". Example: at('word') + 0.2")
        value = dur if m[5] else float(m[6]) if m[6] else find(words, m[3], int(m[4] or 1), where)["t0" if m[1] == "at" else "t1"]
        total += sign * value
        sign, rest = {"+": 1, "-": -1, "": None}[m[7]], rest[m.end():]
        if sign is None:
            break
    return round(min(max(0, total), dur), 3)


def sounds(body, words, dur, where):
    """Take <sfx name="pop" at="at('word')" volume="0.6"> out of the scene. -> (source without sfx, [(name, seconds, volume)])"""
    found = []
    for tag in re.findall(r"<sfx\b([^>]*)>", body):
        attrs = {k: v for k, _, v in re.findall(r"""([a-z]+)=(["'])(.*?)\2""", tag)}
        if not re.fullmatch(r"[a-z0-9-]+", attrs.get("name", "")) or "at" not in attrs:
            raise AssembleError(f"{where}: <sfx> needs name (lowercase letters, digits, hyphens) and at")
        volume = attrs.get("volume")
        if volume is not None and not (re.fullmatch(r"\d*\.?\d+", volume) and float(volume) <= 3.9):
            raise AssembleError(f"{where}: volume=\"{volume}\" in <sfx name=\"{attrs['name']}\"> must be a number, 0 to 3.9 (1 = original loudness)")
        found.append((attrs["name"], expr(attrs["at"], words, dur, where), volume))
    return re.sub(r"<sfx\b[^>]*>(?:\s*</sfx>)?\s*", "", body), found


def _tall(words, size, width):
    """Estimated text height after wrapping to the box width."""
    room, lines, used = width / (0.58 * size), 1, 0
    for n in words:
        if used and used + 1 + n > room:
            lines, used = lines + 1, n
        else:
            used += (1 if used else 0) + n
    return lines * size * 1.14


def subtitles(sid, blocks, box):
    """Text wider or taller than its box is shrunk, so it stays on screen."""
    out = []
    for i, b in enumerate(blocks):
        spans = " ".join(f'<span class="w {w["c"]}" data-t="{w["t0"]}">{html.escape(w["w"], quote=False)}</span>' for w in b)
        sizes = [len(w["w"]) for w in b]
        fit = min(box["size"], int(box["width"] / (0.68 * max(sizes))))
        while fit > 40 and _tall(sizes, fit, box["width"]) > box["height"]:
            fit -= 2
        style = f' style="font-size: {fit}px"' if fit < box["size"] else ""
        out.append(f'<div class="kb" id="{sid}-kb{i}"{style}><p>{spans}</p></div>')
    return "\n      ".join(out)


# ---------- title ----------
def title(cfg, scenes, colors, logo):
    """A logo, a plain title, or a title + two-way switch that follows the words."""
    fills, on, idle = (colors["accent-1"], colors["accent-2"]), (colors["on-accent-1"], colors["on-accent-2"]), colors["text-2"]
    text, toggle = html.escape(cfg.get("title", "")), cfg.get("toggle")
    if logo:
        return f'<div id="background-title"><img id="background-logo" src="{logo}" alt="{text}"></div>', ""
    if not toggle:
        return f'<div id="background-title"><span>{text}</span></div>', ""
    moves = []
    for m in toggle["moves"]:
        scene = next((s for s in scenes if s["id"] == m.get("scene")), None)
        if not scene:
            raise AssembleError(f"video.json: toggle uses the scene \"{m.get('scene')}\", which is not in the script")
        w = find(scene["words"], m.get("word", ""), m.get("nth", 1), "video.json (toggle)")
        moves.append([round(max(0, scene["start"] + w["t0"] - 0.1), 3), 1 if m.get("side") == 2 else 0])
    moves.sort()
    a, b = (html.escape(x) for x in toggle["labels"])
    body = (f'<div id="background-title"><span>{text}</span><div id="background-toggle"><div id="background-thumb"></div>'
            f'<div class="side" id="background-s0">{a}</div><div class="side" id="background-s1">{b}</div></div></div>')
    t, side = moves[0]
    code = [f"tl.fromTo('#background-thumb', {{ opacity: 0, x: {190 * side}, backgroundColor: '{fills[side]}' }}, {{ opacity: 1, duration: 0.3 }}, {t});",
            f"tl.to('#background-s{side}', {{ color: '{on[side]}', duration: 0.2 }}, {t});"]
    for t, now in moves[1:]:
        if now == side:
            continue
        code += [f"tl.to('#background-thumb', {{ x: {190 * now}, backgroundColor: '{fills[now]}', duration: 0.4, ease: 'power3.inOut' }}, {t});",
                 f"tl.to('#background-s{side}', {{ color: '{idle}', duration: 0.3 }}, {t});",
                 f"tl.to('#background-s{now}', {{ color: '{on[now]}', duration: 0.3 }}, {t});"]
        side = now
    return body, "\n      ".join(code)


# ---------- assemble ----------
def rgb(color):
    return ",".join(str(int(color[i:i + 2], 16)) for i in (1, 3, 5))


def themed(project, file, colors):
    """An SVG may use var(--name, #fallback); the colour comes from the theme."""
    text = (project / file).read_text(encoding="utf-8") if file.endswith(".svg") else ""
    if "var(--" not in text:
        return file
    out = project / "assets" / "gen" / f"avatar-{file.split('/')[-1]}"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(re.sub(r"var\(--([a-z0-9-]+)\s*(?:,\s*([^)]+))?\)", lambda m: colors.get(m[1], m[2] or colors["text"]), text), encoding="utf-8")
    return f"assets/gen/{out.name}"


def visuals(sid, body, items, where, notes, project):
    """Place the result of a visual tool in <video> or <img>. A missing one becomes a labelled box, so the video can still be built."""
    def tag(m):
        kind, attrs, name = m[1], m[2] + m[5], m[4]
        item = items.get(("visual", name))
        if not item:
            raise AssembleError(f"{where}: visual \"{name}\" does not exist. Save it as assets/visual/{name}.mp4 or .png (made with any tool), "
                                f"or describe it in video.json (visual.items.{name}) so a visual tool can make it")
        keep = " ".join(f'{k}="{v}"' for k, v in re.findall(r'\b(id|style)="([^"]*)"', attrs))
        still = item["file"].endswith(media.STILL)
        if item["file"].endswith(media.MODEL):
            raise AssembleError(f"{where}: \"{name}\" is a 3D model. Draw it with loadModel('{name}') in a scene with the parts three and three-model (skill vlow-blender-live)")
        if not item["ready"]:
            notes.append(f"Visual \"{name}\" is missing. Save it as {item['file']}, made with any tool. Size and length: python3 studio.py needs {project.name}" if item["tool"]["manual"]
                         else f"Visual \"{name}\" is not made yet or its source changed. Run: python3 studio.py media {project.name}")
            return f'<div class="visual-fill" {keep}>visual {html.escape(name)} is not made yet</div>'
        if kind == "video" and still:
            if item["tool"]:
                notes.append(f"{where}: visual \"{name}\" is still a single image. Set its format to mp4 in video.json for the animation.")
            return f'<img class="visual-fill" {keep} src="{item["file"]}" alt="">'
        if kind == "img" and not still:
            raise AssembleError(f"{where}: visual \"{name}\" is a video, use <video> instead of <img>")
        return m[0].replace(m[3], item["file"])
    body = re.sub(r"""<(video|img)\b([^>]*?)(\{\{\s*visual\(\s*["']([^"']+)["']\s*\)\s*\}\})([^>]*)>(?:\s*</video>)?""", tag, body)
    if re.search(r"\{\{\s*visual", body):
        raise AssembleError(f"{where}: {{{{visual('name')}}}} only works in the src of a <video> or <img>")
    # media times in a scene always count from the start of the scene
    return re.sub(r"<(video|audio)\b(?![^>]*data-hf-media-start-basis)", r'<\1 data-hf-media-start-basis="local"', body)


def models(names, items, where, notes, project):
    """GLB files the script of a scene opens with loadModel('name'). -> a line of JavaScript with their paths; null while one is missing"""
    files = {}
    for name in names:
        item = items.get(("visual", name))
        if not item:
            raise AssembleError(f"{where}: the model \"{name}\" does not exist. Save it as assets/visual/{name}.glb (made with any tool), "
                                f"or describe it in video.json (visual.items.{name}) so a visual tool can make it")
        if not item["file"].endswith(media.MODEL):
            raise AssembleError(f"{where}: loadModel('{name}') needs a .glb file, but visual \"{name}\" is {item['file'].rsplit('.', 1)[1]}. In video.json, set its format to glb and its tool to one that makes glb")
        if not item["ready"]:
            notes.append(f"Model \"{name}\" is missing. Save it as {item['file']}, made with any 3D program" if item["tool"]["manual"]
                         else f"Model \"{name}\" is not made yet or its source changed. Run: python3 studio.py media {project.name}")
        files[name] = item["file"] if item["ready"] else None
    return f"const MODELS = {js(files)};\n" if files else ""


def speech(s, loud, cfg):
    """What a scene with talking characters needs, only for scenes that use it: SENTENCES = [[start, stop], ...] and loud(t), how loud the voice is, 0..1.
    For lip sync also LANGUAGE and SAY, the spellings from voice.pronounce."""
    if not re.search(r"\b(loud|SENTENCES)\b", s["script"]):
        return ""
    lines = [[x["blocks"][0][0]["t0"], x["blocks"][-1][-1]["t1"]] for x in s["sentences"]]
    first = round(s["start"] * timing.FPS)
    levels = [round(x, 2) for x in loud[first:first + round(s["dur"] * timing.FPS) + 2]]
    spelled = {k: v for k, v in ((cfg["voice"] or {}).get("pronounce") or {}).items() if key(k) in {key(w["w"]) for w in s["words"]}}
    tongue = f"const LANGUAGE = {js(cfg['language'])}, SAY = {js(spelled)};\n" if re.search(r"\b(LANGUAGE|SAY)\b", s["script"]) else ""
    return (f"{tongue}const SENTENCES = {js(lines)}, LOUD = {js(levels)};\n"
            f"const loud = (t) => {{ const x = Math.max(0, t * {timing.FPS}), i = Math.floor(x), a = LOUD[i] || 0; return a + ((LOUD[i + 1] || 0) - a) * (x - i); }};\n")


def read(project, force_script=False):
    """Read all sources of a project without writing anything."""
    cfg = settings.load(project)
    scenes, total, mouth, voiced, note = timing.load(project, force_script or cfg["voice"] is False, cfg.get("ending", script.TAIL), cfg["language"])
    current = voiced
    if voiced and json.loads((project / "data" / "voice.json").read_text(encoding="utf-8")).get("settings") != voice.settings(cfg["voice"], scenes):
        current = False
        note = "The voice settings in video.json changed, but the voice is still the old one. Run the voice command to update it."
    names, pictures, solid, kind = [], {}, set(), kinds.load(cfg.get("type", kinds.DEFAULT))
    taken, lost = reserved(kind), []
    blank = (kind["dir"] / "skeleton.html").read_text(encoding="utf-8")
    others = {(kinds.load(n)["dir"] / "skeleton.html").read_text(encoding="utf-8") for n in kinds.names()} - {blank}
    for s in scenes:
        path, where = project / "scenes" / f"{s['id']}.html", f"scenes/{s['id']}.html"
        source = None if not path.exists() else path.read_text(encoding="utf-8")
        s["new"], s["write"] = source is None, False
        if s["new"] or outdated(blank, s["id"], source, s["words"]) or any(outdated(o, s["id"], source, None) for o in others):
            s["write"], source = True, skeleton(blank, s["id"], s["words"])
        s["source"] = source
        source, s["libs"] = libraries(parts(project, s["id"], source, where), where)
        source, s["theme"] = dress(source, project, where)
        s["css"], body, s["full"], s["script"] = split_scene(source, where)
        if s["full"] and not kind["full"]:
            raise AssembleError(f"{where}: type {kind['name']} has no <full>")
        s["body"], s["sfx"] = sounds(body, s["words"], s["dur"], where)
        s["full"], behind = sounds(s["full"], s["words"], s["dur"], where)
        s["sfx"] += behind
        check_scene(s["id"], s["body"] + s["full"], s["script"], s["words"], where, taken)
        check_parts(project, s["source"], s["script"], where)
        names += [n for n, _, _ in s["sfx"]]
        for n in re.findall(r"""\{\{\s*visual\(\s*["']([^"']+)["']""", s["body"] + s["full"]):
            pictures[n] = max(s["dur"], pictures.get(n, 0))
        s["models"] = list(dict.fromkeys(re.findall(r"""\bloadModel\(\s*["']([^"']+)["']""", s["script"])))
        solid.update(s["models"])
        for n in s["models"]:
            pictures[n] = max(s["dur"], pictures.get(n, 0))
        for file in dict.fromkeys(re.findall(r"""["'(](assets/[^"'(){}<>\n]+\.[A-Za-z0-9]+)["')]""", "\n".join((s["css"], s["body"], s["full"], s["script"])))):
            if not (project / file).is_file():
                lost.append((where, file))
    theme = themes.load(project, cfg)
    if "title" in kind["parts"] and cfg.get("title") == json.loads((kind["dir"] / "starter" / "video.json").read_text(encoding="utf-8")).get("title"):
        untitled = [f"The title on screen is still \"{cfg['title']}\". Change it with: python3 studio.py config {project.name} \"title=...\""]
    else:
        untitled = []
    shape = formats.load(formats.chosen(cfg, theme), kind)
    return {"cfg": cfg, "scenes": scenes, "total": total, "mouth": mouth, "loud": timing.loudness(project, voiced, mouth), "voiced": voiced, "voice_current": current, "notes": ([note] if note else []) + [f"{w} uses {f}, which does not exist" for w, f in lost] + untitled, "lost": lost, "pictures": pictures, "own_theme": (project / "theme.json").exists() and bool(cfg.get("theme")),
            "theme": theme, "shape": shape, "kind": kind, "media": media.plan(project, cfg, names, set(pictures) - solid, total, theme["colors"], kind["visual"], solid)}


def telling(page, sid):
    """A scene whose code stops halfway shows why, in the picture itself, because snap says nothing about it. The error still goes on, so check reports it too."""
    start, end = "<script>\n    (function () {\n", "\n    })();\n  </script>"
    if page.count(start) != 1 or page.count(end) != 1:
        return page
    show = f"""      const sceneError = (e) => {{
        const root = document.querySelector('[data-composition-id="{sid}"]'); if (!root || root.querySelector('[data-scene-error]')) return;
        const p = document.createElement('div'); p.dataset.sceneError = ''; p.textContent = 'scenes/{sid}.html: ' + (e && e.message || e);
        p.style.cssText = 'position:absolute;left:6%;right:6%;top:38%;z-index:99;padding:40px;background:#B00020;color:#fff;font:700 40px/1.35 sans-serif;overflow-wrap:anywhere'; root.appendChild(p);
      }};
      try {{
"""
    return page.replace(start, start + show).replace(end, "\n      } catch (e) { sceneError(e); throw e; }" + end)


def check_code(pages):
    """A mistake in the code of a scene, such as a name that a part already uses, would only show as an empty picture. Needs Node.js; without it nothing is checked."""
    node = shutil.which("node")
    if not node: return
    code = {sid: re.findall(r"<script>(.*?)</script>", page, flags=re.S)[-1] for sid, page in pages.items() if "<script>" in page}
    test = "const c=JSON.parse(require('fs').readFileSync(0,'utf8')),r={};for(const k in c)try{new (require('vm').Script)(c[k])}catch(e){r[k]=[e.message,(String(e.stack).split('\\n')[1]||'').trim().slice(0,160)]}console.log(JSON.stringify(r))"
    try: wrong = json.loads(subprocess.run([node, "-e", test], input=json.dumps(code), capture_output=True, text=True, timeout=20).stdout)
    except (OSError, ValueError, subprocess.SubprocessError): return
    for sid, (message, line) in wrong.items():
        taken = re.match(r"Identifier '(.+)' has already been declared", message)
        raise AssembleError(f"scenes/{sid}.html: " + (f"the name \"{taken[1]}\" is already used by the studio or by a <part>. Give yours another name, such as my{taken[1][0].upper() + taken[1][1:]}" if taken else f"the code has a mistake: {message}") + f"\n  {line}")


def build(project, force_script=False, light=False):
    """light: 3D scenes draw smaller and once per picture, to play smoother in Studio. Only for watching, never for the final video."""
    r = read(project, force_script)
    cfg, scenes, total, theme, items, notes = (r[k] for k in ("cfg", "scenes", "total", "theme", "media", "notes"))
    if r["own_theme"]:
        notes.append(f"This project's theme.json is not used because video.json picks the theme \"{cfg['theme']}\". Remove \"theme\" to use it.")
    colors, look = theme["colors"], {"THEME": themes.css(theme), "COLORS": themes.js(theme), **formats.values(r["shape"], r["kind"]), "AREA": js(r["kind"]["visual"])}
    shape, kind, sub = r["shape"], r["kind"], cfg.get("subtitle", {})
    look["MOTION"], zoom = sub.get("motion", "bounce"), sub.get("size", shape["subtitle"]["size"]) / shape["subtitle"]["size"]
    out = project / "compositions"
    out.mkdir(exist_ok=True)
    shared = {"RUNTIME": KIT / "motion.js", "PATTERN_CODE": KIT / "patterns.js"}
    tpl = {f.stem: re.sub(r"%%(RUNTIME|PATTERN_CODE)%%", lambda m: shared[m[1]].read_text(encoding="utf-8").rstrip("\n"), f.read_text(encoding="utf-8"))
           for f in (*kind["dir"].glob("*.html"), KIT / "index.html")}
    made, pages, clips, waiting, absent = [], {}, [], set(), set()

    for s in scenes:
        sid, where = s["id"], f"scenes/{s['id']}.html"
        if s["write"]:
            (project / "scenes").mkdir(exist_ok=True)
            (project / where).write_text(s["source"], encoding="utf-8")
            made += [where] * s["new"]

        body, full = (re.sub(r"\{\{(.+?)\}\}", lambda m: str(expr(m[1], s["words"], s["dur"], where)), visuals(sid, x, items, where, notes, project))
                      for x in (s["body"], s["full"]))
        # a scene without a picture uses the subtitle-only position, if the type has one
        box = shape["subtitle-only"] if not body and "subtitle-only" in shape else shape["subtitle"]
        box = {**box, "size": round(box["size"] * zoom)}
        blocks = [b for x in s["sentences"] for b in x["blocks"]]
        for slot, whole in (("%%CLEAR_PICTURE%%", False), ("%%CLEAR_SCREEN%%", True)):  # the part three-camera
            if slot in s["script"]:
                s["script"] = s["script"].replace(slot, js(formats.clear(shape, kind, box, whole)))
        own = {"THEME": themes.css(s["theme"]), "COLORS": themes.js(s["theme"])} if s["theme"] else {}
        pages[sid] = fill(tpl["scene"], {
            **look, **own, **formats.slots("subtitle", box), "FULL": full, "ID": sid, "CSS": s["css"], "BODY": body, "SCRIPT": models(s["models"], items, where, notes, project) + speech(s, r["loud"], cfg) + s["script"], "SUBTITLES": subtitles(sid, blocks, box), "DUR": s["dur"], "START": s["start"], "FIRST": js(s is scenes[0]),
            "WORDS": js([[key(w["w"]), w["t0"], w["t1"]] for w in s["words"]]),
            "BLOCKS": js([[b[0]["t0"], b[-1]["t1"]] for b in blocks])})
        pages[sid] = telling(pages[sid], sid)
        if s["theme"]:
            pages[sid] = backdrop(pages[sid], sid, s["theme"], look)
        for name, t, volume in s["sfx"]:
            item = items.get(("sfx", name))
            if item and item["ready"]: clips.append((round(s["start"] + t, 3), item["file"], volume))
            elif item: (absent if item["tool"]["manual"] else waiting).add(f"SFX {name}")

    logo = next((f"assets/logo{e}" for e in (".svg", ".png", ".webp") if kind["logo"] and (project / f"assets/logo{e}").exists()), None)
    head, code = title(cfg, scenes, colors, logo)
    for s in scenes:  # a full-screen layer covers the title, so the title is hidden too
        if s["full"]:
            t0, t1 = round(max(0, s["start"] - 0.12), 3), round(s["start"] + s["dur"] - 0.12, 3)
            code += f"\n      tl.to('#background-title', {{ opacity: 0, duration: 0.1 }}, {t0});"
            code += f"\n      tl.to('#background-title', {{ opacity: 1, duration: 0.1 }}, {t1});" if s is not scenes[-1] else ""
    glow = theme.get("glow", 0)
    pages["background"] = fill(tpl["background"], {**look, "DUR": total, "TITLE": head, "TITLE_JS": code, "PATTERN": theme.get("pattern", "plain"),
        "INK": rgb(colors["text"]), "STRENGTH": theme.get("pattern_strength", 0.15), "SHADOW": theme.get("shadow", 0.3),
        "GLOW": glow, "GLOW_MID": round(glow * 0.3, 3), "WARM": rgb(colors["accent-1"]), "WARM_A": round(glow * 0.75, 3), "COOL": rgb(colors["accent-2"])})

    faces = {}
    for n in AVATAR:
        hit = next((f"assets/avatar/{n}{e}" for e in (".png", ".webp", ".svg") if (project / f"assets/avatar/{n}{e}").exists()), None)
        if hit: faces[n] = themed(project, hit, colors)
    avatar = "avatar" in tpl and cfg.get("avatar", True) and "closed" in faces and "open" in faces
    if avatar:
        used = [n for n in AVATAR if n in faces]
        levels = [0, 1, 2] if len(used) == 3 else [0, 1, 1]
        pages["avatar"] = fill(tpl["avatar"], {
            **look,
            "DUR": total, "MOUTH": js([levels[m] for m in r["mouth"]]),
            "IMAGES": "".join(f'<img class="face" id="avatar-{i}" src="{faces[n]}" alt="">' for i, n in enumerate(used))})

    check_code({s["id"]: pages[s["id"]] for s in scenes})
    for old in out.glob("*.html"):  # everything in this folder is generated
        if old.stem not in pages:
            old.unlink()
    for name, page in pages.items():
        (out / f"{name}.html").write_text(page, encoding="utf-8")

    size = f'data-width="{shape["width"]}" data-height="{shape["height"]}"'

    def host(sid, start, dur, track, z):
        return (f'<div id="{sid}" data-composition-id="{sid}" data-composition-src="compositions/{sid}.html" data-start="{start}" data-duration="{dur}" '
                f'data-track-index="{track}" data-track-kind="graphics" {size} style="z-index:{z}"></div>')

    def audio(aid, file, start, dur, track, volume, extra=""):
        return f'<audio id="{aid}" src="{file}" data-start="{start}" data-duration="{dur}" data-track-index="{track}" data-volume="{volume}"{extra}></audio>'

    rows = [host("background", 0, total, 0, 0)] + [host(s["id"], s["start"], s["dur"], 1, 10) for s in scenes]
    if avatar:
        rows.append(host("avatar", 0, total, 2, 20))
    if r["voiced"]:
        lines, texts = timing.clips(project), [x["text"] for x in script.sentences(scenes)]
        for i, c in enumerate(lines):  # one clip per sentence, all in one lane, named after what is said
            label = f' data-timeline-label="{html.escape(texts[i])}"' if len(lines) == len(texts) else ""
            rows.append(audio(f"voice-{i}", c["file"], c["start"], round(min(c["dur"], total - c["start"]), 3), 3, 1, label))
    music = items.get(("music", "track"))
    if music and music["ready"]:
        length = min(total, media.seconds(project / music["file"]))
        rows.append(audio("music", music["file"], 0, length, 4, cfg["music"].get("volume", 0.2), ' data-fade-out="1.5"'))
    elif music:
        waiting.add("music")
    lanes, loud, length = [], (cfg["sfx"] or {}).get("volume", 0.5), {}
    for i, (start, file, volume) in enumerate(sorted(clips, key=lambda c: c[0])):
        if file not in length: length[file] = media.seconds(project / file)
        dur = round(min(length[file], total - start), 3)
        if dur <= 0.02:
            continue
        lane = next((k for k, busy in enumerate(lanes) if busy <= start), len(lanes))
        lanes[lane:lane + 1] = [round(start + dur, 3)]
        rows.append(audio(f"sfx-{i}", file, start, dur, 5 + lane, volume or loud))
    if absent:
        notes.append(f"No file yet for: {', '.join(sorted(absent))}. Where to save them: python3 studio.py needs {project.name}")
    if waiting:
        notes.append(f"Not placed yet: {', '.join(sorted(waiting))}. Run: python3 studio.py media {project.name}")
    libs = ['\n    <script>window.studioLight = true;</script>'] * light
    for path in dict.fromkeys(p for s in scenes for p in s["libs"]):  # copied into the project, because HyperFrames only reads files inside it
        name = f"assets/gen/{path.stem}-{hashlib.sha256(path.read_bytes()).hexdigest()[:10]}.js"
        if not (project / name).exists():
            (project / name).parent.mkdir(parents=True, exist_ok=True)
            for old in (project / "assets" / "gen").glob(f"{path.stem}-*.js"):  # old version
                old.unlink()
            shutil.copyfile(path, project / name)
        libs.append(f'\n    <script src="{name}"></script>')
    (project / "index.html").write_text(fill(tpl["index"], {**look, "LANG": html.escape(cfg["language"]), "LIBS": "".join(libs), "DUR": total, "ROWS": "\n      ".join(rows), "GROUND": colors["background"]}), encoding="utf-8")
    parts = ["avatar"] * bool(avatar) + ["music"] * bool(music and music["ready"]) + [f"{len(clips)} SFX"] * bool(clips)
    return {**r, "made": made, "parts": parts}
