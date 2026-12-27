"""The folder upload/: the texts for each platform (post.md) and the subtitle file. Checks the texts against the limits; it never uploads anything."""
import re

from . import captions, formats, kinds, settings, themes

# platform: {part: most characters}, most hashtags. Sources and dates are in the skill vlow-posting.
LIMITS = {"youtube": ({"title": 100, "description": 5000}, 60), "instagram": ({"caption": 2200}, 5), "tiktok": ({"caption": 2200}, 5)}
SECTIONS = {"YouTube": ("Title", "Description"), "YouTube Shorts": ("Title", "Description"), "Instagram Reels": ("Caption",), "TikTok": ("Caption",)}
HASHTAG = r"(?<![\w&/#])#\w+"
STAMP = r"(?m)^\s*(?:(\d+):)?(\d{1,2}):(\d{2})\b"


def sources(project):
    """Every link in the // notes of the script, in order."""
    notes = [l.strip()[2:] for l in (project / "script.txt").read_text(encoding="utf-8-sig").splitlines() if l.strip().startswith("//")]
    return list(dict.fromkeys(u.rstrip(".,;)") for l in notes for u in re.findall(r"https?://\S+", l)))


def skeleton(project, wide):
    """An empty post.md with the platforms that fit the shape of the video."""
    out = ["<!-- Texts for uploading. Fill in every part, then run the posting command again. Delete a platform you do not use. -->"]
    for name in ("YouTube",) if wide else ("YouTube Shorts", "Instagram Reels", "TikTok"):
        out.append(f"\n# {name}")
        for part in SECTIONS[name]:
            links = "\n".join(sources(project)) if name == "YouTube" and part == "Description" else ""
            out.append(f"\n## {part}\n" + (f"\n{links}\n" if links else ""))
    return "\n".join(out + ["\n# Before posting\n\n- [ ] \n"])


def read(text):
    """-> {platform: {part: text}}. Comments do not count."""
    out, name, part = {}, None, None
    for line in re.sub(r"(?s)<!--.*?-->", "", text).splitlines():
        if head := re.match(r"(#{1,2})\s+(.+?)\s*$", line):
            if head[1] == "#":
                name, part = head[2], None
                out[name] = {}
            elif name:
                part = head[2].lower()
                out[name][part] = ""
        elif name and part:
            out[name][part] += line + "\n"
    return {n: {k: v.strip() for k, v in parts.items()} for n, parts in out.items() if parts}


def chapters(text, total):
    """What is wrong with the chapter list of a YouTube description. No list is fine."""
    at = [int(h or 0) * 3600 + int(m) * 60 + int(s) for h, m, s in re.findall(STAMP, text)]
    if not at:
        return []
    wrong = ["must start at 00:00"] * (at[0] != 0) + ["needs at least three times"] * (len(at) < 3)
    if any(b - a < 10 for a, b in zip(at, at[1:] + [total])):
        wrong.append("needs times in order, at least 10 seconds apart, inside the video")
    return [f"the chapter list {w}" for w in wrong]


def check(posts, total, links):
    """-> (one line per platform, what must be fixed, what to look at)"""
    lines, fix, notes = [], [], []
    for name, parts in posts.items():
        limits, tags = next((v for k, v in LIMITS.items() if k in name.lower()), ({}, None))
        shown = []
        for part, text in parts.items():
            size, most = len(text.encode("utf-16-le")) // 2, limits.get(part)  # an emoji counts as two, the strictest way
            shown.append(f"{part} {size}" + (f"/{most}" if most else ""))
            if not text:
                fix.append(f"{name}: the {part} is empty")
            elif most and size > most:
                fix.append(f"{name}: the {part} is {size - most} character{'s' * (size - most > 1)} too long")
        found = re.findall(HASHTAG, "\n".join(parts.values()))
        lines.append(f"{name}: {', '.join(shown)}, {len(found)} hashtags" + (f"/{tags}" if tags else ""))
        if tags and len(found) > tags:
            fix.append(f"{name}: {len(found)} hashtags, at most {tags}")
        if "youtube" in name.lower():
            fix += [f"{name}: the {p} contains < or >, which YouTube refuses" for p, t in parts.items() if re.search("[<>]", t)]
            fix += [f"{name}: {w}" for w in chapters(parts.get("description", ""), total)]
            missing = [u for u in links if "shorts" not in name.lower() and u not in parts.get("description", "")]
            if missing:
                notes.append(f"{name}: not in the description, but in script.txt as a source: {', '.join(missing)}")
    same = [n for n, p in posts.items() if p.get("caption") and sum(p["caption"] == q.get("caption") for q in posts.values()) > 1]
    if same:
        notes.append(f"{' and '.join(same)} have the same caption")
    return lines, fix, notes


def prepare(project):
    """-> {srt, count, voiced, post, new, lines, fix, notes}"""
    cfg = settings.load(project)
    shape = formats.load(formats.chosen(cfg, themes.load(project, cfg)), kinds.load(cfg.get("type", kinds.DEFAULT)))
    srt, count, voiced, total, note = captions.write(project, cfg)
    post = project / "upload" / "post.md"
    new = not post.exists()
    if new:
        post.write_text(skeleton(project, shape["width"] > shape["height"]), encoding="utf-8")
    lines, fix, notes = check(read(post.read_text(encoding="utf-8")), total, sources(project))
    return {"srt": srt, "count": count, "voiced": voiced, "post": post, "new": new, "lines": lines, "fix": fix, "notes": [note] * bool(note) + notes}
