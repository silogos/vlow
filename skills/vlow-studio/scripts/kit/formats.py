"""Video format = screen size: a name in formats/<name>.json (skill vlow-config) or a custom "WIDTHxHEIGHT". The video type places each part in that format (layout.json).

Parts with a native size are always designed at that size and then scaled.
That way the same scene works in every format.
"""
import json
import math
import re

from .paths import FORMATS

ROOT = FORMATS
DEFAULT = "vertical"
SCALED, BOX = ("left", "top", "scale"), ("left", "top", "width", "height", "size")


class FormatError(Exception):
    pass


def names():
    return sorted(p.stem for p in ROOT.glob("*.json"))


def _number(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def chosen(cfg, theme):
    """Size is written in the theme. "format" in video.json is only for a video that should differ from its theme."""
    return cfg.get("format") or theme.get("format") or DEFAULT


def size(name):
    """A format name, or a custom size such as "1200x1500"."""
    free = re.fullmatch(r"(\d+)x(\d+)", str(name))
    if free:
        data = {"width": int(free[1]), "height": int(free[2])}
    elif name in names():
        data = json.loads((ROOT / f"{name}.json").read_text(encoding="utf-8"))
    else:
        raise FormatError(f"there is no format \"{name}\". Choices: {', '.join(names())}, or a custom size such as 1200x1500")
    if not all(isinstance(data.get(k), int) and 480 <= data[k] <= 3840 and data[k] % 2 == 0 for k in ("width", "height")):
        raise FormatError(f"format {name}: width and height must be even numbers, 480 to 3840")
    bad = [k for k in data if k not in ("about", "width", "height")]
    if bad:
        raise FormatError(f"format {name}.json: unknown key \"{bad[0]}\". Positions belong in layout.json of the vlow-type-* skill")
    return {"name": name, **data}


def _fit(kind, w, h):
    """Layout for a size missing from layout.json: take the format with the closest shape, scale it, then centre it."""
    known = [f for f in (size(n) for n in kind["layout"] if n in names())]
    base = min(known, key=lambda f: (abs(math.log(w * f["height"] / h / f["width"])), abs(f["width"] - w)))
    s = min(w / base["width"], h / base["height"])
    dx, dy, parts = (w - base["width"] * s) / 2, (h - base["height"] * s) / 2, {}
    for part, box in kind["layout"][base["name"]].items():
        native = kind["parts"].get(part)
        tall = native[1] * box["scale"] if native else box["height"]
        floor = box["top"] + tall >= base["height"] - 1  # what stands on the bottom edge stays there
        parts[part] = {**{k: round(v * s, 4) if _number(v) else v for k, v in box.items()}, "left": round(box["left"] * s + dx, 2),
                       "top": round(h - tall * s if floor else box["top"] * s + dy, 2)}
        if not native:
            parts[part]["size"] = round(box["size"] * s)
    return parts


def load(name, kind):
    """Screen size + position of each part for this video type."""
    f, where = size(name), f"{kind['dir'].name}/layout.json"
    (w, h), errors = (f["width"], f["height"]), []
    parts = kind["layout"][name] if name in kind["layout"] else _fit(kind, w, h)
    errors += [f"unknown part \"{p}\"" for p in parts if p not in kind["parts"]]
    for part, native in kind["parts"].items():
        keys, box = SCALED if native else BOX, dict(parts.get(part) or {})
        align = box.pop("align", "left")
        if set(box) != set(keys) or not all(_number(v) for v in box.values()) or align not in ("left", "center"):
            errors.append(f"{part} needs numbers for: {', '.join(keys)}" + ("" if native else ", and align left or center if needed"))
            continue
        if min(v for k, v in box.items() if k not in ("left", "top")) <= 0:
            errors.append(f"the size of {part} must be above 0")
        bw, bh = (native[0] * box["scale"], native[1] * box["scale"]) if native else (box["width"], box["height"])
        if box["left"] < 0 or box["top"] < 0 or box["left"] + bw > w + 1 or box["top"] + bh > h + 1:
            errors.append(f"{part} leaves the {w}x{h} screen: it reaches {box['left'] + bw:.0f}x{box['top'] + bh:.0f}")
        f[part] = {**box, "align": align, "width": round(bw), "height": round(bh)}
    if errors:
        raise FormatError(f"{where}, format {name}:\n  " + "\n  ".join(errors))
    return f


def slots(part, box):
    """title.left -> %%TITLE_LEFT%%, and so on."""
    return {f"{part}_{k}".upper(): v for k, v in box.items()}


def clear(f, kind, words, full=False):
    """[left, top, right, bottom] of the picture that no words, and on a tall phone screen no app buttons, cover. In pixels of the picture, or of the screen for <full>."""
    w, h = f["width"], f["height"]
    if full:
        x, y, scale, (pw, ph) = 0, 0, 1, (w, h)
    else:
        pw, ph = kind["visual"]
        part = min((p for p, n in kind["parts"].items() if n), key=lambda p: abs(kind["parts"][p][0] - pw) + abs(kind["parts"][p][1] - ph))
        x, y, scale = f[part]["left"], f[part]["top"], f[part]["scale"]
    tall = h / w > 1.6
    seen = [max(x, 0), max(y, h * 0.151 if tall else 0), min(x + pw * scale, w), min(y + ph * scale, h * 0.65 if tall else h)]
    left, top = words["left"], words["top"]
    right, bottom = left + words["width"], top + words["height"]
    if left < seen[2] and right > seen[0] and top < seen[3] and bottom > seen[1]:  # the largest strip beside, above or below the words
        a, b, c, d = seen
        seen = max(([a, b, c, top], [a, bottom, c, d], [a, b, left, d], [right, b, c, d]), key=lambda s: max(0, s[2] - s[0]) * max(0, s[3] - s[1]))
    gap = 0.03 * ph
    return [round(v) for v in ((seen[0] - x) / scale, (seen[1] - y) / scale + gap, (seen[2] - x) / scale, (seen[3] - y) / scale - gap)]


def values(f, kind):
    """Values for the templates in the vlow-type-* skills and kit/index.html"""
    w, h = f["width"], f["height"]
    known = {(1080, 1920): "portrait", (1920, 1080): "landscape", (1080, 1080): "square"}.get((w, h))
    out = {"W": w, "H": h, "RESOLUTION": f' data-resolution="{known}"' if known else "", "GLOW_R": round(900 * math.hypot(w, h) / 2203)}
    for part in kind["parts"]:
        out.update(slots(part.replace("-", "_"), f[part]))
    return out
