"""Makes the narration sentence by sentence with the chosen tool (tools/voice/). Unchanged sentences come from the cache.

The sentences stay separate files. HyperFrames puts them together: every sentence is a clip of its own on the timeline."""
import array
import hashlib
import json
import math
import re
import shutil
import subprocess
import sys
import wave

from . import tools, script

RATE = 48000
AUDIO = (".wav", ".m4a", ".mp3", ".aiff", ".aif", ".flac", ".ogg", ".opus", ".aac", ".webm")  # what a finished recording may be
HOP = RATE // 100  # 10 ms
SPARE = 0.1  # seconds of silence at the end of every clip: a busy preview may start a clip a little late, and would cut off its last letter. Shorter than script.GAP


class VoiceError(Exception):
    pass


def _to_wav(src, dst):
    if not shutil.which("ffmpeg"):
        raise VoiceError("FFmpeg is not installed (macOS: brew install ffmpeg)")
    r = subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(src), "-ac", "1", "-ar", str(RATE), "-c:a", "pcm_s16le", "-f", "wav", str(dst)], capture_output=True, text=True)
    if r.returncode:
        raise VoiceError(f"cannot read the audio ({src}):\n{r.stderr.strip()[-500:]}")


def read_wav(path):
    with wave.open(str(path)) as f:
        if (f.getnchannels(), f.getsampwidth(), f.getframerate()) != (1, 2, RATE):
            raise VoiceError(f"{path.name} is not mono 16-bit {RATE} Hz")
        data = array.array("h", f.readframes(f.getnframes()))
    if sys.byteorder == "big":
        data.byteswap()
    return data


def loudness(samples):
    """RMS per 10 ms, 0..1 relative to the loud parts."""
    out = []
    for i in range(0, len(samples), HOP):
        part = samples[i:i + HOP]
        out.append((sum(x * x for x in part) / len(part)) ** 0.5)
    ref = sorted(out)[int(len(out) * 0.95)] if out else 0
    return [min(1.0, x / ref) for x in out] if ref else out


def spoken(sentence, replace):
    """The text the engine reads, after the spellings from voice.pronounce are applied. -> one item per word"""
    table = {k.lower(): v for k, v in replace.items()}
    out = []
    for w in script.words_of(sentence):
        m = re.fullmatch(r"(\W*)(.*?)(\W*)", w["w"])
        out.append(m[1] + table.get(m[2].lower(), m[2]) + m[3])
    return out


def read_marks(path):
    """Word times of one recording: [["word", start, end], ...] in seconds"""
    try:
        marks = [[str(w), float(a), float(b)] for w, a, b in json.loads(path.read_text(encoding="utf-8"))]
    except (ValueError, TypeError) as e:
        raise VoiceError(f'recordings/{path.name} must contain [["word", start, end], ...] in seconds ({e})')
    if any(a < 0 or b <= a for _, a, b in marks) or any(p[1] > q[1] for p, q in zip(marks, marks[1:])):
        raise VoiceError(f"recordings/{path.name}: word times must be in order and end after they start")
    return marks


def record_name(sentence):
    text = sentence["text"]
    slug = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")[:32].strip("-")
    return f"{slug}-{hashlib.sha256(text.encode()).hexdigest()[:4]}"


def recording(project, sentence):
    """The finished file for one sentence, from any voice engine or a microphone. -> path or None"""
    return next((p for p in sorted((project / "recordings").glob(record_name(sentence) + ".*")) if p.suffix.lower() in AUDIO), None)


# ---------- word times ----------
def _from_marks(words, marks):
    """Match the engine's word marks to the script's words by letter position."""
    text, spans = "", []
    for w in words:
        spans.append((len(text), len(text) + len(w)))
        text += w + " "
    found, pos = [None] * len(words), 0
    for label, a, b in marks:
        at = text.find(label, pos)
        if at < 0:
            continue
        pos = at + len(label)
        for i, (lo, hi) in enumerate(spans):
            if lo < pos and at < hi:
                found[i] = [found[i][0] if found[i] else a, b]
    return found if all(found) else None


def _match(sentence, words, marks):
    """Word times written with the words the engine reads or, as recordings usually have them, with the words of the script"""
    return _from_marks(words, marks) or _from_marks([w["w"] for w in script.words_of(sentence)], marks)


def _pauses(words, weights, voiced):
    """Pauses in the recording that match punctuation. -> [(index of the word before the pause, position in voiced)]"""
    gaps = [(k, voiced[k] - voiced[k - 1]) for k in range(1, len(voiced)) if voiced[k] - voiced[k - 1] >= 9]  # at least 80 ms of silence
    out, last, done, total = [], 0, 0, sum(weights)
    for i, w in enumerate(words[:-1]):
        done += weights[i]
        if w[-1:] not in ",;:.!?\u2026\u2014":
            continue
        guess = done / total * len(voiced)
        near = [(abs(k - guess) - size, k) for k, size in gaps if k > last and abs(k - guess) < 60]
        if near:
            last = min(near)[1]
            out.append((i, last))
    return out


def _from_loudness(words, level, language):
    """Divide the voiced time by syllable count. Commas and other punctuation are locked to pauses that are really heard."""
    voiced = [i for i, x in enumerate(level) if x > 0.06] or list(range(len(level)))
    weights = [script.weight(w, language) for w in words]
    cuts, out = [(-1, 0), *_pauses(words, weights, voiced), (len(words) - 1, len(voiced))], []
    for (i0, v0), (i1, v1) in zip(cuts, cuts[1:]):
        part, seg = weights[i0 + 1:i1 + 1], voiced[v0:v1]
        total, done = sum(part), 0
        for w in part:
            a = seg[min(len(seg) - 1, int(done / total * len(seg)))]
            done += w
            b = seg[min(len(seg), max(1, round(done / total * len(seg)))) - 1] + 1
            out.append([a / 100, max(a + 5, b) / 100])
    return out


def _rms(values):
    return (sum(x * x for x in values) / len(values)) ** 0.5


def _middle(values):
    return sorted(values)[len(values) // 2]


def problems(clips, language):
    """What a listener would notice, whatever engine made the voice. clips: [(sentence, words, samples, word times or None)] -> [message]"""
    found, seen = [], []
    for s, words, samples, marks in clips:
        name = f'"{s["text"]}"'
        parts = [_rms(samples[i:i + HOP]) for i in range(0, len(samples) - HOP + 1, HOP)]
        if len(parts) < 10:
            found.append(f"{name} is shorter than 0.1 s")
            continue
        top = sorted(parts)[int(len(parts) * 0.95)]
        voiced = [i for i, x in enumerate(parts) if x > 0.06 * top]
        steady = [x for x in parts if x > 0.1 * top]
        hole = max(((b - a, a) for a, b in zip(voiced, voiced[1:])), default=(0, 0))
        seconds, edge = (voiced[-1] - voiced[0] + 1) / 100, HOP // 2  # a whole word rises from silence within 5 ms, also without a pause before it
        if _rms(samples[:edge]) > 0.08 * top:
            found.append(f"{name} starts in the middle of a sound: the first letter may be cut off")
        if _rms(samples[-edge:]) > 0.1 * top:
            found.append(f"{name} stops in the middle of a sound: the last letter may be cut off")
        if hole[0] > 120:
            found.append(f"{name} is silent for {hole[0] / 100:.1f} s in the middle, at {hole[1] / 100:.1f} s")
        if marks and not _match(s, words, marks):
            found.append(f"{name}: the word times saved with it do not match the script, so they are estimated. They say: {' '.join(m[0] for m in marks)}")
        guess = sum(script.weight(w, language) + (script.COMMA if w[-1] in ",:.?!" else 0) for w in words[:-1]) + script.weight(words[-1], language)
        seen.append((name, seconds, seconds / guess, 20 * math.log10(_rms(steady))))
    if len(seen) >= 4:  # compared with the other sentences
        pace, level = _middle([x[2] for x in seen]), _middle([x[3] for x in seen])
        for name, seconds, speed, loud in seen:
            if abs(loud - level) > 4:
                found.append(f"{name} is {abs(loud - level):.0f} dB {'louder' if loud > level else 'quieter'} than the others")
            if not 0.6 < speed / pace < 1.7 and abs(seconds - seconds / speed * pace) > 0.5:
                found.append(f"{name} takes {seconds:.1f} s, about {seconds / speed * pace:.1f} s expected: words may be {'missing' if speed < pace else 'repeated or added'}")
    return found


def speaker(sentence):
    """The mark "*" or "_" if the whole sentence uses it, otherwise None"""
    marks = {w["c"] for w in script.words_of(sentence)}
    return {"k": "*", "g": "_"}.get(marks.pop()) if len(marks) == 1 else None


def options_for(sentence, cfg):
    """Tool options for one sentence, after its speaker's voice is applied"""
    base = {k: v for k, v in cfg.items() if k not in ("pronounce", "speakers")}
    return {**base, **cfg.get("speakers", {}).get(speaker(sentence), {})}


def settings(cfg, scenes):
    data = cfg if not cfg.get("speakers") else [cfg, [speaker(s) for s in script.sentences(scenes)]]
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]


def _save_clip(project, sentence, samples):
    """One sentence as it goes on the timeline, without the silence around it. The name changes with the sound, so a player never keeps an old one. -> path in the project"""
    data = samples + array.array("h", bytes(2 * int(SPARE * RATE)))
    if sys.byteorder == "big":
        data.byteswap()
    raw = data.tobytes()
    file = f"assets/gen/voice-{record_name(sentence)}-{hashlib.sha256(raw).hexdigest()[:8]}.wav"
    if not (project / file).exists():
        (project / file).parent.mkdir(parents=True, exist_ok=True)
        with wave.open(str(project / file), "wb") as f:
            f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
            f.writeframes(raw)
    return file


def make(project, scenes, cfg, language, yes=False):
    """Write one sound file per sentence (assets/gen/voice-*.wav) and data/voice.json. -> (made, from cache, total seconds, what to listen to again)"""
    tool = tools.load("voice", cfg.get("tool", "edge"))
    tools.require(tool)
    cache = project / ".cache" / "voice"
    cache.mkdir(parents=True, exist_ok=True)
    items = script.sentences(scenes)

    source = {}
    if tool["manual"]:
        folder, missing = project / "recordings", []
        folder.mkdir(exist_ok=True)
        for s in items:
            hit = recording(project, s)
            if hit: source[s["text"]] = hit
            else: missing.append(f"  recordings/{record_name(s)}.wav\n      {s['text']}")
        if missing:
            raise VoiceError(f"these recordings are missing. Make them with any voice engine or a microphone ({', '.join(e[1:] for e in AUDIO)}):\n" + "\n".join(missing)
                             + f"\n  The same list as JSON: python3 studio.py needs {project.name} --json")

    jobs = []
    for s in items:
        words = spoken(s, cfg.get("pronounce", {}))
        stamp = options_for(s, cfg)
        if tool["manual"]:
            stamp["file"] = hashlib.sha256(source[s["text"]].read_bytes()).hexdigest()
            if (timing := source[s["text"]].with_suffix(".json")).exists():
                stamp["marks"] = read_marks(timing)
        key = hashlib.sha256(json.dumps([" ".join(words), stamp], sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:20]
        jobs.append((s, words, cache / f"{key}.wav", cache / f"{key}.json"))
    todo = {j[2]: j for j in jobs if not (j[2].exists() and j[3].exists())}
    if todo:
        size = sum(len(" ".join(j[1])) for j in todo.values())
        tools.ask_paid([(tool, f"{len(todo)} sentences, {size} characters")], yes)
    for s, words, wav, info in todo.values():
        print(f"  voice: {s['text']}")
        raw, tmp, marks = wav.with_suffix(f".raw.{tool.get('ext', 'audio')}"), wav.with_suffix(".tmp"), None
        if tool["manual"]:
            _to_wav(source[s["text"]], tmp)
            timing = source[s["text"]].with_suffix(".json")
            marks = read_marks(timing) if timing.exists() else None
        else:
            marks = tools.run(tool, {**options_for(s, cfg), "text": " ".join(words), "out": str(raw)}, project).get("marks")
            _to_wav(raw, tmp)
            raw.unlink()
        tmp.replace(wav)
        info.write_text(json.dumps(marks, ensure_ascii=False), encoding="utf-8")

    # `film` is the whole narration in memory, only to measure how loud it is in every frame
    film, times, clips, placed = array.array("h", bytes(2 * int(script.LEAD * RATE))), [], [], []
    for i, (s, words, wav, info) in enumerate(jobs):
        samples = read_wav(wav)
        level = loudness(samples)
        loud = [j for j, x in enumerate(level) if x > 0.04]
        if not loud:
            raise VoiceError(f"no sound in the sentence: {s['text']}")
        a, b = max(0, loud[0] - 2), min(len(level), loud[-1] + 6)  # drop the silence at both ends
        marks = json.loads(info.read_text(encoding="utf-8"))
        local = (_match(s, words, marks) if marks else None) or _from_loudness(words, level, language)
        clips.append((s, words, samples, marks))
        if i:
            film.extend(array.array("h", bytes(2 * int(script.pause(s) * RATE))))
        base = len(film) / RATE - a / 100
        clip = samples[a * HOP:b * HOP]
        placed.append({"file": _save_clip(project, s, clip), "start": round(len(film) / RATE, 3), "dur": round(len(clip) / RATE + SPARE, 3)})
        film.extend(clip)
        times += [[round(max(0, base + x), 3), round(base + y, 3)] for x, y in local]
    film.extend(array.array("h", bytes(2 * int(script.TAIL * RATE))))
    total = round(len(film) / RATE, 3)

    level = loudness(film)
    frames = [round(max(level[int(f / 30 * 100):int(f / 30 * 100) + 4] or [0]), 2) for f in range(int(total * 30))]
    (project / "data").mkdir(exist_ok=True)
    data = {"signature": script.signature(scenes), "settings": settings(cfg, scenes), "total": total, "clips": placed, "times": times, "mouth": frames}
    (project / "data" / "voice.json").write_text(json.dumps(data), encoding="utf-8")
    used = {c["file"] for c in placed}
    for old in (project / "assets" / "gen").glob("voice-*.wav"):  # sentences that changed or left the script
        if old.relative_to(project).as_posix() not in used:
            old.unlink()
    (project / "assets" / "narration.wav").unlink(missing_ok=True)  # the single file older versions of the studio made
    return len(todo), len(items) - len(todo), total, problems(clips, language)
