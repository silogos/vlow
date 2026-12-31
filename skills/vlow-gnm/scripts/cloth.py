"""Cloth for person.py: a garment is sewn around the body as it stands in the model, then the arms go down and gravity drapes it. Needs numpy only."""
import numpy as np


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def turned(axis, degrees):
    a, (x, y, z) = np.radians(degrees), axis
    K = np.array([[0, -z, y], [z, 0, -x], [-y, x, 0]])
    return np.eye(3) + np.sin(a) * K + (1 - np.cos(a)) * K @ K


class Stance:
    """The pose the cloth is draped in. turns: { bone: (axis, degrees) }."""

    def __init__(self, J, parent, turns):
        n = len(J)
        self.R, self.t = np.tile(np.eye(3), (n, 1, 1)), np.zeros((n, 3))
        for i in range(n):
            p, own = parent[i], turned(*turns[i]) if i in turns else np.eye(3)
            R, t = (self.R[p], self.t[p]) if p >= 0 else (np.eye(3), np.zeros(3))
            self.R[i] = R @ own
            self.t[i] = R @ J[i] + t - self.R[i] @ J[i]

    def of(self, W):
        return np.tensordot(W, self.R, 1), W @ self.t

    def put(self, P, W):
        A, t = self.of(W)
        return np.einsum("nij,nj->ni", A, P) + t

    def back(self, P, W):
        A, t = self.of(W)
        return np.einsum("nij,nj->ni", np.linalg.inv(A), P - t)

    def along(self, D, W):
        return unit(np.einsum("nij,nj->ni", self.of(W)[0], D))


class Solid:
    """The body as something cloth cannot enter: for every place the nearest point of the skin and its direction."""

    def __init__(self, P, N, cell=0.009, margin=0.10):
        self.P, self.N, self.cell = P, N, cell
        self.low = P.min(0) - margin
        self.shape = np.ceil((P.max(0) + margin - self.low) / cell).astype(int) + 1
        near = np.full(self.shape, -1)
        at = np.round((P - self.low) / cell).astype(int)
        near[tuple(at.T)] = np.arange(len(P))
        axes = [self.low[k] + cell * np.arange(self.shape[k]) for k in range(3)]
        X = np.stack(np.meshgrid(*axes, indexing="ij"), -1)
        far = lambda i: np.where(i >= 0, ((X - P[i]) ** 2).sum(-1), np.inf)
        best = far(near)
        for step in (8, 4, 2, 1, 1):  # every cell asks its neighbours for something nearer
            for axis in range(3):
                for s in (-step, step):
                    other = np.full_like(near, -1)
                    a, b = [slice(None)] * 3, [slice(None)] * 3
                    a[axis], b[axis] = (slice(step, None), slice(None, -step)) if s > 0 else (slice(None, -step), slice(step, None))
                    other[tuple(a)] = near[tuple(b)]
                    d = far(other)
                    nearer = d < best
                    near[nearer], best[nearer] = other[nearer], d[nearer]
        self.near = near

    def depth(self, X):
        """How far each place is outside the skin, and the way out."""
        i = np.clip(np.round((X - self.low) / self.cell).astype(int), 0, self.shape - 1)
        k = self.near[tuple(i.T)]
        k = np.where(k < 0, 0, k)
        n = self.N[k]
        d = ((X - self.P[k]) * n).sum(1)
        away = np.linalg.norm(X - self.P[k], axis=1)
        return np.where(away > 0.07, 1.0, d), n


class Shell:
    """The outside of everything together, for long cloth over body and arms: in every direction and at every height the farthest place.
    It has no gap between arm and body and no fingers, so nothing gets caught. Above `high` the real surface counts, as on the shoulders."""

    def __init__(self, P, solid, centre, high, many=120, step=0.01):
        self.c, self.solid, self.high, self.many, self.step = np.array(centre), solid, high, many, step
        d = P - self.c
        a, r = np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi), np.hypot(d[:, 0], d[:, 2])
        self.low = P[:, 1].min()
        rows = int((P[:, 1].max() - self.low) / step) + 2
        R = np.zeros((many, rows))
        np.maximum.at(R, ((a / (2 * np.pi) * many).astype(int) % many, ((P[:, 1] - self.low) / step).astype(int)), r)
        for axis, width in ((0, 3), (1, 2)):
            R = np.max([np.roll(R, k, axis) for k in range(-width, width + 1)], 0)
        rough = R.copy()
        for _ in range(6):
            R = around(R, 2)
            R[:, 1:-1] = (R[:, :-2] + 2 * R[:, 1:-1] + R[:, 2:]) / 4
            R = np.maximum(R, rough)
        self.R = around(R, 2)
        self.slope = np.clip(np.gradient(self.R, step, axis=1), -3, 3)

    def at(self, V, a, h):
        i, j = a / (2 * np.pi) * self.many - 0.5, np.clip((h - self.low) / self.step - 0.5, 0, self.R.shape[1] - 1.001)
        i0, j0 = np.floor(i).astype(int), np.floor(j).astype(int)
        u, v, i1, i0 = i - i0, j - j0, (i0 + 1) % self.many, i0 % self.many
        return (V[i0, j0] * (1 - u) + V[i1, j0] * u) * (1 - v) + (V[i0, j0 + 1] * (1 - u) + V[i1, j0 + 1] * u) * v

    def depth(self, X):
        d = X - self.c
        a, r = np.arctan2(d[:, 0], d[:, 2]) % (2 * np.pi), np.maximum(np.hypot(d[:, 0], d[:, 2]), 1e-6)
        slope = self.at(self.slope, a, X[:, 1])
        long_ = np.sqrt(1 + slope ** 2)
        out, way = (r - self.at(self.R, a, X[:, 1])) / long_, np.stack([d[:, 0] / r, -slope, d[:, 2] / r], 1) / long_[:, None]
        out2, way2 = self.solid.depth(X)
        up = X[:, 1] > self.high
        return np.where(up, out2, out), np.where(up[:, None], way2, way)


def threads(F):
    """What holds cloth together: its edges, the diagonals of its faces, and, across every edge, a soft hold against sharp bends."""
    e = np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1)
    face = np.tile(np.arange(len(F)), 4)
    u, inv, c = np.unique(e, axis=0, return_inverse=True, return_counts=True)
    diag = np.concatenate([F[:, [0, 2]], F[:, [1, 3]]])
    # opposite points of two faces that share an edge
    order = np.argsort(inv.ravel(), kind="stable")
    start = np.r_[0, np.cumsum(c)[:-1]]
    two = np.nonzero(c == 2)[0]
    side = np.repeat(np.arange(4), len(F))
    a, b = order[start[two]], order[start[two] + 1]
    fa, fb, sa, sb = face[a], face[b], side[a], side[b]
    a1, a2 = F[fa, (sa + 2) % 4], F[fa, (sa + 3) % 4]  # beyond the second and the first end
    b1, b2 = F[fb, (sb + 2) % 4], F[fb, (sb + 3) % 4]
    return u, diag, np.concatenate([np.stack([a1, b2], 1), np.stack([a2, b1], 1)])


def drape(X, F, pattern, solid, gap, held, steps=260, rounds=6, weight=4e-5, stiff=0.04, longer=None, buckle=0.85, still=0.975):
    """X: where the cloth starts. pattern: the shape it was sewn in, which sets the length of every thread. gap: the distance to the skin.
    held: 1 for points that do not move. longer: (direction per point, factor per point), extra length in one direction, which becomes folds."""
    e, diag, bend = threads(F)
    C = np.concatenate([e, diag, bend])
    k = np.r_[np.ones(len(e)), np.full(len(diag), 0.35), np.full(len(bend), stiff)]
    d = pattern[C[:, 1]] - pattern[C[:, 0]]
    if longer is not None:
        axis, f = longer[0][C].mean(1), longer[1][C].mean(1)
        axis = unit(axis)
        d = d + axis * ((f - 1) * (d * axis).sum(1))[:, None]
    L = np.linalg.norm(d, axis=1)
    push = np.r_[np.full(len(e), buckle), np.full(len(diag), 0.25), np.ones(len(bend))]
    free = 1 - held
    wa, wb = free[C[:, 0]], free[C[:, 1]]
    share = np.maximum(wa + wb, 1e-9)
    n = len(X)
    total = np.maximum(np.bincount(C[:, 0], k, n) + np.bincount(C[:, 1], k, n), 1e-9)
    X, old = X.copy(), X.copy()
    for step in range(steps):
        v = (X - old) * still
        old = X.copy()
        X = X + (v + [0, -weight, 0]) * free[:, None]
        for r in range(rounds):
            d = X[C[:, 1]] - X[C[:, 0]]
            l = np.linalg.norm(d, axis=1)
            s = (l - L) / np.maximum(l, 1e-9) * k / share
            s = np.where(l < L, s * push, s)
            m = np.stack([np.bincount(C[:, 0], d[:, q] * s * wa, n) - np.bincount(C[:, 1], d[:, q] * s * wb, n) for q in range(3)], 1)
            X = X + m / total[:, None] * 1.7
            if r % 3 == 2 or r == rounds - 1:
                out, way = solid.depth(X)
                deep = np.clip(gap - out, 0, 0.02) * free
                X = X + way * deep[:, None]
        touch = (deep > 0)[:, None]  # where it lies on the body it hardly slides
        old = np.where(touch, old + (X - old) * 0.30, old)
    return X


def creases(s, turn, round_, places, seed=0):
    """Folds of cloth, as a height over its surface in metres. s: metres along the limb, turn: angle around it, round_: its radius.
    places: where cloth is pulled or pushed together, each (how many, s, turn, spread in s, spread in turn, heading, spread of heading, length, height, width):
    a heading of 0 runs around the limb, 90 along it. Every fold is a bow with a sharp crest, a shallow valley beside it and ends that fade."""
    rng = np.random.default_rng(seed)
    up = np.zeros(len(s))
    for many, s0, t0, ds, dt, head, dh, long_, high, wide in places:
        for i in range(many):
            a = s0 + ds * ((i + 0.5) / many * 2 - 1) + ds * 0.25 * rng.uniform(-1, 1)
            b = t0 + dt * rng.uniform(-1, 1)
            h = np.radians(head + dh * rng.uniform(-1, 1))
            l, k, w = long_ * rng.uniform(0.65, 1.25), high * rng.uniform(0.55, 1.15), wide * rng.uniform(0.8, 1.3)
            c = ((turn - b + np.pi) % (2 * np.pi) - np.pi) * round_
            d = s - a
            along, off = c * np.cos(h) + d * np.sin(h), d * np.cos(h) - c * np.sin(h)
            off = off - rng.uniform(-1, 1) * 0.9 * along ** 2 / l
            fade = np.clip(1 - (along / (l * 0.62)) ** 2, 0, 1) ** 1.5
            w = w * (1.25 - 0.35 * fade)
            off = off / w
            up += k * fade * (np.exp(-np.abs(off) ** 1.6) - 0.42 * np.exp(-((off - 1.7) / 1.1) ** 2) - 0.12 * np.exp(-((off + 1.9) / 1.2) ** 2))
    return up


def hollows(P, F, N, times=14, deep=0.004):
    """Light that does not reach the bottom of a fold: 1 on flat cloth, less in a valley, a little more on a crest."""
    e = threads(F)[0]
    n = len(P)
    many = np.maximum(np.bincount(e.ravel(), minlength=n), 1)
    out = np.zeros(n)
    mean = lambda X: np.stack([np.bincount(e[:, 0], X[e[:, 1], q], n) + np.bincount(e[:, 1], X[e[:, 0], q], n) for q in range(X.shape[1])], 1) / many[:, None]
    X = P
    for i in range(times):
        X = (X + mean(X)) / 2
        if i in (4, times - 1):
            out += ((X - P) * N).sum(1) / (deep * (0.35 if i == 4 else 1)) / 2
    out = np.clip(out, -0.6, 1.4)
    out = (out + mean(out[:, None])[:, 0]) / 2
    return 1 - np.where(out > 0, 0.42 * out, 0.16 * out)


def stitches(P, F, N, W, field, step=0.0042, long_=0.0030, wide=0.0009, lift=0.0007):
    """A row of stitches along the line where `field` (a number per point, nan where there is no seam) passes 0. -> places, faces, weights."""
    a, b = field[F], field[np.roll(F, -1, 1)]
    with np.errstate(invalid="ignore"):
        hit = (a < 0) != (b < 0)
    hit &= ~np.isnan(field[F]).any(1)[:, None]
    f = np.nonzero(hit.sum(1) == 2)[0]
    if not len(f):
        return np.zeros((0, 3)), np.zeros((0, 4), int), np.zeros((0, W.shape[1]))
    ends = np.stack([F[f], np.roll(F[f], -1, 1)], -1)[hit[f]]
    ends = np.sort(ends, 1)
    e, i = np.unique(ends, axis=0, return_inverse=True)
    i = i.reshape(-1, 2)
    k = (field[e[:, 0]] / (field[e[:, 0]] - field[e[:, 1]]))[:, None]
    at = lambda v: v[e[:, 0]] * (1 - k) + v[e[:, 1]] * k
    p, n, w = at(P), unit(at(N)), at(W)
    links = [[] for _ in e]
    for u, v in i:
        links[u].append(v)
        links[v].append(u)
    seen, Q, G = np.zeros(len(e), bool), [], []
    for start in sorted(range(len(e)), key=lambda q: len(links[q]) != 1):  # open lines from their ends, then rings
        if seen[start]:
            continue
        line = [start]
        seen[start] = True
        while True:
            more = [q for q in links[line[-1]] if not seen[q]]
            if not more:
                break
            line.append(more[0])
            seen[more[0]] = True
        if len(line) > 2 and line[0] in links[line[-1]]:
            line.append(line[0])
        q = p[line].copy()
        for _ in range(2):  # the faces make it a little jagged
            q[1:-1] = (q[:-2] + 2 * q[1:-1] + q[2:]) / 4
        far = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        if far[-1] < 0.012:
            continue
        s = np.linspace(0, far[-1], max(2, int(far[-1] / step)) + 1)[:-1] + step / 2
        put = lambda v, s: np.stack([np.interp(s, far, v[:, c]) for c in range(v.shape[1])], 1)
        A, B, M = put(q, s - long_ / 2), put(q, s + long_ / 2), unit(put(n[line], s))
        across = unit(np.cross(M, B - A)) * wide / 2
        Q.append(np.stack([A - across, B - across, B + across, A + across], 1) + (M * lift)[:, None])
        G.append(np.repeat(put(w[line], s), 4, 0))
    if not Q:
        return np.zeros((0, 3)), np.zeros((0, 4), int), np.zeros((0, W.shape[1]))
    Q = np.concatenate(Q).reshape(-1, 3)
    return Q, np.arange(len(Q)).reshape(-1, 4), np.concatenate(G)


def bump(v, middle, wide):
    return np.exp(-((v - middle) / wide) ** 2)


# ---------- things sewn on ----------
def loop(t, wanted, *values):
    """Values known at some angles of a closed line -> values at the wanted angles."""
    o = np.argsort(t)
    t = t[o]
    T = np.r_[t[-1] - 2 * np.pi, t, t[0] + 2 * np.pi]
    out = []
    for v in values:
        v = v[o]
        out.append(np.interp(wanted, T, np.r_[v[-1], v, v[0]]))
    return out


def around(v, times):
    for _ in range(times):
        v = (np.roll(v, 1, 0) + np.roll(v, -1, 0) + 2 * v) / 4
    return v


def sheet(n, m, closed=False):
    i, j = np.meshgrid(np.arange(n if closed else n - 1), np.arange(m - 1), indexing="ij")
    k = (i + 1) % n
    return np.stack([i * m + j, i * m + j + 1, k * m + j + 1, k * m + j], -1).reshape(-1, 4)


def thick(P, F, N, deep):
    """A sheet with two sides and closed edges. deep: how far the back lies behind the front."""
    e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)])
    _, i, c = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True)
    b, n = e[i[c == 1]], len(P)
    return np.concatenate([P, P - N * deep]), np.concatenate([F, F[:, ::-1] + n, np.stack([b[:, 1], b[:, 0], b[:, 0] + n, b[:, 1] + n], 1)])


def nearest(X, P):
    return np.array([((P - x) ** 2).sum(1).argmin() for x in X])
