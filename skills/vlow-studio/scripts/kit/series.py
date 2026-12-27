"""Series: videos that share characters, a place and voices (skill vlow-series).

videos/series/<name>/ holds series.md (who, where, what happened), video.json (settings every episode starts with) and the shared files, at the same path
as in a project. Every episode gets its own copy: a video cannot read files outside its folder, and a finished episode must not change by itself.
"""
import json
import re
import shutil
import time

from . import settings
from .paths import SKILLS, WORK

VIDEOS = WORK / "videos"
HOME = VIDEOS / "series"
NOTES, SETTINGS = "series.md", "video.json"
EPISODE = ("title", "series", "toggle")  # settings that belong to one episode, besides visual.items
NEVER = ("assets/gen/", "assets/narration.wav", "recordings/", "data/", "compositions/", "renders/", "upload/")


class SeriesError(Exception):
    pass


def names():
    return sorted(p.parent.name for p in HOME.glob(f"*/{SETTINGS}"))


def files(name):
    """Shared files, as paths inside a project."""
    home = HOME / name
    found = (p for p in home.rglob("*") if p.is_file())
    return sorted(f for f in (p.relative_to(home).as_posix() for p in found) if f not in (NOTES, SETTINGS) and not _hidden(f))


def episodes(name):
    """Projects with "series": "<name>" in video.json."""
    return sorted(p.parent for p in VIDEOS.glob("*/video.json") if json.loads(p.read_text(encoding="utf-8")).get("series") == name)


def load(name):
    if name not in names():
        raise SeriesError(f"there is no series \"{name}\". Series: {', '.join(names()) or 'none yet'}\n  Start one from a finished episode: python3 studio.py series {name} from=<project>")
    return json.loads((HOME / name / SETTINGS).read_text(encoding="utf-8"))


def _hidden(path):
    return any(part.startswith(".") or part == "__pycache__" for part in path.split("/"))


def _imports(path):
    return {m.decode() for m in re.findall(rb"^\s*(?:from|import)\s+(\w+)", path.read_bytes(), re.M)} if path.suffix == ".py" else set()


def candidates(episode):
    """Files that look made for more than one scene. -> [(path, why)]"""
    out = []
    folders = {"blender"} | {p.parent.name for p in episode.glob("*/*.py")}
    for folder in sorted(folders - {"assets", "scenes"}):
        scripts = sorted((episode / folder).glob("*.py"))
        for f in scripts:
            users = [o.name for o in scripts if o != f and f.stem in _imports(o)]
            if users:
                out.append((f"{folder}/{f.name}", f"used by {len(users)} other script{'s' * (len(users) > 1)}"))
    for f in sorted((episode / "scenes" / "parts").glob("*.html")):
        out.append((f"scenes/parts/{f.name}", "a part scenes can share"))
    for f in sorted((episode / "assets").rglob("*")):
        path = f.relative_to(episode).as_posix()
        if f.is_file() and not _hidden(path) and not path.startswith((*NEVER, "assets/visual/")):
            out.append((path, "asset"))
    return out


def _expand(episode, paths):
    """Files and folders given by the user -> file paths inside the project"""
    out = []
    for given in paths:
        path = (episode / given).resolve()
        if not path.is_relative_to(episode) or not path.exists():
            raise SeriesError(f"{given} is not in videos/{episode.name}. Give paths inside the project, such as assets/logo.svg")
        found = [path] if path.is_file() else sorted(p for p in path.rglob("*") if p.is_file())
        for f in (p.relative_to(episode).as_posix() for p in found):
            if f.startswith(NEVER):
                if path.is_file() or given.strip("/") + "/" in NEVER:
                    raise SeriesError(f"{given} belongs to one episode: recordings, generated files and results are not shared")
            elif f in (SETTINGS, "index.html", "meta.json", "hyperframes.json"):
                raise SeriesError(f"{f} is made for every episode by itself. The settings of a series are in videos/series/<name>/video.json")
            elif not _hidden(f):
                out.append(f)
    return list(dict.fromkeys(out))


def missing(name, episode):
    """Scripts imported by a shared script, present in the episode, but not shared. -> [(shared file, path it needs)]"""
    have, out = set(files(name)), []
    for f in sorted(have):
        path = HOME / name / f
        for module in sorted(_imports(path)):
            need = (path.with_name(module + ".py")).relative_to(HOME / name).as_posix()
            if need not in have and (episode / need).is_file():
                out.append((f, need))
    return out


def share(name, episode, paths):
    """Create the series from an episode, or bring files of an episode into it. -> (created, {path: state}, folder with the old versions or None)"""
    home = HOME / name
    created = not (home / SETTINGS).exists()
    chosen = _expand(episode, paths)
    cfg = json.loads((episode / SETTINGS).read_text(encoding="utf-8"))
    settings.check(cfg)
    if cfg.get("series") not in (None, name):
        raise SeriesError(f"videos/{episode.name} is already an episode of \"{cfg['series']}\"")
    if created:
        home.mkdir(parents=True, exist_ok=True)
        base = {k: v for k, v in cfg.items() if k not in EPISODE}
        if isinstance(base.get("visual"), dict):
            base["visual"] = {k: v for k, v in base["visual"].items() if k != "items"}
        _write(home / SETTINGS, base)
        if not (home / NOTES).exists():
            (home / NOTES).write_text(_start(name) + f"| {episode.name} | | |\n", encoding="utf-8")
    done, old = _copy(chosen, episode, home, f"series-{name}")
    _join(name, episode)
    return created, done, old


def update(name, episode, chosen):
    """Bring the shared files, or only the chosen ones, into an episode that already exists. -> ({path: state}, folder with the old versions or None)"""
    have = [f for f in files(name) if f != "script.txt"]
    for c in chosen:
        if not any(f == c or f.startswith(c.strip("/") + "/") for f in have):
            raise SeriesError(f"{c} is not shared in \"{name}\". Shared: {', '.join(have) or 'only the settings'}")
    _join(name, episode)
    return _copy([f for f in have if not chosen or any(f == c or f.startswith(c.strip("/") + "/") for c in chosen)], HOME / name, episode, episode.name)


def _join(name, episode):
    cfg = json.loads((episode / SETTINGS).read_text(encoding="utf-8"))
    if cfg.get("series") not in (None, name):
        raise SeriesError(f"videos/{episode.name} is already an episode of \"{cfg['series']}\"")
    if cfg.get("series") != name:
        _write(episode / SETTINGS, {**cfg, "series": name})


def _copy(chosen, source, target, label):
    """Copy files; what they replace moves to videos/.old/. -> ({path: "added", "changed" or "same"}, folder or None)"""
    done, old = {}, None
    for f in chosen:
        src, dest = source / f, target / f
        if dest.exists() and dest.read_bytes() == src.read_bytes():
            done[f] = "same"
            continue
        done[f] = "changed" if dest.exists() else "added"
        if dest.exists():
            old = old or VIDEOS / ".old" / f"{label}-{time.strftime('%Y%m%d-%H%M%S')}"
            (old / f).parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(dest), str(old / f))
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dest)
    return done, old


def empty(name):
    """True while series.md is still as it was created."""
    notes = HOME / name / NOTES
    return not notes.is_file() or notes.read_text(encoding="utf-8").partition("## Episodes")[0] == _start(name).partition("## Episodes")[0]


def _start(name):
    return (SKILLS / "vlow-series" / "starter" / NOTES).read_text(encoding="utf-8").replace("%%TITLE%%", name)


def compare(name, episode):
    """-> {path: "same", "different" or "missing"} for every shared file"""
    out = {}
    for f in files(name):
        own = episode / f
        if f != "script.txt":  # the first lines of a script are only a start
            out[f] = "missing" if not own.is_file() else "same" if own.read_bytes() == (HOME / name / f).read_bytes() else "different"
    return out


def fill(name, dest):
    """Copy the shared files into a new episode."""
    for f in files(name):
        (dest / f).parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(HOME / name / f, dest / f)


def _write(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
