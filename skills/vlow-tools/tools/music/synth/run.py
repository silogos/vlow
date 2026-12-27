"""Soft chords + plucks, a 16-second loop that fades out at the end."""
import array
import json
import math
import sys
import wave

RATE, BAR = 24000, 4.0
CHORDS = {"calm": [(57, 60, 64), (53, 57, 60), (48, 55, 64), (55, 59, 62)], "playful": [(48, 52, 55), (53, 57, 60), (55, 59, 62), (48, 52, 55)], "bright": [(48, 55, 64), (55, 59, 62), (57, 60, 64), (53, 57, 60)]}

req = json.load(sys.stdin)
mood = req.get("prompt", "calm")
if mood not in CHORDS:
    sys.exit(f"unknown music \"{mood}\". Choices: {', '.join(CHORDS)}")
n = int(BAR * RATE)
loop = [0.0] * (n * 4)


def add(start, seconds, note, gain, env):
    step = 2 * math.pi * 440 * 2 ** ((note - 69) / 12) / RATE
    for i in range(int(seconds * RATE)):  # the tail wraps to the start of the loop, so there is no click
        loop[(start + i) % len(loop)] += gain * env(i / RATE) * (math.sin(step * i) + 0.2 * math.sin(2 * step * i))


PLUCKS = [0, 2, 1, 2, 0, 1, 2, 1]  # playful plucks: which chord note on each half beat
for b, chord in enumerate(CHORDS[mood]):
    if mood == "playful":  # short bass and chords in turn, 120 beats per minute
        for k in range(8):
            t0 = b * n + int(k * 0.5 * RATE)
            add(t0, 0.3, chord[0 if k % 4 == 0 else 2] - 12, 0.3, lambda t: min(1, t / 0.004) * math.exp(-t / 0.09))
            for note in chord:
                add(t0 + int(0.25 * RATE), 0.2, note + 12, 0.09, lambda t: min(1, t / 0.004) * math.exp(-t / 0.05))
            if (b * 8 + k) % 7 != 6:
                add(t0, 0.3, chord[PLUCKS[k]] + 24, 0.13, lambda t: min(1, t / 0.004) * math.exp(-t / 0.07))
        continue
    for note in chord:
        add(b * n, BAR + 1, note, 0.16, lambda t: min(1, t / 1.0, (BAR + 1 - t) / 1.0))
    add(b * n, BAR, chord[0] - 12, 0.2, lambda t: min(1, t / 0.05, (BAR - t) / 0.5))
    for k in range(8):
        add(b * n + int(k * BAR / 8 * RATE), 0.9, chord[(k * 2) % 3] + 12 * (1 + k % 2), 0.1, lambda t: min(1, t / 0.005) * math.exp(-t / 0.25))

top, total, fade = max(map(abs, loop)), int(req["seconds"] * RATE), 2 * RATE
pcm = array.array("h", (int(loop[i % len(loop)] / top * 22000 * min(1, i / RATE, (total - i) / fade)) for i in range(total)))
if sys.byteorder == "big":
    pcm.byteswap()
with wave.open(req["out"], "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
    f.writeframes(pcm.tobytes())
