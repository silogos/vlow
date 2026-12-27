"""Themes: video size, colours, fonts, corners and background pattern. One theme = themes/<name>.json in the vlow-themes skill, or theme.json in the project folder."""
import json
import re

from . import formats
from .paths import THEMES

ROOT = THEMES
COLORS = ("background", "card", "tile", "code", "line", "text", "text-2", "on-accent-1", "on-accent-2", "accent-1", "accent-1-text", "accent-1-background",
          "accent-2", "accent-2-text", "accent-2-background")
KEYS = ("about", "format", "colors", "font", "font_code", "radius", "pattern", "pattern_strength", "shadow", "glow")
PATTERNS = ("water", "dots", "lines", "grid", "plain")
# (text, base): pairs actually used by the layouts and components
PAIRS = [("text", "background"), ("text", "card"), ("text", "tile"), ("text", "code"), ("text-2", "card"), ("text-2", "tile"),
         ("accent-1-text", "background"), ("accent-1-text", "card"), ("accent-1-text", "tile"), ("accent-1-text", "accent-1-background"),
         ("accent-2-text", "background"), ("accent-2-text", "card"), ("accent-2-text", "tile"), ("accent-2-text", "code"), ("accent-2-text", "accent-2-background"),
         ("accent-1-text", "code"), ("on-accent-1", "accent-1"), ("on-accent-2", "accent-2")]


class ThemeError(Exception):
    pass


def names():
    return sorted(p.stem for p in ROOT.glob("*.json"))


def _light(hex_color):
    rgb = [int(hex_color[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in rgb)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((_light(a), _light(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


def validate(theme, where):
    colors, errors = theme.get("colors", {}), []
    for c in COLORS:
        if not re.fullmatch(r"#[0-9A-Fa-f]{6}", str(colors.get(c, ""))):
            errors.append(f"colour \"{c}\" is required, written like #1A2B3C")
    errors += [f"unknown colour \"{c}\"" for c in colors if c not in COLORS]
    errors += [f"unknown key \"{k}\"" + (f", did you mean colors.{k}?" if k in COLORS else f". Known keys: {', '.join(KEYS)}") for k in theme if k not in KEYS]
    if theme.get("pattern", "plain") not in PATTERNS:
        errors.append(f"pattern must be one of: {', '.join(PATTERNS)}")
    for k in ("font", "font_code"):
        if not isinstance(theme.get(k), str) or not re.fullmatch(r"[A-Za-z0-9 ]+", theme[k]):
            errors.append(f"{k} must be a font name")
    try:
        formats.size(theme.get("format", formats.DEFAULT))
    except formats.FormatError as e:
        errors.append(str(e))
    if not isinstance(theme.get("radius"), int) or not 0 <= theme["radius"] <= 60:
        errors.append("radius must be a number from 0 to 60")
    for k in ("pattern_strength", "shadow", "glow"):
        v = theme.get(k, 0)
        if isinstance(v, bool) or not isinstance(v, (int, float)) or not 0 <= v <= 1:
            errors.append(f"{k} must be a number from 0 to 1")
    if not errors:
        for a, b in PAIRS:
            ratio = contrast(colors[a], colors[b])
            if ratio < 4.5:
                errors.append(f"text \"{a}\" on \"{b}\" is hard to read (contrast {ratio:.1f}, at least 4.5)")
    if errors:
        raise ThemeError(f"theme {where}:\n  " + "\n  ".join(errors))
    return theme


def load(project, cfg):
    own = project / "theme.json"
    if own.exists() and not cfg.get("theme"):
        path = own
    else:
        name = cfg.get("theme", "dark-tech")
        if name not in names():
            raise ThemeError(f"there is no theme \"{name}\". Choices: {', '.join(names())}")
        path = ROOT / f"{name}.json"
    return {"name": path.stem, **validate(json.loads(path.read_text(encoding="utf-8")), path.name)}


def css(theme):
    out = [f"--{k}: {v};" for k, v in theme["colors"].items()]
    return " ".join(out + [f'--font: "{theme["font"]}", sans-serif;', f'--font-code: "{theme["font_code"]}", monospace;', f"--radius: {theme['radius']}px;", f"--radius-inner: {min(30, round(theme['radius'] * 0.8))}px;"])


def js(theme):
    """Colours for GSAP tweens: C.accent2Text, C.accent1, and so on."""
    return json.dumps({re.sub(r"-(\w)", lambda m: m[1].upper(), k): v for k, v in theme["colors"].items()})
