"""Picks the source of timing: the voice if it still matches the script, otherwise an estimate from the text."""
import json
import math

from . import script

FPS = 30


def frame(t):
    return round(math.floor(t * FPS + 0.5) / FPS, 4)


def loudness(project, voiced, mouth):
    """How loud the voice is in every frame of the video, 0..1. Without a voice: from the estimated mouth."""
    if voiced:
        return json.loads((project / "data" / "voice.json").read_text(encoding="utf-8"))["mouth"]
    return [m / 2 for m in mouth]


def clips(project):
    """The voice as sound files with their place in the video: one per sentence. -> [{file, start, dur}], empty when there is no voice"""
    saved = project / "data" / "voice.json"
    voice = json.loads(saved.read_text(encoding="utf-8")) if saved.exists() else {}
    if voice and "clips" not in voice:  # made by an older version of the studio, as one file; the next `voice` run splits it
        voice["clips"] = [{"file": "assets/narration.wav", "start": 0, "dur": voice["total"]}]
    return voice.get("clips", [])


def load(project, force_script=False, tail=script.TAIL, language=script.LANGUAGE):
    """-> (scenes with words/start/dur, total, mouth per frame, uses the voice?, note)"""
    scenes = script.parse(project / "script.txt")
    saved, note, voice = project / "data" / "voice.json", "", None
    lines = [] if force_script else clips(project)
    if lines and all((project / c["file"]).exists() for c in lines):
        voice = json.loads(saved.read_text(encoding="utf-8"))
        if voice["signature"] != script.signature(scenes):
            voice, note = None, "The script changed since the voice was made. The voice is detached; run the voice command to update it."
    if voice:
        times, total = voice["times"], voice["total"]
    else:
        times, total = script.estimate(scenes, language)
    total = math.ceil((total + tail - script.TAIL) * FPS) / FPS

    k = 0
    for s in scenes:
        s["words"] = [w for x in s["sentences"] for w in script.words_of(x)]
        for w in s["words"]:
            w["t0"], w["t1"] = times[k]
            k += 1
    flat = [w for s in scenes for w in s["words"]]
    for i, s in enumerate(scenes):
        s["start"] = 0 if i == 0 else frame(s["words"][0]["t0"] - 0.15)
    for i, s in enumerate(scenes):
        s["dur"] = round((scenes[i + 1]["start"] if i + 1 < len(scenes) else total) - s["start"], 4)

    if voice:
        mouth = [0 if x < 0.12 else 1 if x < 0.45 else 2 for x in voice["mouth"]]
    else:
        mouth = [0] * int(total * FPS)
        for w in flat:  # open and close once per syllable
            n = script.syllables(w["w"], language)
            for f in range(int(w["t0"] * FPS), min(len(mouth), int(w["t1"] * FPS) + 1)):
                p = (f / FPS - w["t0"]) / (w["t1"] - w["t0"])
                if 0 <= p < 1:
                    mouth[f] = 2 if 0.25 <= p * n % 1 < 0.7 else 1
    for w_scene in scenes:  # global time -> scene time
        for w in w_scene["words"]:
            w["t0"], w["t1"] = round(max(0, w["t0"] - w_scene["start"]), 3), round(w["t1"] - w_scene["start"], 3)
    return scenes, round(total, 4), mouth, bool(voice), note
