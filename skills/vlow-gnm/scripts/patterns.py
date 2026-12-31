"""Printed cloth for person.py: motifs drawn by calculation, as one square that repeats without a seam. Needs numpy only.

A motif is a function of x and y, both 0 to 1 across the square, that returns a list of (share 0..1, colour number) painted over each other. Colour 0 is the cloth, 1 and 2 are the two in "colors"."""
import struct
import zlib

import numpy as np

SIZE = 1024
SOFT = 1.6 / SIZE  # width of an edge


def inside(d):
    """d: distance to an outline, negative inside -> 0..1 with a soft edge."""
    return np.clip(0.5 - d / SOFT / 2, 0, 1)


def cell(v, n):
    return v * n - np.floor(v * n) - 0.5


def ellipse(p, q, a, b):
    k = np.sqrt((p / a) ** 2 + (q / b) ** 2)
    return (k - 1) * min(a, b)


def kawung(x, y):
    """Four palm fruits around a point, in two sizes of line."""
    n = 3
    a, b = cell(x, n), cell(y, n)
    out = []
    for s in (1, -1):
        for k in (1, -1):
            u, v = a - 0.25 * k, b - 0.25 * k * s
            p, q = (u + v * s) / 2 ** 0.5, (u - v * s) / 2 ** 0.5
            out.append((inside(ellipse(p, q, 0.310, 0.172) / n), 1))
            out.append((inside(ellipse(p, q, 0.245, 0.112) / n), 2))
            out.append((inside(ellipse(p, q, 0.215, 0.082) / n), 1))
            for c in (-0.085, 0.085):
                out.append((inside(ellipse(p - c, q, 0.042, 0.026) / n), 0))
    for u, v in ((a, b), (abs(a) - 0.5, abs(b) - 0.5)):
        out.append((inside((abs(u) + abs(v) - 0.055) / n), 2))
        out.append((inside((np.hypot(u, v) - 0.022) / n), 1))
    return out


def parang(x, y):
    """Slanting rows of curved blades, with a string of diamonds between the rows."""
    n = 3
    across, along = cell(x + y, n) * 2, (x - y) / 2  # across: -1 to 1 in one row
    v = np.clip(across / 0.80, -1, 1)
    turn = cell(along * 8 + 0.30 * v + 0.16 * np.sin(np.pi * v), 1)
    body = (abs(turn) - 0.36 + 0.10 * v ** 4) / 14
    row = (abs(across) - 0.80) / (2.9 * n)
    out = [(inside(np.maximum(body, row)), 1), (inside(np.maximum((abs(turn) - 0.20 + 0.12 * v ** 2) / 14, (abs(across) - 0.62) / (2.9 * n))), 2),
           (inside(np.maximum((abs(turn) - 0.09 + 0.08 * v ** 2) / 14, (abs(across) - 0.46) / (2.9 * n))), 1), (inside((abs(abs(across) - 0.84) - 0.018) / (2.9 * n)), 1)]
    edge = 1 - abs(across)
    d = cell(along * 24, 1)
    out.append((inside((abs(d) * 0.30 + edge - 0.105) / (2.9 * n)), 1))
    return out


def megamendung(x, y):
    """Layered rain clouds, lighter towards the middle."""
    d = np.full_like(x, 9.0)
    for cx, cy, s in ((0.27, 0.25, 1), (0.77, 0.75, -1)):
        for px, py, r in (np.array(q) * 1.3 for q in ((-0.17, 0.02, 0.055), (-0.10, -0.035, 0.075), (0.0, -0.065, 0.090), (0.10, -0.030, 0.075), (0.17, 0.025, 0.052), (-0.05, 0.045, 0.062), (0.06, 0.045, 0.062))):
            u, v = (x - cx - s * px + 0.5) % 1 - 0.5, (y - cy - py + 0.5) % 1 - 0.5
            d = np.minimum(d, np.hypot(u * 0.92, v) - r)
    out = [(inside(d - 0.030), 3), (inside(d - 0.022), 0)]
    for i, m in enumerate(np.linspace(0.012, -0.052, 7)):
        out.append((inside(d - m), 1 + i / 6))
    for cx, cy, s in ((0.80, 0.22, 1), (0.28, 0.73, -1)):
        u, v = (x - cx + 0.5) % 1 - 0.5, (y - cy + 0.5) % 1 - 0.5
        small = np.minimum(np.hypot(u * 0.8 + 0.03, v) - 0.030, np.minimum(np.hypot(u * 0.8 - 0.03, v + 0.006) - 0.036, np.hypot(u * 0.8 - 0.085, v + 0.002) - 0.022))
        out += [(inside(small - 0.012), 1), (inside(small), 1.5), (inside(small + 0.012), 2)]
    return out


def stripes(x, y):
    a = abs(cell(x, 12))
    return [(inside((a - 0.13) / 12), 1), (inside((a - 0.03) / 12), 2)]


def check(x, y):
    a, b = abs(cell(x, 4)), abs(cell(y, 4))
    return [(0.55 * inside((a - 0.20) / 4), 1), (0.55 * inside((b - 0.20) / 4), 1), (0.8 * inside((abs(a - 0.36) - 0.014) / 4), 2), (0.8 * inside((abs(b - 0.36) - 0.014) / 4), 2)]


MOTIFS = {"kawung": kawung, "parang": parang, "megamendung": megamendung, "stripes": stripes, "check": check}


def draw(style, cloth, colors):
    """-> the square as a PNG file. cloth and colors: "#RRGGBB"."""
    rgb = lambda c: np.array([int(c[i:i + 2], 16) for i in (1, 3, 5)], float)
    c = [rgb(cloth), rgb(colors[0]), rgb(colors[-1])]
    c.append(c[0] * 0.55)
    v = (np.arange(SIZE) + 0.5) / SIZE
    x, y = np.meshgrid(v, v)
    P = np.tile(c[0], (SIZE, SIZE, 1))
    for share, k in MOTIFS[style](x, y):
        i = int(k)
        paint = c[i] + ((c[i + 1] - c[i]) * (k - i) if k > i else 0)
        P += (paint - P) * share[..., None]
    rows = np.concatenate([np.zeros((SIZE, 1), "u1"), np.clip(np.round(P / 3) * 3, 0, 255).astype("u1").reshape(SIZE, -1)], 1)
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    return b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", SIZE, SIZE, 8, 2, 0, 0, 0)) + part(b"IDAT", zlib.compress(rows.tobytes(), 9)) + part(b"IEND", b"")
