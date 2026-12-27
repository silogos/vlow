"""Where everything lives. Scripts, video types, tools, themes and formats are in the skill folders; videos are in the user's working folder."""
from pathlib import Path

SKILLS = Path(__file__).resolve().parents[3]
STUDIO = SKILLS / "vlow-studio"
KIT = STUDIO / "scripts" / "kit"
DEFAULTS = STUDIO / "defaults.json"  # defaults for new projects
TOOLS = SKILLS / "vlow-tools" / "tools"
THEMES = SKILLS / "vlow-themes" / "themes"
FORMATS = SKILLS / "vlow-config" / "formats"
BLENDER_KIT = SKILLS / "vlow-blender" / "kit"  # Python modules every Blender script can import
# <repo>/skills -> <repo>, and when copied into an agent's folder: <repo>/.agents/skills or <repo>/.claude/skills -> <repo>.
# When installed for all projects (such as ~/.agents/skills), use the current folder.
WORK = SKILLS.parent.parent if SKILLS.parent.name.startswith(".") else SKILLS.parent
if WORK == Path.home():
    WORK = Path.cwd()


def part(name):
    """A scene part every project can use: <skill>/parts/<name>.html. -> path or None"""
    return next(iter(sorted(SKILLS.glob(f"*/parts/{name}.html"))), None)


def library(name):
    """A JavaScript library shipped with a skill: <skill>/lib/<name>.min.js. -> path or None"""
    return next(iter(sorted(SKILLS.glob(f"*/lib/{name}.min.js"))), None)


def short(path):
    """A readable path for messages."""
    return str(path.relative_to(WORK)) if path.is_relative_to(WORK) else str(path)


def missing_skills():
    """The skills need each other. -> names of skills that were not copied"""
    return [p.parent.name for p in (TOOLS, THEMES, FORMATS) if not p.is_dir()] + ["vlow-type-*"] * (not any(SKILLS.glob("vlow-type-*/type.json")))
