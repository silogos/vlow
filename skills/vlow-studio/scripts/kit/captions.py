"""Subtitle file for uploading: what is said and when, from the script and the word times. Standard .srt, plain UTF-8."""
from . import script, timing

LINE, LINES = 42, 2  # characters per line, lines per subtitle
SHORTEST, GAP, HOLD = 1.0, 0.04, 0.6  # seconds: a subtitle stays at least this long, space to the next, and how long it may stay after its last word


def _wrap(words):
    """Two lines of about the same length, or one. -> text"""
    text = " ".join(words)
    if len(text) <= LINE:
        return text
    cut = min(range(1, len(words)), key=lambda i: max(len(" ".join(words[:i])), len(" ".join(words[i:])))) if len(words) > 1 else 0
    return "\n".join(" ".join(x) for x in (words[:cut], words[cut:]) if x)


def _split(blocks):
    """The subtitle blocks of one sentence, joined as long as they fit in two lines. A block that is too long is cut between words."""
    out = []
    for block in blocks:
        size = len(" ".join(w["w"] for w in out[-1] + block)) if out else 0
        fits = out and size <= (LINE if out[-1][-1]["w"].rstrip("\"')")[-1:] in tuple(".?!") else LINE * LINES - 6)  # a new sentence starts a new subtitle, unless both are short
        if fits:
            out[-1] = out[-1] + block
            continue
        out.append([])
        for w in block:
            if out[-1] and len(" ".join(x["w"] for x in out[-1] + [w])) > LINE * LINES - 6:
                out.append([])
            out[-1].append(w)
    return out


def cues(scenes, total):
    """-> [(start, end, text)] in seconds of the whole video"""
    rows = []
    for s in scenes:
        for x in s["sentences"]:
            rows += [(s["start"] + b[0]["t0"], s["start"] + b[-1]["t1"], _wrap([w["w"] for w in b])) for b in _split(x["blocks"])]
    out = []
    for i, (start, end, text) in enumerate(rows):
        limit = rows[i + 1][0] - GAP if i + 1 < len(rows) else total
        out.append((start, max(start + 0.1, min(limit, max(end + HOLD, start + SHORTEST))), text))
    return out


def _clock(t):
    ms = round(t * 1000)
    return f"{ms // 3600000:02d}:{ms // 60000 % 60:02d}:{ms // 1000 % 60:02d},{ms % 1000:03d}"


def write(project, cfg):
    """-> (file, number of subtitles, whether the times come from the voice, length of the video, note)"""
    scenes, total, _, voiced, note = timing.load(project, cfg["voice"] is False, cfg.get("ending", script.TAIL), cfg["language"])
    rows = cues(scenes, total)
    out = project / "upload" / f"subtitles.{cfg['language']}.srt"
    out.parent.mkdir(exist_ok=True)
    out.write_text("\n".join(f"{i}\n{_clock(a)} --> {_clock(b)}\n{text}\n" for i, (a, b, text) in enumerate(rows, 1)), encoding="utf-8", newline="\n")
    return out, len(rows), voiced, total, note
