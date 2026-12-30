"""Sounds inside a room: a ticking clock, a light switch, the air of the room, and what is heard of the outside through a window. Needs only Python, and is the same every time.
Save with race_sound.save(). Usage is in the vlow-realistic skill."""
import math
import random

from race_sound import RATE, band, curve, low, noise

WALLS = ((0.0043, 0.32), (0.0091, 0.24), (0.0157, 0.17), (0.0238, 0.12), (0.0371, 0.08), (0.0533, 0.05))  # (seconds later, how much): the walls answer


def _place(sound, start, side, out, loud=1.0, walls=1.0):
    """Put a short sound in the room: straight from its place, then back from the walls, each time duller"""
    n = len(out[0]); a, b = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2); dull = low(sound, 2600)
    for late, g, x, l, r in [(0.0, 1.0, sound, a, b)] + [(s, g * walls, dull, *((b, a) if i % 2 == 0 else (0.7, 0.7))) for i, (s, g) in enumerate(WALLS)]:
        j0 = int((start + late) * RATE)
        for j, v in enumerate(x):
            if 0 <= j0 + j < n: out[0][j0 + j] += v * g * l * loud; out[1][j0 + j] += v * g * r * loud


def _knock(rings, scrape, seconds, seed):
    """One short hit. rings: [(pitch, how fast it fades, loudness)], scrape: [(pitch, how fast it fades, loudness)] of noise"""
    n = int(seconds * RATE); r = random.Random(seed); out = [0.0] * n
    for hz, fade, loud in rings:
        turn = r.uniform(0, 1.5)
        for j in range(n): t = j / RATE; out[j] += loud * math.exp(-t * fade) * math.sin(2 * math.pi * hz * t + turn) * min(1, t / 0.0004)
    for i, (hz, fade, loud) in enumerate(scrape):
        x = band(noise(n, seed + 100 + i), hz, 1.2)
        for j in range(n): out[j] += loud * x[j] * math.exp(-j / RATE * fade)
    return out


def clock(much, seconds, seed=61, every=1.0, first=0.3, side=0.7, size=1.0):
    """A clock on the wall. much: function of the second, 0..1: how loud. every: seconds between two ticks (1 wall clock, 0.5 alarm clock); side: 0 left, 1 right; size: above 1 is a larger, lower clock. Returns left and right"""
    n = int(seconds * RATE); out = [[0.0] * n, [0.0] * n]; r = random.Random(seed)
    tick = _knock([(2350 / size, 210, 0.42), (3900 / size, 330, 0.25), (640 / size, 120, 0.3)], [(4200, 650, 1.5)], 0.06, seed)
    tock = _knock([(1980 / size, 190, 0.42), (3300 / size, 300, 0.2), (560 / size, 110, 0.34)], [(3400, 600, 1.3)], 0.06, seed + 1)
    i = 0
    while first + i * every < seconds:
        t = first + i * every; loud = much(t)
        if loud > 0.001: _place(tock if i % 2 else tick, t, side, out, loud * r.uniform(0.9, 1.0))
        i += 1
    return out


def switch(times, seconds, seed=71, side=0.55):
    """The switch of a lamp. times: [(second at which it clicks, loudness)]. The spring gives way first, the contact falls 28 thousandths of a second later: that is the click. Returns left and right"""
    n = int(seconds * RATE); out = [[0.0] * n, [0.0] * n]
    spring = _knock([(3100, 520, 0.2), (1250, 300, 0.14)], [(5200, 700, 0.8)], 0.03, seed)
    contact = _knock([(1720, 170, 0.5), (2900, 260, 0.35), (410, 95, 0.45)], [(3000, 380, 2.2)], 0.09, seed + 1)
    for at, loud in times: _place(spring, at - 0.028, side, out, loud); _place(contact, at, side, out, loud)
    return out


def through(sound, seconds, open=0.4, side=0.25, wide=0.35):
    """What is heard of [left, right] indoors. open: 0 closed window, 1 wide open: how much of the high tones comes in; side: where the window is, 0 left, 1 right; wide: how much of the left and right is kept. Returns left and right"""
    n = min(len(sound[0]), int(seconds * RATE)); hz = 700 * (9000 / 700) ** open; a, b = math.cos(side * math.pi / 2), math.sin(side * math.pi / 2)
    both = [low(low(x[:n], hz), hz * 1.6) for x in sound]; out = []
    for own, g in ((0, a), (1, b)):
        x = [(wide * p + (1 - wide) * 0.5 * (p + q)) * g * 1.4 for p, q in zip(both[own], both[1 - own])]
        y = x[:]
        for late, k in WALLS:
            j0 = int((late * (1.0 if own else 1.13)) * RATE)
            for j in range(j0, n): y[j] += x[j - j0] * k * 0.6
        out.append(y)
    return out


def still(much, seconds, seed=81):
    """The air of a quiet room. Without it the silence between two ticks sounds like a fault. much: function of the second, 0..1. Returns left and right"""
    k = curve(much, seconds); n = len(k); out = []
    for c in range(2):
        x = low(low(noise(n, seed + c), 300), 500); out.append([(v - w) * m for v, w, m in zip(x, low(x, 45), k)])
    return out


def pane(much, seconds, seed=91, drops=26, side=0.5):
    """Single drops that hit the glass, close by: a small dull knock each. Lay it over through(ws.rain(...)). much: function of the second, 0..1; drops: how many in a second; side: where the window is, 0 left, 1 right. Returns left and right"""
    n = int(seconds * RATE); out = [[0.0] * n, [0.0] * n]; r = random.Random(seed)
    kinds = [_knock([(hz, 190, 0.5), (hz * 2.3, 320, 0.22), (hz * 0.42, 130, 0.35)], [(hz * 2, 520, 1.0)], 0.03, seed + i) for i, hz in enumerate((820, 1040, 1290, 1560, 1900, 2350))]
    for i in range(int(seconds * drops)):
        t, k, loud, away = r.random() * seconds, r.randrange(6), 0.12 + 0.88 * r.random() ** 4, r.uniform(-0.28, 0.28)
        if r.random() < much(t): _place(kinds[k], t, min(1, max(0, side + away)), out, loud, 0.6)
    return out
