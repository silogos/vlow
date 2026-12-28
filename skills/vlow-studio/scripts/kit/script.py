"""Reads script.txt (the script) and estimates the time of every word.

Script format:
  # hook            starts the scene "hook"
  one line          one sentence
  a|b               splits a sentence into subtitle blocks
  empty line        a longer pause
  (pause 1.2)       extra pause in seconds before the next sentence
  (pause between scenes 0.3)   on top of the script: silence between two scenes, instead of the usual 0.75
  *word*  _word_    keywords in accent 1 / accent 2 (may span several words)
  // note           ignored
"""
import hashlib
import json
import re
import unicodedata

LEAD, GAP, PARA, TAIL = 0.4, 0.35, 0.4, 2.0  # seconds: lead-in, between sentences, extra between paragraphs, ending
WORD, COMMA = 0.05, 0.2  # estimated speaking pace: extra per word, and per punctuation mark
SYLLABLE = {"en": 0.2, "id": 0.175}  # seconds per syllable; other languages use the first
LANGUAGE = "en"


class ScriptError(Exception):
    pass


def _parse_block(text, line_no):
    words, color = [], ""
    for token in text.split():
        opening = re.match(r"^([\"'(]*)([*_])(?=.)", token)
        if opening and not color:
            color = "k" if opening[2] == "*" else "g"
            token = opening[1] + token[opening.end():]
        mark = {"k": "*", "g": "_"}.get(color)
        closing = re.search(rf"{re.escape(mark)}([.,?!:;\"')]*)$", token) if mark else None
        if closing:
            token = token[:closing.start()] + closing[1]
        if not token:
            raise ScriptError(f"line {line_no}: colour mark without a word")
        words.append({"w": token, "c": color})
        if closing:
            color = ""
    if color:
        raise ScriptError(f"line {line_no}: colour mark not closed in \"{text.strip()}\"")
    if not words:
        raise ScriptError(f"line {line_no}: empty subtitle block (check the | marks)")
    return words


def parse(path):
    """-> [{id, sentences: [{text, para, blocks: [[{w, c}]]}]}]"""
    scenes, para, extra, cut = [], False, 0, None
    for no, line in enumerate(path.read_text(encoding="utf-8-sig").splitlines(), 1):
        line = line.strip()
        if line.startswith("//"):
            continue
        if not line:
            para = True
            continue
        rest = re.fullmatch(r"\(pause between scenes\s+(\d+(?:[.,]\d+)?)\)", line)
        if rest:
            cut = float(rest[1].replace(",", "."))
            if scenes or not 0.15 <= cut <= 10:
                raise ScriptError(f"line {no}: (pause between scenes ...) goes before the first scene and must be 0.15 to 10 seconds")
            continue
        rest = re.fullmatch(r"\(pause\s+(\d+(?:[.,]\d+)?)\)", line)
        if rest:
            if not scenes or not scenes[-1]["sentences"]:
                raise ScriptError(f"line {no}: (pause ...) goes after a sentence")
            extra = float(rest[1].replace(",", "."))
            if not 0 < extra <= 10:
                raise ScriptError(f"line {no}: a pause must be above 0 and at most 10 seconds")
            continue
        if line.startswith("#"):
            sid = line[1:].strip()
            if not re.fullmatch(r"[a-z][a-z0-9-]*", sid):
                raise ScriptError(f"line {no}: the scene name \"{sid}\" may only use lowercase letters, digits and hyphens")
            if sid in ("root", "main", "background", "avatar", "music") or re.fullmatch(r"(sfx|voice)-\d+", sid) or any(s["id"] == sid for s in scenes):
                raise ScriptError(f"line {no}: the scene name \"{sid}\" is already taken")
            scenes.append({"id": sid, "sentences": []})
            para = True
            continue
        if not scenes:
            raise ScriptError(f"line {no}: write a scene name first, such as \"# hook\"")
        blocks = [_parse_block(b, no) for b in line.split("|")]
        text = " ".join(w["w"] for b in blocks for w in b)
        if cut is not None and not scenes[-1]["sentences"]:  # the first sentence of a scene
            para = round(cut - GAP + extra, 3)
        elif extra:
            para = round(extra + (PARA if para else 0), 3)
        # para: False, True (empty line), or the seconds that come on top of GAP
        scenes[-1]["sentences"].append({"text": text, "para": para, "blocks": blocks})
        para, extra = False, 0
    if not scenes:
        raise ScriptError("the script is empty")
    if extra:
        raise ScriptError("the pause after the last sentence is set with \"ending\" in video.json")
    for s in scenes:
        if not s["sentences"]:
            raise ScriptError(f"scene \"{s['id']}\" has no sentence yet")
    return scenes


def sentences(scenes):
    return [s for scene in scenes for s in scene["sentences"]]


def pause(sentence):
    """Seconds of silence before this sentence"""
    p = sentence["para"]
    return GAP + (PARA if p is True else p or 0)


def words_of(sentence):
    return [w for b in sentence["blocks"] for w in b]


def signature(scenes):
    """Changes only when speech, pauses or scene division change. Colours and subtitle breaks do not count."""
    data = [[s["id"], [[x["text"], x["para"]] for x in s["sentences"]]] for s in scenes]
    return hashlib.sha256(json.dumps(data, ensure_ascii=False).encode()).hexdigest()[:16]


# ---------- syllable estimate ----------
ONES = {"en": "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen seventeen eighteen nineteen".split(),
        "id": "nol satu dua tiga empat lima enam tujuh delapan sembilan".split()}
TENS = "twenty thirty forty fifty sixty seventy eighty ninety".split()


def _spell_en(n):
    if n < 20: return ONES["en"][n]
    if n < 100: return TENS[n // 10 - 2] + (" " + ONES["en"][n % 10] if n % 10 else "")
    size, name = next(x for x in ((10**9, "billion"), (10**6, "million"), (1000, "thousand"), (100, "hundred")) if n >= x[0])
    head, rest = divmod(n, size)
    return f"{_spell_en(head)} {name}" + (" " + _spell_en(rest) if rest else "")


def _spell_id(n):
    if n < 10: return ONES["id"][n]
    if n < 12: return ("sepuluh", "sebelas")[n - 10]
    if n < 20: return ONES["id"][n - 10] + " belas"
    size, name = next(x for x in ((10**9, "miliar"), (10**6, "juta"), (1000, "ribu"), (100, "ratus"), (10, "puluh")) if n >= x[0])
    head, rest = divmod(n, size)
    lead = "se" + name if head == 1 and size in (100, 1000) else f"{_spell_id(head)} {name}"
    return lead + (" " + _spell_id(rest) if rest else "")


# language: (number -> words, thousands mark, decimal mark, "point", "percent"). Numbers in other languages are counted as in English.
NUMBERS = {"en": (_spell_en, ",", ".", "point", "percent"), "id": (_spell_id, ".", ",", "koma", "persen")}


def syllables(word, language=LANGUAGE):
    """Estimated syllables. Numbers are counted the way they are read aloud."""
    language = language.split("-")[0]
    spell, group, point, point_word, percent = NUMBERS.get(language, NUMBERS["en"])
    digits = ONES.get(language, ONES["en"])
    core = word.strip(".,?!:;\"'()").lower()
    suffix = f" {percent}" if core.endswith("%") else ""
    core = core.rstrip("%")
    if re.fullmatch(rf"\d{{1,3}}({re.escape(group)}\d{{3}})+|\d+", core):
        core = spell(int(core.replace(group, "")))
    elif re.fullmatch(rf"\d+{re.escape(point)}\d+", core):
        whole, frac = core.split(point)
        core = f"{spell(int(whole))} {point_word} " + " ".join(digits[int(d)] for d in frac)
    core += suffix
    if language == "id":
        return max(1, len(re.findall(r"[aiueo]", core)))
    if language == "en":
        return max(1, sum(max(1, len(re.findall(r"[aeiouy]+", re.sub(r"(?<=[^aeiouyl])e(?=s?$)", "", w)))) for w in core.split()))
    plain = "".join(c for c in unicodedata.normalize("NFD", core) if not unicodedata.combining(c))
    wide = len(re.findall(r"[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]", core))  # Chinese, Japanese, Korean: one per character
    return max(1, wide or len(re.findall(r"[aeiouy]+", plain)) or round(len(core) / 2.5))


def weight(word, language=LANGUAGE):
    return WORD + SYLLABLE.get(language.split("-")[0], SYLLABLE["en"]) * syllables(word, language)


def estimate(scenes, language=LANGUAGE):
    """Time [t0, t1] of every word from the text alone, used before there is a voice. -> (times, total)"""
    t, times = LEAD, []
    for i, s in enumerate(sentences(scenes)):
        if i:
            t += pause(s)
        for w in words_of(s):
            d = weight(w["w"], language)
            times.append([round(t, 3), round(t + d, 3)])
            t += d + (COMMA if w["w"][-1] in ",:.?!" else 0)
    return times, round(times[-1][1] + TAIL, 3)
