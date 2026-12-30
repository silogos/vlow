"""Sounds of a race, calculated from the speed of the car: engine, water from the tyres, wind. Needs only Python.
Everything takes functions of the second, the same ones the scene uses, so sound and picture stay together. The result is the same every time.
Usage is in the vlow-realistic skill."""
import array
import math
import os
import random
import wave

RATE = 44100
STEP = 32  # functions of the second are asked once per this many samples, and joined with straight lines


def curve(f, seconds):
    n = int(seconds * RATE); marks = [f(i * STEP / RATE) for i in range(n // STEP + 2)]
    return [marks[i // STEP] + (marks[i // STEP + 1] - marks[i // STEP]) * (i % STEP) / STEP for i in range(n)]


def band(x, hz, q):
    """Let through only what lies around hz; a larger q is narrower."""
    w = 2 * math.pi * hz / RATE; a = math.sin(w) / (2 * q); b0, a1, a2 = a / (1 + a), -2 * math.cos(w) / (1 + a), (1 - a) / (1 + a)
    x1 = x2 = y1 = y2 = 0.0; out = []
    for v in x:
        y = b0 * (v - x2) - a1 * y1 - a2 * y2; x2, x1, y2, y1 = x1, v, y1, y; out.append(y)
    return out


def low(x, hz):
    """Take away what is above hz. hz may be a list with one value per sample."""
    k = [1 - math.exp(-2 * math.pi * h / RATE) for h in hz] if isinstance(hz, list) else [1 - math.exp(-2 * math.pi * hz / RATE)] * len(x)
    y = 0.0; out = []
    for v, c in zip(x, k):
        y += c * (v - y); out.append(y)
    return out


def noise(n, seed):
    r = random.Random(seed); return [r.uniform(-1, 1) for _ in range(n)]


def engine(rpm, throttle, seconds, cylinders=8, seed=1, tone=1.0):
    """One small explosion per cylinder, through the pipes of an exhaust. rpm and throttle (0..1): functions of the second. tone: above 1 is a smaller, higher engine"""
    turns, gas, r = curve(rpm, seconds), curve(throttle, seconds), random.Random(seed); n = len(turns)
    each = [r.uniform(0.45, 1.25) for _ in range(cylinders)]  # no two cylinders are equally loud: that is the growl
    late = [r.uniform(-0.09, 0.09) for _ in range(cylinders)]
    pulse, phase, count, hit, rough, air = [], 0.0, 0, 0.0, 1.0, noise(n, seed + 1)
    for i in range(n):
        phase += turns[i] / 120 * cylinders / RATE
        if phase >= 1 + late[count % cylinders]:
            phase -= 1; count += 1; rough = r.uniform(0.85, 1.15); hit = each[count % cylinders] * rough * (0.35 + 0.65 * gas[i])
        hit *= 0.978 - turns[i] * 1e-6
        pulse.append(hit * (1 + 0.55 * air[i] * (0.4 + 0.6 * gas[i])))
    slow = low(pulse, 25); pulse = [a - b for a, b in zip(pulse, slow)]
    pipes = [(band(pulse, hz * tone, q), g) for hz, q, g in ((95, 1.1, 2.2), (240, 1.4, 2.0), (620, 1.6, 1.7), (1350, 1.8, 1.5), (2900, 1.5, 1.0))]
    out = [math.tanh(2.4 * (0.35 * pulse[i] + sum(p[i] * g for p, g in pipes))) * (0.2 + 0.8 * gas[i]) for i in range(n)]
    return out


def crackle(times, seconds, seed=5):
    """Fuel that burns in the exhaust when changing gear. times: [(second, loudness)]"""
    n = int(seconds * RATE); out, r = [0.0] * n, random.Random(seed)
    for at, loud in times:
        for _ in range(4):
            i0 = int((at + r.uniform(0, 0.13)) * RATE); g = loud * r.uniform(0.4, 1)
            for j in range(int(0.05 * RATE)):
                if 0 <= i0 + j < n: out[i0 + j] += g * r.uniform(-1, 1) * math.exp(-j / RATE * 90)
    return [2.5 * v for v in low(out, 2600)]


def spray(speed, seconds, top=60, seed=11):
    """Water torn off a wet road: hiss above, rumble of the tyre below. Returns left and right"""
    v = [min(1, max(0, s / top)) for s in curve(speed, seconds)]; sides = []
    for k in range(2):
        x = noise(len(v), seed + k * 7); hiss, body, deep = band(x, 4300, 0.6), band(x, 1500, 0.7), low(low(x, 160), 160)
        flow = low([abs(a) for a in noise(len(v), seed + 40 + k)], 9)  # comes in gusts, not evenly
        sides.append([(h * 1.1 + b * 0.8 + d * 2.2) * s ** 1.3 * (0.55 + 0.9 * f) for h, b, d, s, f in zip(hiss, body, deep, v, flow)])
    return sides


def wind(speed, seconds, top=60, posts=0, seed=23):
    """Air past the microphone; higher and louder with speed. posts: metres between things beside the road, which are heard as a flutter. Returns left and right"""
    s = curve(speed, seconds); sides, way, flutter = [], 0.0, []
    for x in s:
        way += x / RATE; flutter.append(1 + (0.22 * min(1, x / top) * math.cos(2 * math.pi * way / posts) if posts else 0))
    for k in range(2):
        x = noise(len(s), seed + k * 5); x = low(low(x, [90 + 900 * min(1.2, v / top) for v in s]), [140 + 1500 * min(1.2, v / top) for v in s])
        gust = low([abs(a) for a in noise(len(s), seed + 60 + k)], 3)
        sides.append([a * (0.03 + min(1.2, v / top) ** 1.5) * (0.4 + 1.2 * g) * f * 3 for a, v, g, f in zip(x, s, gust, flutter)])
    return sides


def save(path, left, right=None, gain=None, pan=None, peak=0.89, fade=0.25):
    """gain (0..1) and pan (-1 left, 1 right): functions of the second, such as the distance to the camera. The loudest moment gets the height `peak`."""
    path = str(path); os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True); right = right or left; n = len(left); g = curve(gain, n / RATE) if gain else [1] * n; p = curve(pan, n / RATE) if pan else [0] * n
    end = [min(1, (n - i) / RATE / fade, i / RATE / 0.02) for i in range(n)]
    a = [v * k * e * math.cos((q + 1) * math.pi / 4) for v, k, e, q in zip(left, g, end, p)]; b = [v * k * e * math.sin((q + 1) * math.pi / 4) for v, k, e, q in zip(right, g, end, p)]
    m = peak / max(1e-9, max(map(abs, a)), max(map(abs, b))) * 32767
    with wave.open(str(path), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(RATE); w.writeframes(array.array("h", [int(v * m) for x in zip(a, b) for v in x]).tobytes())
