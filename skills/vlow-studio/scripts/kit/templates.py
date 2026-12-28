"""Templates: finished small videos to change into your own. One template = one folder in the vlow-templates skill:
template.json, script.txt, video.json, scenes/ and, if it has colours of its own, theme.json.

A template with characters takes its look from scenes/parts/look.html, one line that names a look-* part. So another look is another line.
"""
import json
import re
import shutil

from . import formats, themes
from .paths import SKILLS

HOME = SKILLS / "vlow-templates"
ROOT = HOME / "templates"
KEYS = ("about", "group", "for", "look")
GROUPS = {"look": "A look with characters", "format": "A way to tell something"}


class TemplateError(Exception):
    pass


def names():
    return sorted(p.parent.name for p in ROOT.glob("*/template.json"))


def load(name):
    if name not in names():
        raise TemplateError(f"there is no template \"{name}\". Choices: {', '.join(names())}")
    home = ROOT / name
    data = json.loads((home / "template.json").read_text(encoding="utf-8"))
    bad = [k for k in data if k not in KEYS] or [k for k in KEYS[:3] if not data.get(k)]
    if bad or data["group"] not in GROUPS:
        raise TemplateError(f"template {name}: template.json needs about, group ({' or '.join(GROUPS)}) and for; look is optional. Look at \"{(bad or ['group'])[0]}\"")
    lack = [f for f in ("script.txt", "video.json", "scenes") if not (home / f).exists()]
    if lack:
        raise TemplateError(f"template {name}: {', '.join(lack)} missing")
    return {"look": None, **data, "name": name, "dir": home}


def looks():
    """-> {look: the template that shows it, with its colours}"""
    return {t["look"]: t for t in map(load, names()) if t["group"] == "look"}


def look(name):
    """A look by its own name (stick) or by the name of its template (stick-man)."""
    known = looks()
    if name in known:
        return known[name]
    if name in names() and load(name)["group"] == "look":
        return load(name)
    raise TemplateError(f"there is no look \"{name}\". Choices: {', '.join(sorted(known))}")


def start(source, dest):
    """Copy a template into a new project."""
    shutil.copytree(source["dir"], dest, ignore=shutil.ignore_patterns("template.json", "preview.*", ".*"))


def theme(source):
    """The colours of a template: the name of a theme, or None when it has a theme.json of its own."""
    return json.loads((source["dir"] / "video.json").read_text(encoding="utf-8")).get("theme")


def colours(project, name):
    """The colours and fonts of a single scene (<theme name="...">): a theme in the project's themes/ folder, a theme of the studio, or a template or look by its name"""
    own = project / "themes" / f"{name}.json"
    if own.exists():
        return {"name": name, **themes.validate(json.loads(own.read_text(encoding="utf-8")), own.name)}
    if name in themes.names():
        return themes.load(project, {"theme": name})
    if name not in names() and name not in looks():
        raise TemplateError(f"there is no theme, template or look \"{name}\". Themes: {', '.join(themes.names())}. Templates: {', '.join(names())}")
    source = load(name) if name in names() else look(name)
    return themes.load(source["dir"], {"theme": theme(source)} if theme(source) else {})


def fits(home, source):
    """Some pictures exist only in a few looks, and any other would leave the scenes empty. Then scenes/parts/look.html begins with a comment such as: looks: horror, ink"""
    line = home / "scenes" / "parts" / "look.html"
    only = re.search(r"<!-- *looks: *([a-z0-9, -]+)", line.read_text(encoding="utf-8")) if line.exists() else None
    if only and source["look"] not in re.split(r"[, ]+", only[1].strip()):
        raise TemplateError(f"its pictures exist only in these looks: {only[1].strip()}. Take one of them, or draw the scenes anew with Actor and thing")


def wear(project, source, cfg, colours=True):
    """Give a project another look, with the colours that belong to it. The size of the video stays. -> settings to change: ["theme=..."]"""
    line = project / "scenes" / "parts" / "look.html"
    if not line.exists():
        raise TemplateError(f"{project.name} has no scenes/parts/look.html, so its pictures do not follow a look. Only templates with characters do")
    fits(project, source)
    line.write_text(re.sub(r'name="look-[a-z0-9-]+"', f'name="look-{source["look"]}"', line.read_text(encoding="utf-8")), encoding="utf-8")
    if not colours:
        return []
    size, own, mine = formats.chosen(cfg, themes.load(project, cfg)), source["dir"] / "theme.json", project / "theme.json"
    if own.exists():
        if mine.exists() and mine.read_bytes() not in [f.read_bytes() for f in ROOT.glob("*/theme.json")]:
            mine.replace(project / "theme.before.json")  # colours somebody changed by hand are kept
        shutil.copyfile(own, mine)
    new = None if own.exists() else theme(source)
    after = {**cfg, "theme": new} if new else {k: v for k, v in cfg.items() if k != "theme"}
    return [f"theme={new or 'null'}"] + ([] if formats.chosen(after, themes.load(project, after)) == size else [f"format={size}"])
