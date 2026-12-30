"""Sounds of the weather and the hours: rain, thunder, crickets, birds, a breeze. Needs only Python, and is the same every time.
How hard it rains and how loud the night is are functions of the second, the same ones the scene uses. Save with race_sound.save(). Usage is in the vlow-realistic skill."""
import math
import random

from race_sound import RATE, band, curve, low, noise


def rain(much, seconds, seed=3, drops=170, puddles=0.35):
    """much: function of the second, 0..1. A wide hiss far away and single drops close by; the first drops come before the hiss. puddles 0..1: how many fall into water. Returns left and right"""
    k = curve(much, seconds); n = len(k); r = random.Random(seed); near = [[0.0] * n, [0.0] * n]
    for i in range(int(seconds * drops)):
        at = r.random() * seconds; j0 = int(at * RATE)
        if j0 >= n or r.random() > k[j0] ** 0.5: continue
        side, loud, wet = r.uniform(0.1, 0.9), 0.05 + 0.6 * r.random() ** 3, r.random() < puddles
        hz, fade = (r.uniform(700, 1900), r.uniform(70, 150)) if wet else (r.uniform(2200, 6500), r.uniform(260, 700))
        a = [0.0, 0.0]; a[0], a[1] = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2); turn = 0.0
        for j in range(min(n - j0, int(5 / fade * RATE))):
            t = j / RATE; turn += 2 * math.pi * hz * (1 + (2.5 * t * 8 if wet else 0)) / RATE  # a bubble rises in pitch
            v = loud * math.exp(-t * fade) * (math.sin(turn) if wet else 0.5 * math.sin(turn) + r.uniform(-0.6, 0.6)); near[0][j0 + j] += v * a[0]; near[1][j0 + j] += v * a[1]
    out = []
    for c in range(2):
        x = noise(n, seed + 10 + c); high, middle, deep = band(x, 6200, 0.5), band(x, 1700, 0.6), low(low(x, 420), 420); gust = low([abs(v) for v in noise(n, seed + 30 + c)], 2)
        out.append([(h * 0.34 + m * 0.3 + d * 0.5) * v ** 1.4 * (0.55 + 0.9 * g) + q * 0.5 for h, m, d, v, g, q in zip(high, middle, deep, k, gust, near[c])])
    return out


def thunder(flashes, seconds, seed=9):
    """flashes: [(second of the flash, distance in metres)]. The sound comes later, one second for every 340 metres; near is a crack, far only a rumble. Returns left and right"""
    n = int(seconds * RATE); out = []
    for c in range(2):
        r = random.Random(seed); own, x = [0.0] * n, noise(n, seed + 5 + c); roll, body, crack = low(low(x, 85), 110), band(x, 210, 0.7), band(x, 1500, 0.4)
        for at, metres in flashes:
            start, close = at + metres / 340, max(0.0, 1 - metres / 1500); hits = [(0, 1.0)] + [(r.uniform(0.05, 3.2), r.uniform(0.25, 0.8)) for _ in range(11)]
            for wait, loud in hits:
                j0 = int((start + wait) * RATE)
                for j in range(max(0, j0), min(n, j0 + int(2.4 * RATE))):
                    t = (j - j0) / RATE; rise = min(1, t / (0.004 + 0.12 * (1 - close)))
                    own[j] += loud * rise * (roll[j] * 9 * math.exp(-t * 1.5) + body[j] * 2.2 * close * math.exp(-t * 4.5) + crack[j] * 2.6 * close ** 2 * math.exp(-t * 15) * (1 if wait < 0.4 else 0.15))
        out.append([math.tanh(1.5 * v) for v in own])
    return out


def night(much, seconds, seed=21, crickets=9):
    """Crickets, each with its own pitch, rhythm and place, and very soft air. much: function of the second, 0..1. Returns left and right"""
    k = curve(much, seconds); n = len(k); r = random.Random(seed); out = [[0.0] * n, [0.0] * n]
    for i in range(crickets):
        hz, every, side, loud, t = r.uniform(3900, 5200), r.uniform(0.42, 0.95), r.random(), 0.16 / (1 + i * 0.55), r.uniform(0, 0.8); a, b = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2)
        while t < seconds:
            for p in range(3 + i % 2):  # one chirp: three or four strokes of the wing
                j0 = int((t + p * 0.034) * RATE)
                for j in range(j0, min(n, j0 + int(0.024 * RATE))):
                    u = (j - j0) / (0.024 * RATE); v = loud * math.sin(math.pi * u) ** 1.5 * (math.sin(2 * math.pi * hz * j / RATE) + 0.18 * math.sin(4 * math.pi * hz * j / RATE)) * k[j]; out[0][j] += v * a; out[1][j] += v * b
            t += every * r.uniform(0.92, 1.1) + (r.uniform(0.6, 1.5) if r.random() < 0.12 else 0)
    for c in range(2):
        out[c] = [v + 0.09 * w * q for v, w, q in zip(out[c], low(low(noise(n, seed + 40 + c), 260), 260), k)]
    return out


def birds(much, seconds, seed=4, count=6):
    """Song birds, each with its own song, pitch and place; the far ones are softer and echo more. much: function of the second, 0..1: how many of them sing. Returns left and right"""
    k = curve(much, seconds); n = len(k); r = random.Random(seed); out = [[0.0] * n, [0.0] * n]
    for i in range(count):
        base, side, far = r.uniform(2500, 4600), r.uniform(0.05, 0.95), i / max(1, count - 1); loud = 0.5 * (1 - 0.78 * far); a, b = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2)
        # the song: (wait, length, pitch at the start, pitch at the end, bend in the middle, speed of the trill)
        song = [(r.uniform(0.03, 0.09), r.uniform(0.05, 0.17), base * r.uniform(0.85, 1.3), base * r.uniform(0.8, 1.35), r.uniform(-0.12, 0.2), r.choice([0, 0, 0, 28, 38])) for _ in range(r.randint(3, 6))]
        if i % 3 == 1: song = [(0.035, 0.055, base * 1.25, base * 0.9, 0.05, 0)] * r.randint(5, 8)  # one that repeats a single note
        t = r.uniform(0.1, 0.5) if i == 0 else r.uniform(0.3, 2.2)
        while t < seconds:
            now = k[min(n - 1, int(t * RATE))]; sings = r.random() < now; lift = r.uniform(0.97, 1.03)
            for wait, length, start, end, bend, trill in song[:r.randint(max(2, len(song) - 2), len(song))]:
                t += wait; m, j0, turn = int(length * RATE), int(t * RATE), 0.0; t += length
                if not sings: continue
                strength = loud * (0.4 + 0.6 * now) * r.uniform(0.7, 1)
                for j in range(min(m, n - j0)):
                    u = j / m; hz = lift * (start + (end - start) * u) * (1 + bend * math.sin(math.pi * u)) * (1 + (0.05 * math.sin(2 * math.pi * trill * j / RATE) if trill else 0)); turn += 2 * math.pi * hz / RATE
                    v = strength * math.sin(math.pi * u) ** 0.8 * (math.sin(turn) + 0.1 * math.sin(2 * turn)); out[0][j0 + j] += v * a; out[1][j0 + j] += v * b
                    for late, g in ((0.071, 0.16), (0.133, 0.1), (0.211, 0.06)):  # the trees and houses answer
                        q = j0 + j + int(late * RATE)
                        if q < n: out[0][q] += v * g * (0.5 + far) * b; out[1][q] += v * g * (0.5 + far) * a
            t += r.uniform(0.7, 2.2) * (1 + far)
    return out


def breeze(much, seconds, seed=51, leaves=0.4):
    """Soft air that comes and goes, with leaves that rustle in it. much: function of the second, 0..1. Returns left and right"""
    k = curve(much, seconds); n = len(k); r = random.Random(seed); waves = [(r.uniform(0.11, 0.42), r.uniform(0, 6.28)) for _ in range(3)]
    swell = curve(lambda t: (0.5 + sum(math.sin(2 * math.pi * hz * t + p) for hz, p in waves) / 6) ** 1.5, seconds); out = []
    for c in range(2):
        air = low(low(noise(n, seed + 1 + c), 420), 420); air = [v - w for v, w in zip(air, low(air, 90))]; rustle = band(noise(n, seed + 11 + c), 3600, 0.5)
        out.append([(v * 2.2 * (0.3 + s) + q * leaves * 0.5 * s ** 2) * m for v, q, s, m in zip(air, rustle, swell, k)])
    return out
