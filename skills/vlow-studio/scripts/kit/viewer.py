"""The script the way a viewer gets it, with the questions for a reader who knows nothing (skill vlow-first-viewer).

Only the words, their times and the // Picture: notes are shown. Every other note stays hidden, because it holds the answer.
A type can replace a question with "ask" in its type.json, such as {"ask": {"2": "What is offered?"}}.
"""
import re

from . import kinds, script, settings, timing, voice

LABELS = r"(question|answer|for|source|numbers?|simplified|not checked|picture)"
QUESTIONS = {
    "1": "What was it about? One sentence.",
    "2": "What do you know now that you did not know before? Explain it to a friend in one or two sentences, with the reason why.",
    "3": "Where did you lose the thread, and what caused it? A new word you could guess from the rest does not count. Say \"nowhere\" if you never did.",
    "4": "At which line would you leave, and why? Say \"I would stay\" if that is true.",
    "5": "Which question did it raise and not answer?",
    "6": "Which line would you repeat to somebody?",
}
PROMPT = """You are this viewer: {who}
You are scrolling and this video starts. You know nothing about it.
Below is everything you hear, with the second it starts.{seen}{talk} Read no files and use no tools.
Go through it once, one line at a time. Do not look ahead. Be honest, not kind. Do not suggest improvements.

For each line, the thought in your head, in at most ten words. Write "-" if there is none.
Then answer from memory. Write everything in the language of the video:
{questions}

{text}"""


def _clock(t):
    return f"{int(t) // 60}:{int(t) % 60:02d}"


def prompt(p):
    """-> (what to give the reader, notes for the one who asks)"""
    cfg = settings.load(p)
    scenes, total, *_ = timing.load(p, cfg["voice"] is False, cfg.get("ending", script.TAIL), cfg["language"])
    lines, times = script.sentences(scenes), [s["start"] + w["t0"] for s in scenes for w in s["words"]]
    talk = {voice.speaker(s) for s in lines} == {"*", "_"}
    out, plain, who, seen, at, k = [], [], None, False, 0, 0
    for no, raw in enumerate((p / "script.txt").read_text(encoding="utf-8-sig").splitlines(), 1):
        raw = raw.strip()
        label = re.match(rf"//\s*{LABELS}:\s*(.*)", raw, re.I)
        if label and label[1].lower() == "picture":
            out.append(f"        [{label[2]}]")
            seen = True
        elif label and label[1].lower() == "for":
            who = who or label[2]
        elif raw.startswith("//") and at and not label:
            plain.append(str(no))
        elif raw and not re.match(r"//|#|\(pause\s+\d+(?:[.,]\d+)?\)$", raw):
            s, at = lines[at], at + 1
            out.append(f"{_clock(times[k]):>6}  " + ({"*": "A: ", "_": "B: "}[voice.speaker(s)] if talk else "") + s["text"])
            k += len(script.words_of(s))
    out.append(f"{_clock(total):>6}  (end)")
    ask = {**QUESTIONS, **kinds.load(cfg.get("type", kinds.DEFAULT))["ask"]}
    text = PROMPT.format(who=who or "<who it is for, in a few words>", seen=" [Brackets] are what you see." if seen else "", talk=" A and B are two people talking." if talk else "",
                         questions="\n".join(f"{n}. {q}" for n, q in sorted(ask.items())), text="\n".join(out))
    notes = []
    if not who:
        notes.append("script.txt has no \"// For:\" line. Fill in the first line above, or add the note and run this again.")
    if plain:
        notes.append(f"notes without a label are hidden (line {', '.join(plain)} of script.txt).\n  If one says what is on screen, start it with \"// Picture:\" and run this again.")
    return text, notes
