"""The thumbnail (cover): one still picture that belongs to a video, saved as thumbnail.png or .jpg in the project.

Any tool may make that file. This is one way: thumbnail.html, written like a scene, drawn in the video's theme and size.
"""
import html
import re
import shutil
import struct
import subprocess

from . import formats, settings, themes

ENDINGS = (".png", ".jpg", ".jpeg", ".webp")
PAGE = """<!doctype html>
<html lang="{lang}">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width={w}, height={h}" />
    <style>
      :root {{ {theme} }}
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ width: {w}px; height: {h}px; overflow: hidden; }}
      #root {{ position: relative; overflow: hidden; width: {w}px; height: {h}px; background: var(--background); color: var(--text); font-family: var(--font); }}
    </style>
  </head>
  <body>
    <div id="root" data-composition-id="thumbnail" data-start="0" data-duration="1" data-width="{w}" data-height="{h}">
{body}
    </div>
    <script>window.__timelines = {{ thumbnail: {{ duration: () => 1, seek() {{}}, pause() {{}}, time: () => 0 }} }};</script>
  </body>
</html>
"""
SKELETON = """<style>
  #thumbnail-text {{ position: absolute; left: {left}px; top: {top}px; width: {width}px; font-weight: 900; font-size: {size}px; line-height: 1.02; letter-spacing: -0.03em; }}
  #thumbnail-text b {{ color: var(--accent-1-text); }}
</style>
<!-- One picture, at most four words. A picture: <img src="assets/visual/name.png" alt=""> -->
<div id="thumbnail-text">{title}</div>
"""


class ThumbnailError(Exception):
    pass


def finished(project):
    """The finished thumbnail, whatever made it. -> path or None"""
    return next((p for p in (project / f"thumbnail{e}" for e in ENDINGS) if p.exists()), None)


def shape(cfg, project):
    """-> (theme, width, height, scale): drawn at the size of the video, saved twice as large when that stays within 4K"""
    theme = themes.load(project, cfg)
    size = formats.size(formats.chosen(cfg, theme))
    return theme, size["width"], size["height"], 2 if max(size["width"], size["height"]) <= 1920 else 1


def draw(project, snapshot):
    """thumbnail.html -> thumbnail.png. `snapshot(*args)` runs HyperFrames. -> {file, width, height, new, check, previous}"""
    cfg = settings.load(project)
    theme, w, h, scale = shape(cfg, project)
    source, out, cache = project / "thumbnail.html", project / "thumbnail.png", project / ".cache"
    new, done = not source.exists(), finished(project)
    if new and done:
        raise ThumbnailError(f"{done.name} was made with another tool, and there is no thumbnail.html to draw. It is left as it is")
    if new:
        margin = round(min(w, h) * 0.07)
        source.write_text(SKELETON.format(title=html.escape(str(cfg.get("title", project.name))), left=margin, top=round(h * (0.3 if h > w else 0.2)),
                                          width=round(w * (0.55 if w > h else 1) - margin * (1 if w > h else 2)), size=round(min(w, h) * 0.14)), encoding="utf-8")
    body = re.sub(r"(?s)<!--.*?-->", "", source.read_text(encoding="utf-8"))
    if "{{" in body:
        raise ThumbnailError("thumbnail.html takes no {{...}}. Write the path of a picture itself, such as assets/visual/name.png")
    for file in dict.fromkeys(re.findall(r"""["'(](assets/[^"'(){}<>\n]+\.[A-Za-z0-9]+)["')]""", body)):
        if not (project / file).exists():
            raise ThumbnailError(f"thumbnail.html uses {file}, which does not exist")

    page, shot = project / "thumbnail.page.html", cache / "thumbnail" / "at-0s.png"
    shot.unlink(missing_ok=True)
    try:  # next to thumbnail.html, so assets/... works; HyperFrames reads no hidden folders
        page.write_text(PAGE.format(lang=html.escape(cfg["language"]), theme=themes.css(theme), w=w, h=h, body=body), encoding="utf-8")
        r = snapshot(page.name, "--at", "0", "--no-end", "--keep", "--zoom", f"0,0,{w},{h}", "--zoom-scale", str(scale), "--output", str(shot.parent))
    finally:
        page.unlink(missing_ok=True)
    if not shot.exists():
        raise ThumbnailError("HyperFrames made no image:\n  " + "\n  ".join((r.stdout + r.stderr).strip().splitlines()[-8:]))
    got = struct.unpack(">II", shot.read_bytes()[16:24])  # read from the PNG itself
    if got != (w * scale, h * scale):
        raise ThumbnailError(f"HyperFrames made an image of {got[0]}x{got[1]} instead of {w * scale}x{h * scale}")
    previous = None
    if out.exists():
        previous = cache / "thumbnail-previous.png"
        out.replace(previous)
    shutil.copyfile(shot, out)  # a new file with normal permissions; the snapshot is readable by its owner only
    return {"file": out, "width": got[0], "height": got[1], "new": new, "previous": previous, "check": check(out, cache / "thumbnail-check.png", w, h)}


def check(image, out, w, h):
    """The thumbnail with the places apps cover or cut off, next to one as small as in a list. -> path, or None without FFmpeg"""
    if not shutil.which("ffmpeg"):
        return None
    high = 960 if h > w else 540
    wide = round(w / h * high / 2) * 2
    if h > w * 1.25:  # the same limit as the message in studio.py. Home pages and profile grids show only the middle of a tall cover
        keep = round(wide * 1.25)
        mark = f"drawbox=x=0:y={(high - keep) // 2}:w={wide}:h={keep}:color=red:t=3"
    else:  # the length of the video covers the bottom right corner
        mark = f"drawbox=x={round(wide * 0.86)}:y={round(high * 0.86)}:w={round(wide * 0.14)}:h={round(high * 0.14)}:color=red:t=3"
    small = 136 if h > w else 240
    r = subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(image), "-filter_complex",
                        f"[0]split[a][b];[a]scale={wide}:{high},{mark}[big];[b]scale={small}:-2,pad={small + 40}:{high}:20:20:color=gray[small];[big][small]hstack",
                        "-frames:v", "1", str(out)], capture_output=True)
    return out if r.returncode == 0 else None
