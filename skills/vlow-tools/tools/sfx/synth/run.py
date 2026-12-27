"""Short sounds from formulas. The noise uses a fixed seed, so the result is always the same."""
import array
import json
import math
import random
import sys
import wave

RATE = 48000
TAU = 2 * math.pi


def tone(seconds, freq, env, harmonics=((1, 1),)):
    """freq(p) and env(t, p): p = 0..1 along the sound"""
    n, phase, out = int(seconds * RATE), 0.0, []
    for i in range(n):
        p = i / n
        phase += TAU * freq(p) / RATE
        out.append(env(i / RATE, p) * sum(a * math.sin(k * phase) for k, a in harmonics))
    return out


def noise(seconds, cutoff, env):
    rnd, n, low, slow, out = random.Random(7), int(seconds * RATE), 0.0, 0.0, []
    for i in range(n):
        p = i / n
        k = 1 - math.exp(-TAU * cutoff(p) / RATE)
        low += k * (rnd.uniform(-1, 1) - low)
        slow += 0.15 * k * (low - slow)
        out.append(env(i / RATE, p) * (low - slow))
    return out


def layer(*parts):
    """(start in seconds, samples)"""
    out = [0.0] * max(int(t * RATE) + len(s) for t, s in parts)
    for t, s in parts:
        for i, x in enumerate(s, int(t * RATE)):
            out[i] += x
    return out


def hit(decay, attack=0.002):
    return lambda t, p: min(1, t / attack) * math.exp(-t / decay) * min(1, (1 - p) * 10)


def bell(freq, seconds=0.7):
    return tone(seconds, lambda p: freq, hit(0.18, 0.003), ((1, 1), (2, 0.35), (3.01, 0.15)))


SOUNDS = {
    "click": lambda: tone(0.05, lambda p: 2100, hit(0.007, 0.0005)),
    "tap": lambda: tone(0.22, lambda p: 150 - 80 * p ** 0.4, hit(0.05)),
    "pop": lambda: tone(0.14, lambda p: 840 - 330 * p ** 0.4, hit(0.035)),
    "whoosh": lambda: noise(0.45, lambda p: 500 + 5000 * p, lambda t, p: math.sin(math.pi * p) ** 2),
    "ding": lambda: bell(1320),
    "chime": lambda: layer((0, bell(1047, 0.8)), (0.08, bell(1319, 0.8)), (0.16, bell(1568, 0.8))),
    # comedy
    "boing": lambda: tone(0.55, lambda p: 190 + 130 * p + 55 * math.sin(TAU * 9 * p) * (1 - p), hit(0.2), ((1, 1), (2, 0.4), (3, 0.15))),
    "fall": lambda: tone(0.8, lambda p: 1250 - 950 * p, lambda t, p: min(1, t / 0.03) * min(1, (1 - p) * 8) * 0.8),
    "crash": lambda: layer((0, noise(0.35, lambda p: 5200 - 4600 * p, hit(0.07, 0.001))), (0, tone(0.35, lambda p: 120 - 70 * p, hit(0.09)))),
    "crumble": lambda: layer(*((0.075 * i, tone(0.12, lambda p, f=f: f - f * 0.35 * p, hit(0.03))) for i, f in enumerate((620, 470, 700, 390, 520, 310, 240)))),
    "chew": lambda: layer(*((0.17 * i, noise(0.11, lambda p: 2600 - 1700 * p, hit(0.03, 0.004))) for i in range(4))),
    "crickets": lambda: layer(*((0.55 * k + 0.045 * i, tone(0.035, lambda p: 4300, lambda t, p: math.sin(math.pi * p))) for k in range(2) for i in range(4))),
    "wrong": lambda: tone(0.24, lambda p: 105, lambda t, p: min(1, t / 0.005) * min(1, (1 - p) * 6), ((1, 1), (3, 0.4), (5, 0.2))),
}

req = json.load(sys.stdin)
if req["prompt"] not in SOUNDS:
    sys.exit(f"unknown sound \"{req['prompt']}\". Choices: {', '.join(SOUNDS)}")
data = SOUNDS[req["prompt"]]()
top = max(map(abs, data))
pcm = array.array("h", (int(x / top * 26000) for x in data))
if sys.byteorder == "big":
    pcm.byteswap()
with wave.open(req["out"], "wb") as f:
    f.setnchannels(1); f.setsampwidth(2); f.setframerate(RATE)
    f.writeframes(pcm.tobytes())
