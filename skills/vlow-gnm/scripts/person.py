"""A person from Google's GNM Body as one GLB file: body, face, hands, hair and clothes, with bones and the shapes of the face. Drawn by the part "gnm-person".

  python3 skills/vlow-gnm/scripts/person.py <person.json> <out.glb>
  python3 skills/vlow-gnm/scripts/person.py --model        is the model file here? Where it belongs, and where it comes from

Needs numpy. Without it, the Python inside Blender is used when Blender is installed. What person.json may hold is in SKILL.md.
"""
import glob
import json
import os
import struct
import subprocess
import sys
from pathlib import Path

URL = "https://huggingface.co/google/gnm-v4/resolve/main/v4_0/gnm_body.npz"
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
UNIT = 10  # scene units per metre, a good size for the lights and shadows of vlow-threejs


def model_file():
    if os.environ.get("GNM_BODY"):
        return Path(os.environ["GNM_BODY"]).expanduser()
    home = os.environ.get("GNM_CACHE_DIR") or (os.environ["XDG_CACHE_HOME"] + "/gnm/models" if os.environ.get("XDG_CACHE_HOME") else "~/.cache/gnm/models")
    return Path(home).expanduser() / "v4_0" / "gnm_body.npz"


try:
    import numpy as np
except ImportError:
    np = None
if np:
    import closet
    from patterns import MOTIFS, draw
    from cloth import bump, creases, hollows, stitches, Shell, Solid, Stance, around, drape, loop, nearest, sheet, thick as doubled

DEFAULT = {"height": 168, "build": 0, "woman": 0, "head": 1, "seed": 0, "variety": 1, "skin": "#B98058", "eyes": "#4A2C1A", "lips": 0.5,
           "hair": {"style": "short", "color": "#1B1411"}, "brows": 1, "glasses": None, "top": {"style": "tshirt", "color": "#EB5A2C"}, "bottom": {"style": "trousers", "color": "#2B3A55"},
           "over": None, "shoes": "#E9E4DA", "outfit": None, "raw": {}}
FABRICS = {"cotton": "shirts: a fine even weave", "jersey": "T-shirts: knitted ribs", "pique": "polos: small diamonds", "denim": "jeans: slanting threads, pale where it is worn", "twill": "chinos: slanting threads",
           "crepe": "gowns and scarves: soft and matt", "linen": "uneven threads", "satin": "smooth, with a sheen",
           "wool": "knitwear: thick soft ribs", "leather": "grained, with a shine"}
USUAL = {"tshirt": "jersey", "longsleeve": "jersey", "polo": "pique", "shirt": "cotton", "gamis": "crepe", "hijab": "crepe", "jacket": "twill", "cardigan": "wool"}
STYLES = {"hair": ("none", "buzz", "short", "bob", "bun", "hijab"), "top": ("tshirt", "longsleeve", "shirt", "polo", "gamis"), "bottom": ("trousers", "shorts"), "over": ("jacket", "cardigan")}


def linear(color):
    c = np.array([int(color[i:i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def ramp(x, a, b):
    n = np.clip((x - a) / (b - a), 0, 1)
    return n * n * (3 - 2 * n)


def unit(v):
    return v / (np.linalg.norm(v, axis=-1, keepdims=True) + 1e-12)


def level_chest(J, ix):
    """The height of a breast pocket."""
    return J[ix("spine_3")][1] + 0.42 * (J[ix("neck")][1] - J[ix("spine_3")][1])


# ---------- surfaces of four-cornered faces ----------
def normals(P, F):
    n, f = np.zeros_like(P), np.cross(P[F[:, 2]] - P[F[:, 0]], P[F[:, 3]] - P[F[:, 1]])
    for k in range(4):
        np.add.at(n, F[:, k], f)
    return unit(n)


def sides(F):
    return np.sort(np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)]), 1)


def smoothed(X, F, times, k=0.5, hold=None):
    """Even out a surface. Its open edges are evened out along themselves, so a hem stays a clean line."""
    e, c = np.unique(sides(F), axis=0, return_counts=True)
    be = e[c == 1]
    d, bd = (np.bincount(q.ravel(), minlength=len(X))[:, None] for q in (e, be))
    on = bd[:, 0] > 0
    for _ in range(times):
        a, b = np.zeros_like(X), np.zeros_like(X)
        for s, q in ((a, e), (b, be)):
            np.add.at(s, q[:, 0], X[q[:, 1]])
            np.add.at(s, q[:, 1], X[q[:, 0]])
        a = a / np.maximum(d, 1)
        a[on] = (b / np.maximum(bd, 1))[on]
        X = X + (a - X) * k * (1 if hold is None else hold[:, None])
    return X


def edge(F, n):
    """1 for points on an open edge, 0 elsewhere."""
    e, c = np.unique(sides(F), axis=0, return_counts=True)
    out = np.zeros(n)
    out[e[c == 1]] = 1
    return out


def split(F, *values):
    """Every face becomes four."""
    n = len(values[0])
    u, i = np.unique(sides(F), axis=0, return_inverse=True)
    i, c = i.reshape(4, -1).T + n, np.arange(len(F)) + n + len(u)
    return [np.concatenate([np.stack([F[:, k], i[:, k], c, i[:, k - 1]], 1) for k in range(4)])] + [np.concatenate([x, x[u].mean(1), x[F].mean(1)]) for x in values]


def cut(F, keep):
    u, i = np.unique(F[keep[F].all(1)], return_inverse=True)
    return u, i.reshape(-1, 4)


def hem(P, F, W, deep):
    """Gives the open edges of cloth a thickness."""
    e = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)])
    _, i, c = np.unique(np.sort(e, 1), axis=0, return_index=True, return_counts=True)
    b = e[i[c == 1]]
    u, j = np.unique(b, return_inverse=True)
    j = j.reshape(-1, 2) + len(P)
    return np.concatenate([P, P[u] - normals(P, F)[u] * deep]), np.concatenate([F, np.stack([b[:, 1], b[:, 0], j[:, 0], j[:, 1]], 1)]), np.concatenate([W, W[u]])


def rays(O, D, P, T):
    """First triangle each ray meets -> distance, triangle, and the shares of its corners. Distance is inf without one."""
    A, E1, E2 = P[T[:, 0]], P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]
    one, C = bool((O == O[0]).all()), unit(P[T].mean(1) - O[0])
    out = []
    for o, d in zip(O, D):
        pick = np.nonzero(C @ d > 0.93)[0] if one else np.nonzero(((np.cross(P[T[:, 0]] - o, d) ** 2).sum(1) < 0.03 ** 2))[0]
        if not len(pick):
            pick = np.arange(len(T))
        a, e1, e2 = A[pick], E1[pick], E2[pick]
        h = np.cross(d, e2)
        det = (e1 * h).sum(1)
        det = np.where(abs(det) < 1e-14, 1e-14, det)
        s = o - a
        u = (s * h).sum(1) / det
        q = np.cross(s, e1)
        v = (q @ d) / det
        t = (e2 * q).sum(1) / det
        t = np.where((u >= -1e-6) & (v >= -1e-6) & (u + v <= 1 + 1e-6) & (t > 1e-5), t, np.inf)
        i = int(t.argmin())
        out.append((t[i], pick[i], 1 - u[i] - v[i], u[i], v[i]))
    out = np.array(out)
    return out[:, 0], out[:, 1].astype(int), out[:, 2:]


def grid(n, m, closed=True):
    """Faces of n columns around and m rows down."""
    i, j = np.meshgrid(np.arange(n if closed else n - 1), np.arange(m - 1), indexing="ij")
    k = (i + 1) % n
    return np.stack([i * m + j, i * m + j + 1, k * m + j + 1, k * m + j], -1).reshape(-1, 4)


def tube(path, r, closed=False, k=8):
    path = np.asarray(path, float)
    t = unit(np.roll(path, -1, 0) - np.roll(path, 1, 0) if closed else np.gradient(path, axis=0))
    a = unit(np.cross(t, [0.13, 0.2, 0.97]))
    b, w = np.cross(t, a), np.linspace(0, 2 * np.pi, k, endpoint=False)
    P = path[:, None] + r * (np.cos(w)[None, :, None] * a[:, None] + np.sin(w)[None, :, None] * b[:, None])
    F = grid(k, len(path) + closed)  # columns around the tube, rows along it
    col, row = F // (len(path) + closed), F % (len(path) + closed)
    return P.reshape(-1, 3), (row % len(path)) * k + col


# ---------- the file ----------
class Glb:
    def __init__(self):
        self.bin, self.d = bytearray(), {"asset": {"version": "2.0", "generator": "VLOW vlow-gnm, shapes from Google GNM Body (Apache-2.0)"}, "bufferViews": [], "accessors": [], "meshes": [], "materials": [], "nodes": [], "skins": [], "scene": 0}

    def view(self, a, target=None):
        self.bin += b"\0" * (-len(self.bin) % 4)
        self.d["bufferViews"].append({"buffer": 0, "byteOffset": len(self.bin), "byteLength": a.nbytes, **({"target": target} if target else {})})
        self.bin += a.tobytes()
        return len(self.d["bufferViews"]) - 1

    def add(self, a, kind, target=None, limits=False, few=None):
        code = {"float32": 5126, "uint32": 5125, "uint16": 5123, "uint8": 5121}[a.dtype.name]
        r = {"componentType": code, "count": len(a) if kind != "SCALAR" else a.size, "type": kind}
        if limits:
            r |= {"min": a.min(0).tolist(), "max": a.max(0).tolist()}
        if few is not None:  # only the points that move
            r["sparse"] = {"count": len(few), "indices": {"bufferView": self.view(few.astype("<u4")), "componentType": 5125}, "values": {"bufferView": self.view(np.ascontiguousarray(a[few]))}}
        else:
            r["bufferView"] = self.view(np.ascontiguousarray(a), target)
        self.d["accessors"].append(r)
        return len(self.d["accessors"]) - 1

    def save(self, path):
        self.d["buffers"] = [{"byteLength": len(self.bin)}]
        j = json.dumps(self.d, separators=(",", ":")).encode()
        j += b" " * (-len(j) % 4)
        b = bytes(self.bin) + b"\0" * (-len(self.bin) % 4)
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        Path(path).write_bytes(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(b)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(b), b"BIN\0") + b)


def read_person(given):
    wrong = [k for k in given if k not in DEFAULT]
    if wrong:
        sys.exit(f"unknown: {', '.join(wrong)}. A person may have: {', '.join(DEFAULT)}")
    worn = {}
    if given.get("outfit"):  # a finished outfit; what the person names besides it comes first, part by part
        shelf = json.loads((HERE / "wardrobe.json").read_text(encoding="utf-8"))
        if given["outfit"] not in shelf:
            sys.exit(f"outfit: there is no \"{given['outfit']}\". Choose from: {', '.join(shelf)}")
        worn = {k: v for k, v in shelf[given["outfit"]].items() if k != "about"}
    given = {**given, **{k: {**worn[k], **given[k]} for k in worn if isinstance(worn[k], dict) and isinstance(given.get(k), dict) and given[k].get("style", worn[k].get("style")) == worn[k].get("style")}}
    me = {**DEFAULT, **worn, **given}
    gown = me["top"] and (me["top"] if isinstance(me["top"], str) else me["top"].get("style")) == "gamis"
    if gown and "bottom" not in given:
        me["bottom"] = None
    for k, styles in STYLES.items():
        v = me[k]
        v = {"style": "none"} if not v else {"style": v} if isinstance(v, str) else v
        me[k] = {**(DEFAULT[k] or {"color": "#2E3440"}), **v}
        if me[k]["style"] not in (*styles, "none"):
            sys.exit(f"{k}: there is no style \"{me[k]['style']}\". Choose from: {', '.join(styles)}, none")
    blue = linear(me["bottom"].get("color", "#000000"))
    for k in ("top", "bottom", "hair", "over"):  # blue trousers are jeans unless told otherwise
        usual = ("denim" if blue[2] > 1.35 * blue[0] and blue[2] > 0.05 else "twill") if k == "bottom" else USUAL.get(me[k]["style"], "cotton")
        me[k]["fabric"] = me[k].get("fabric") or usual
        if me[k]["fabric"] not in FABRICS:
            sys.exit(f"{k}: there is no fabric \"{me[k]['fabric']}\". Choose from: {', '.join(FABRICS)}")
    motif = me["top"].get("pattern")
    if motif:
        motif = {"style": motif} if isinstance(motif, str) else motif
        if motif.get("style") not in MOTIFS:
            sys.exit(f"top: there is no pattern \"{motif.get('style')}\". Choose from: {', '.join(MOTIFS)}")
        me["top"]["pattern"] = {"colors": ["#EAD8B2", "#A9672F"], "size": 26, **motif}
    return me


def make(given, out, keep=None):
    me, notes = read_person(given), []
    path = model_file()
    if not path.is_file():
        sys.exit(f"the GNM Body model is missing: {path}\nAsk the user before downloading it (75 MB, Apache-2.0): {URL}")
    m = np.load(path)
    T0, Q, IN = m["template_vertex_positions"].astype(float), m["quads"].astype(int), [str(n) for n in m["identity_names"]]
    names, parent = [str(n) for n in m["joint_names"]], m["joint_parent_indices"]
    ix, groups = names.index, {str(n): m["vertex_groups"][i] > 0 for i, n in enumerate(m["vertex_group_names"])}
    component = np.zeros(len(T0), int)  # 0 skin, 1 eyes, 2 clear front of the eyes, 3 teeth, 4 tongue
    component[groups["eye_interiors"]], component[groups["eye_exteriors"]] = 1, 2
    component[groups["upper_teeth_and_gums"] | groups["lower_teeth_and_gums"]], component[groups["tongue"]] = 3, 4
    faces = lambda *kinds: Q[np.isin(component[Q[:, 0]], kinds)]
    skin = faces(0)

    # ---------- who it is ----------
    dice, V_, J_ = np.random.default_rng(me["seed"]), m["vertex_identity_basis"], m["joint_identity_basis"]
    identity, bones = np.zeros(len(IN)), [i for i, n in enumerate(IN) if n.startswith("skel_")]
    if me["seed"]:
        z = dice.standard_normal(len(bones)) * 0.6 * me["variety"]
        z[0] = 0  # that one is the height
        identity[bones] = z @ m["skeletal_pca_mapping"]
        for kind, much in (("face_", 0.85), ("body_", 0.35), ("hand_", 0.6)):
            at = [i for i, n in enumerate(IN) if n.startswith(kind)]
            identity[at] = np.clip(dice.standard_normal(len(at)), -2, 2) * much * me["variety"]
        identity[IN.index("body_000")] = 0
    if not -2.5 <= me["build"] <= 4:
        notes.append("build beyond -2.5 to 4 no longer looks like a real body")
    identity[IN.index("body_000")] += me["build"]
    for n, v in json.loads((HERE / "woman.json").read_text(encoding="utf-8")).items():
        identity[IN.index(n)] += v * (1.7 * me["woman"] - 0.5)  # the average body lies between the two
    for k, v in me["raw"].items():
        if k not in IN:
            sys.exit(f"raw: the model has no number \"{k}\". It has skel_<bone>, body_000 to body_099, face_000 to face_099, teeth_, hand_ and eyes_")
        identity[IN.index(k)] += v
    tall = lambda V: V[:, 1].max() - V[:, 1].min()
    V = T0 + np.tensordot(identity, V_, 1)
    J = m["template_joint_positions"] + np.tensordot(identity, J_, 1)
    grow = m["skeletal_pca_mapping"][0]
    gv, gj = np.tensordot(grow, V_[bones], 1), np.tensordot(grow, J_[bones], 1)
    z = float(np.clip((me["height"] / 100 - tall(V)) / (tall(V + gv) - tall(V)), -2.2, 2.2))
    V, J = V + z * gv, J + z * gj
    size = me["height"] / 100 / tall(V)
    V, J = V * size, J * size
    W = m["skinning_weights"].T.astype(float)
    top = W[:, [ix("head"), ix("left_eye"), ix("right_eye")]].sum(1)
    big, hj = 1 + (me["head"] - 1) * top, J[ix("head")].copy()  # a larger head for a drawn look
    V = hj + (V - hj) * big[:, None]
    for n in ("left_eye", "right_eye"):
        J[ix(n)] = hj + (J[ix(n)] - hj) * me["head"]
    # the inside of the mouth keeps a little distance from the skin, whatever face the numbers make
    lipline = T0[groups["upper_lip"] | groups["lower_lip"]]
    inner = np.nonzero(groups["mouth_sock"] & ~(groups["upper_lip"] | groups["lower_lip"]))[0]
    far = np.array([np.sqrt(((lipline - q) ** 2).sum(1).min()) for q in T0[inner]])
    V[inner, 2] -= 0.006 * size * ramp(far, 0.001, 0.008)
    V[np.isin(component, (3, 4)), 2] -= 0.0025 * size
    shapes = json.loads((HERE / "faces.json").read_text(encoding="utf-8"))
    E = m["expression_basis"].reshape(383, -1)
    move = {k: (np.asarray(v) @ E).reshape(-1, 3) * size * big[:, None] for k, v in shapes.items()}
    N = normals(V, skin)
    x, y, z_ = T0.T  # places are found on the average body: a point is the same place on everybody
    H = me["head"] * size  # scale of things worn on the head

    pieces = []

    own_normals, prints = {}, {}

    def piece(name, P, F, w, material, color=None, delta=None, normal=None):
        own_normals[name] = normal
        pieces.append((name, P, F, w, material, color, delta))

    def strands(roots, width, tint_, facing):
        """Hairs as thin ribbons. roots: (hairs, points along each, 3). facing: the direction each point is lit from, same shape."""
        n, m_ = roots.shape[:2]
        side_ = unit(np.cross(np.gradient(roots, axis=1), facing))
        wide_ = (width * np.sqrt(np.clip(1 - np.linspace(0, 1, m_) ** 3, 0, 1)))[..., None] if np.ndim(width) == 0 else width[..., None]
        P = np.stack([roots - side_ * wide_ / 2, roots + side_ * wide_ / 2], 2)
        i, j = np.meshgrid(np.arange(n), np.arange(m_ - 1), indexing="ij")
        k = (i * m_ + j) * 2
        F = np.stack([k, k + 1, k + 3, k + 2], -1).reshape(-1, 4)
        return P.reshape(-1, 3), F, np.repeat(facing.reshape(-1, 3), 2, 0), np.repeat(np.repeat(tint_, m_, 0), 2, 0)

    def material(color, rough, metal=0.0, bumps=None, clear=None, fabric=None):
        c = [round(float(v), 4) for v in (linear(color) if isinstance(color, str) else color)]
        r = {"pbrMetallicRoughness": {"baseColorFactor": [*c, clear or 1], "roughnessFactor": rough, "metallicFactor": metal}, "doubleSided": True}
        return r | ({"extras": {"grain": bumps}} if bumps else {"extras": {"fabric": fabric}} if fabric else {}) | ({"alphaMode": "BLEND"} if clear else {})

    def thread(P, F, w, lines, color):
        """The seams of a garment as rows of stitches. lines: a number per point and seam, 0 on the seam, nan where it has none."""
        n = normals(P, F)
        Q = [stitches(P, F, n, w, v) for v in lines.T]
        k = np.cumsum([0] + [len(q[0]) for q in Q])
        old = next((q for q in pieces if q[0] == "Stitches"), None)
        new = [np.concatenate([q[0] for q in Q]), np.concatenate([q[1] + i for q, i in zip(Q, k)]), np.concatenate([q[2] for q in Q])]
        c = np.tile(np.asarray(color, float), (len(new[0]), 1))
        if old:
            pieces.remove(old)
            new, c = [np.concatenate([old[1], new[0]]), np.concatenate([old[2], new[1] + len(old[1])]), np.concatenate([old[3], new[2]])], np.concatenate([old[5], c])
        if len(new[0]):
            piece("Stitches", *new, material([1, 1, 1], 0.7), c)

    # ---------- clothes ----------
    arm, along = np.zeros(len(T0)), np.zeros(len(T0))
    J0 = m["template_joint_positions"]
    for s in ("left", "right"):
        a = W[:, [i for i, n in enumerate(names) if n.startswith(s) and any(q in n for q in ("_arm", "_elbow", "_hand"))]].sum(1)
        arm, q = np.maximum(arm, a), a > 0.5
        A, B, C = (J0[ix(s + n)] for n in ("_arm", "_elbow", "_hand"))
        upper, lower = B - A, C - B
        u, l = ((T0[q] - A) @ upper) / (upper @ upper), ((T0[q] - B) @ lower) / (lower @ lower)
        along[q] = np.where(l > 0, 1 + l, np.minimum(u, 1))
    isarm, isskin = arm > 0.5, component == 0
    arms_of = [i for i, n in enumerate(names) if any(q in n for q in ("_arm", "_elbow", "_hand"))]
    collar = 1.426 + (0.085 - z_) * 0.27
    hidden, trousers = np.zeros(len(T0), bool), None
    shoe = None
    if me["shoes"]:
        u, F = cut(Q, isskin & (y < 0.088))
        P = smoothed(V[u] + N[u] * 0.010 * size, F, 26)
        P += normals(P, F) * 0.010 * size
        F, P, w = split(F, P, W[u])
        P = smoothed(P, F, 4)
        floor = V[:, 1].min() - 0.016 * size
        rubber = 0.026 * size
        P[:, 1] = np.maximum(P[:, 1], floor + 0.012 * size)
        c, sn = linear(me["shoes"]), normals(P, F)
        shoe = (P, sn, w)
        P2, F2, w2 = hem(P, F, w, 0.007)
        paint_, seams_ = np.ones(len(P)), np.full((len(P), 3), np.nan)
        for s, k in (("left", 1), ("right", -1)):  # toe cap, heel piece and the stays of the laces
            q = P[:, 0] * k > 0
            A_, B_ = J[ix(s + "_foot")], J[ix(s + "_toe_base")]
            on_ = unit((B_ - A_)[[0, 2]])
            r_ = P[q][:, [0, 2]] - A_[[0, 2]]
            l_, c_, h_ = r_ @ on_, r_ @ np.array([on_[1], -on_[0]]) / size, (P[q, 1] - floor) / size
            g_ = (l_ - l_.min()) / np.ptp(l_)
            toe_, heel_ = g_ + 22 * c_ ** 2 - 0.84, 0.20 - 1.1 * (h_ - 0.03) - g_
            stay_ = np.where((g_ > 0.40) & (g_ < 0.74), abs(c_) - 0.029, np.nan)
            seams_[q] = np.stack([toe_ * 0.25, heel_ * 0.25, stay_], 1)
            paint_[q] = (1 - 0.13 * (toe_ > 0)) * (1 - 0.20 * (heel_ > 0)) * (1 - 0.07 * (np.nan_to_num(stay_, nan=1) < 0))
        paint_ *= 1 - 0.40 * np.nan_to_num(np.exp(-(seams_ / 0.0035) ** 2)).max(1)
        S_ = [stitches(P, F, sn, w, seams_[:, i] + d_, step=0.0036, long_=0.0024) for i, d_ in ((0, -0.004), (1, -0.004), (2, -0.004))]
        bits = [(P2, F2, w2, np.concatenate([paint_, np.full(len(P2) - len(P), 0.7)])[:, None] * c)]
        bits += [(q[0], q[1], q[2], np.ones((len(q[0]), 1)) * (c * 0.55 + 0.25)) for q in S_ if len(q[0])]
        for s, k in (("left", 1), ("right", -1)):
            mine = np.nonzero(P[:, 0] * k > 0)[0]
            low_ = P[mine][P[mine, 1] < floor + 0.045 * size][:, [0, 2]]
            hull = []  # the outline of the foot on the ground
            for run in (low_[np.lexsort(low_.T[::-1])], low_[np.lexsort(low_.T[::-1])][::-1]):
                part = []
                for q in run:
                    while len(part) > 1 and (part[-1] - part[-2]) @ ((q - part[-2])[::-1] * [1, -1]) <= 0:
                        part.pop()
                    part.append(q)
                hull += part[:-1]
            hull = np.array(hull)
            l_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(np.r_[hull, hull[:1]], axis=0), axis=1))]
            g_ = np.linspace(0, l_[-1], 96, endpoint=False)
            o = np.stack([np.interp(g_, l_, np.r_[hull[:, i], hull[:1, i]]) for i in (0, 1)], 1)
            for _ in range(10):
                o = (np.roll(o, 1, 0) + np.roll(o, -1, 0) + 2 * o) / 4
            out_ = np.roll(o, -1, 0) - np.roll(o, 1, 0)
            out_ = unit(np.stack([out_[:, 1], -out_[:, 0]], 1))
            heel, toe = J[ix(s + "_foot")], J[ix(s + "_toe_base")]
            ahead_ = unit((toe - heel)[[0, 2]])
            far_ = (o - o.mean(0)) @ ahead_
            back_, tip_ = ramp(far_, 0.02, -0.10), ramp(far_, 0.06, 0.13)
            rows = [(-0.030, 0, 0), (0.0005, 0, 0), (0.0035, 0.004, 0), (0.0040, 0.45, 0), (0.0025, 0.50, 0), (0.0040, 0.55, 0), (0.0035, 0.94, 0), (0.0010, 1, 0), (-0.010, 1.0, 0)]
            G = np.stack([np.c_[o[:, 0] + out_[:, 0] * a_ * size, floor + (rubber * (1 + 0.35 * back_ + 0.10 * tip_)) * b_ + 0.012 * size * tip_ ** 2 * (1 - b_), o[:, 1] + out_[:, 1] * a_ * size] for a_, b_, _ in rows], 1)
            f, G = sheet(96, len(rows), True), G.reshape(-1, 3)
            f = f if (normals(G, f) * (G - G.mean(0)))[:, [0, 2]].sum() > 0 else f[:, ::-1]
            tone = np.tile([0.2, 0.2, 0.45, 0.72, 0.40, 0.72, 0.74, 0.70, 0.5], 96)[:, None] * [1, 0.98, 0.93]
            bits.append((G, f, w[mine[nearest(G, P[mine])]], tone))
            # laces lie across the instep
            T_ = np.concatenate([F[:, :3], F[:, [0, 2, 3]]])
            T_ = T_[(P[T_, 0] * k > 0).all(1)]
            across = np.array([ahead_[1], -ahead_[0]])
            for i_ in range(5):
                m_ = heel[[0, 2]] + ahead_ * (0.062 + 0.0145 * i_) * size
                g_ = m_ + across * (np.linspace(-1, 1, 9) * (0.021 - 0.001 * i_) * size)[:, None] + ahead_ * (0.004 * (-1) ** i_ * np.linspace(-1, 1, 9) * size)[:, None]
                d_, tri, b_ = rays(np.c_[g_[:, 0], np.full(9, floor + 0.3), g_[:, 1]], np.tile([0, -1.0, 0], (9, 1)), P, T_)
                if not np.isfinite(d_).all():
                    continue
                line_ = np.c_[g_[:, 0], floor + 0.3 - d_, g_[:, 1]] + unit((sn[T_[tri]] * b_[..., None]).sum(1)) * (np.r_[-0.002, np.full(7, 0.0022), -0.002] * size)[:, None]
                G, f = tube(line_, 0.0030 * size)
                bits.append((G, f, np.repeat((w[T_[tri]] * b_[..., None]).sum(1), 8, 0), np.ones((len(G), 3)) * 0.78))
        k = np.cumsum([0] + [len(q[0]) for q in bits])
        piece("Shoes", np.concatenate([q[0] for q in bits]), np.concatenate([q[1] + i for q, i in zip(bits, k)]), np.concatenate([q[2] for q in bits]), material([1, 1, 1], 0.7), np.concatenate([q[3] for q in bits]))
        hidden |= y < 0.065
    if me["bottom"]["style"] != "none":
        short = me["bottom"]["style"] == "shorts"
        low = 0.50 if short else 0.062
        zone = isskin & ~isarm & (y < 0.99) & (y > low)
        u, F = cut(Q, zone)
        wide = {"slim": 0.45, "regular": 1.0, "loose": 1.9}[me["bottom"].get("fit", "regular")]
        yu = y[u]
        P = V[u] + N[u] * (0.004 + wide * (0.020 * ramp(yu, 0.88, low) + (0 if short else 0.012 * ramp(yu, 0.50, 0.1))))[:, None] * size
        P = smoothed(P, F, 30, hold=ramp(yu, 1.0, 0.94))
        use = np.unique(skin[(y[skin].min(1) < 1.08) & ~isarm[skin].any(1)])
        fs = skin[(y[skin].min(1) < 1.08) & ~isarm[skin].any(1)]
        q, nb = split(fs, V, N)[1:]
        used = np.unique(split(fs, V)[0])
        q, nb = q[used], unit(nb[used])
        if shoe:
            q, nb = np.concatenate([q, shoe[0]]), np.concatenate([nb, shoe[1]])
        legs = Solid(q, nb)
        for _ in range(4):  # the seam at the foot starts outside the shoe
            o_, way = legs.depth(P)
            P = smoothed(P + way * (np.clip(0.007 * size - o_, 0, 0.02) * (yu < 0.2))[:, None], F, 2, hold=(yu < 0.2) * 1.0)
        long_ = 1 + 0.11 * ramp(yu, 0.66, 0.40) * (not short)
        held = ((yu > 0.975) | ((yu < low + 0.012) & (not short))) * 1.0
        P0 = P
        X = drape(P0, F, P0, legs, 0.004 * size, held, steps=130, longer=(np.tile([0, 1.0, 0], (len(u), 1)), long_))
        F, P, P0, w, h, ld = split(F, X, P0, W[u], yu[:, None], long_[:, None])
        held = ((h[:, 0] > 0.975) | ((h[:, 0] < low + 0.012) & (not short))) * 1.0
        hh_ = h[:, 0]
        full = (0.07 * bump(hh_, 0.50, 0.07) + 0.10 * bump(hh_, 0.15, 0.07) * (not short) + 0.05 * bump(hh_, 0.83, 0.05)) * (0.6 + 0.4 * wide)
        P = drape(P, F, P0, legs, 0.004 * size, held, steps=80, longer=(np.tile([0, 1.0, 0], (len(P), 1)), ld[:, 0] + full), stiff=0.02)
        P = smoothed(P, F, 1, 0.3)
        up = np.zeros(len(P))
        for e_ in (1, -1):
            q = P[:, 0] * e_ > 0
            hy = P0[q, 1]
            mid_ = np.array([[*P0[q][abs(hy - v) < 0.03 * size][:, [0, 2]].mean(0)] if (abs(hy - v) < 0.03 * size).any() else [0, 0] for v in np.linspace(hy.min(), hy.max(), 40)])
            c_ = np.stack([np.interp(hy, np.linspace(hy.min(), hy.max(), 40), mid_[:, i]) for i in (0, 1)], 1)
            t = np.arctan2((P0[q, 0] - c_[:, 0]) * e_, P0[q, 2] - c_[:, 1])  # 0 is the front, 90 degrees the outside
            spots = [(4, 0.80, -0.55, 0.045, 0.2, 24, 12, 0.15, 0.006, 0.010), (3, 0.79, np.pi - 0.5, 0.05, 0.3, -20, 12, 0.14, 0.006, 0.012)]
            if not short:
                spots += [(6, 0.49, np.pi, 0.075, 0.5, 0, 24, 0.13, 0.0075, 0.010), (3, 0.47, 1.4, 0.05, 0.3, -28, 14, 0.13, 0.005, 0.011), (3, 0.47, -1.4, 0.05, 0.3, 28, 14, 0.13, 0.005, 0.011),
                          (7, 0.155, 0.6, 0.075, 2.6, 0, 14, 0.17, 0.0085, 0.010), (3, 0.30, 0.5, 0.06, 1.8, 30, 40, 0.16, 0.0045, 0.013)]
            up[q] = creases(hh_[q], t, 0.085, spots, seed=9 + e_)
        P = P + normals(P, F) * (up * size * (0.5 + 0.5 * wide) * (1 - held))[:, None]
        q = np.nonzero(h[:, 0] < 0.94)[0]  # the waistband itself would leave a line in the top
        trousers = (P[q], normals(P, F)[q], w[q])
        cloth_, tint_ = me["bottom"]["fabric"], linear(me["bottom"]["color"])
        rim_ = np.nonzero((edge(F, len(P)) > 0) & (hh_ < 0.9))[0]
        away = np.full(len(P), np.nan)
        q = hh_ < low + 0.09
        away[q] = np.sqrt(((P[q][:, None] - P[rim_][None]) ** 2).sum(-1).min(1))
        turned = np.zeros(len(P))
        for e_ in (1, -1):
            q = P[:, 0] * e_ > 0
            turned[q] = np.arctan2(P0[q, 0] * e_ - 0.095 * size, P0[q, 2] - P0[q, 2].mean())
        only = lambda v, q: np.where(q, v, np.nan)
        side_ = abs(P0[:, 0]) / size
        front, back_ = P0[:, 2] > P0[hh_ > 0.8, 2].mean(), P0[:, 2] < P0[hh_ > 0.8, 2].mean()
        patch = np.maximum(abs(side_ - 0.088) / 0.062, np.where(hh_ < 0.85, (0.85 - hh_ + 0.0) / (0.075 - 0.25 * abs(side_ - 0.088)), (hh_ - 0.85) / 0.075)) - 1
        out_seam = np.where(abs(turned - np.pi / 2) < 0.8, turned - np.pi / 2, np.nan) * 0.09
        slant = (hh_ - 0.955) + (side_ - 0.085) * 1.55
        lines = [away - (0.018 if short else 0.014), out_seam - 0.0035]
        if cloth_ == "denim":
            lines += [out_seam + 0.0035, only(patch, back_ & (hh_ > 0.74)), only(patch + 0.09, back_ & (hh_ > 0.74))]
        lines += [only(slant, front & (side_ < 0.165) & (hh_ > 0.80)), only(slant + 0.008, front & (side_ < 0.165) & (hh_ > 0.80))]
        lines = np.stack(lines, 1)
        n_ = normals(P, F)
        shade = hollows(P, F, n_)
        with np.errstate(invalid="ignore"):
            shade *= 1 - 0.30 * np.nan_to_num(np.exp(-(out_seam / 0.004) ** 2)) - 0.22 * np.nan_to_num(np.exp(-(lines[:, -2] / 0.004) ** 2)) - (0.14 * np.nan_to_num(np.exp(-(patch * 0.06 / 0.004) ** 2)) * (back_ & (hh_ > 0.74)) if cloth_ == "denim" else 0)
        shade = shade[:, None] * np.ones(3)
        if cloth_ == "denim":  # rubbed pale where it is worn: thighs, knees, seat and the crests of the folds
            rub = bump(turned, 0.1, 0.75) * (0.75 * bump(hh_, 0.68, 0.14) + 0.45 * bump(hh_, 0.48, 0.06)) + 0.45 * bump(hh_, 0.84, 0.07) * np.exp(-((abs(turned) - 2.8) / 0.6) ** 2)
            rub = rub + np.clip(up / 0.006, 0, 1) * 0.35 + np.nan_to_num(np.exp(-(away / 0.004) ** 2)) * 0.5
            rub = np.clip(rub, 0, 1)[:, None] * 0.55
            pale = tint_ * 0.45 + np.array([0.15, 0.27, 0.46]) * 0.55
            colour = (tint_ * (1 - rub) + pale * rub) * shade
        else:
            colour = tint_ * shade
        thread(P, F, w, lines, np.array(linear(me["bottom"]["stitches"])) if me["bottom"].get("stitches") else np.array(linear("#C98A3E")) if cloth_ == "denim" else tint_ * 0.62)
        n_ = len(P)
        P, F, w = hem(P, F, w, 0.006)
        colour = np.concatenate([colour, np.tile(tint_ * 0.6, (len(P) - n_, 1))])
        piece("Bottom", P, F, w, material(me["bottom"]["color"], 0.88, fabric=cloth_), colour / np.maximum(tint_, 0.004))
        hidden |= ~isarm & (y < 0.95) & (y > low + 0.03)
    navel = (component == 0) & (abs(x) < 0.05) & (y > 0.96) & (y < 1.14) & (z_ > 0.05)  # cloth goes straight over it
    # cloth is draped with the arms down and the elbows a little bent
    turns = {}
    for s, k in (("left", -1), ("right", 1)):
        turns[ix(s + "_arm")] = ((0, 0, 1.0), k * float(np.clip(24 - 6 * me["build"], 8, 24)))
        turns[ix(s + "_elbow")] = (tuple(unit(np.array([-0.75, 0.66 * -k, 0]))), 24)
    stance = Stance(J, parent, turns)
    Bs, Bw, Bn = split(skin, np.where(navel[:, None], smoothed(V, skin, 40, hold=navel * 1.0), V), W, N)[1:]
    use = np.unique(split(skin, V)[0])
    use = use[(Bs[use, 1] > V[:, 1].min() + (0 if me["top"]["style"] == "gamis" else 0.55) * size)]
    pts, dirs = stance.put(Bs[use], Bw[use]), stance.along(unit(Bn[use]), Bw[use])
    if trousers:
        pts, dirs = np.concatenate([pts, trousers[0]]), np.concatenate([dirs, trousers[1]])
    pw, bare_ = Bw[use], len(use)
    if shoe and me["top"]["style"] == "gamis":
        pts, dirs, pw = np.concatenate([pts, shoe[0]]), np.concatenate([dirs, shoe[1]]), np.concatenate([pw, shoe[2]])
    if trousers:
        pw = np.concatenate([pw, trousers[2]])
    solid = Solid(pts, dirs)
    body_ = len(pts)

    def garment(top):
        """A garment out of the closet, sewn now if this is its first time."""
        lady = me["woman"] >= 0.5
        file = closet.place(model_file(), top, lady)
        if not (file and file.is_file()):
            print(f"sewing: {top['style']} for {'women' if lady else 'men'}, once", file=sys.stderr)
            made = {}
            make({"seed": 0, "height": 162 if lady else 170, "woman": 1.0 if lady else 0.0, "hair": {"style": "none"}, "over": None, "top": {**top, "color": "#FFFFFF", "pattern": {"style": "check", "size": 100}}}, None, made)
            closet.save(file, made)
        return dict(np.load(file)) if file else made

    ready = None
    if me["top"]["style"] not in ("none", "gamis") and keep is None and not me["top"].get("sewn"):  # made once, worn by everybody
        ready = garment(me["top"])
    if ready:
        kind, short = me["top"]["style"], me["top"].get("sleeves", "short" if me["top"]["style"] in ("tshirt", "polo") else "long") == "short"
        end = 0.66 if short else 1.88
        collar = collar + (0.004 - 0.024 * ramp(z_, 0.0, 0.07) if kind in ("tshirt", "longsleeve") else -0.004)
        X, B = closet.wear(ready, V[isskin], Solid(stance.back(pts, pw), unit(np.einsum("nij,nj->ni", np.linalg.inv(stance.of(pw)[0]), dirs))), 0.0045 * size)
        F, w = ready["F"], ready["w"].astype(float)
        cloth = material([1, 1, 1], 0.9, fabric=me["top"]["fabric"])
        n = int(ready["main"])
        dim = np.ones((len(X), 1))
        dim[:n, 0] = hollows(X[:n], ready["Fs"], normals(X[:n], ready["Fs"]))
        seamed = linear(me["top"]["color"])
        if me["top"].get("pattern"):
            motif = me["top"]["pattern"]
            cloth["picture"] = draw(motif["style"], me["top"]["color"], motif["colors"])
            prints["Top"] = ready["uv"] / (motif["size"] / 100)
        if len(B):
            piece("Buttons", B, ready["Bf"], ready["Bw"].astype(float), material(me["top"].get("buttons", "#F1EEE6"), 0.35))
        piece("Top", X, F, w, cloth, (1.0 if "picture" in cloth else linear(me["top"]["color"])) * ready["shade"] * dim)
        thread(X[:n], ready["Fs"], w[:n], ready["lines"].astype(float), linear(me["top"]["stitches"]) if me["top"].get("stitches") else seamed * 0.72)
        pts, dirs, pw = np.concatenate([pts, stance.put(X[:n], w[:n])]), np.concatenate([dirs, normals(stance.put(X[:n], w[:n]), ready["Fs"])]), np.concatenate([pw, w[:n]])
        hidden |= np.where(isarm, along < end - (0.07 if short else 0.12), (y > 0.90) & (y < collar - 0.03))
    elif me["top"]["style"] != "none":
        kind, short = me["top"]["style"], me["top"].get("sleeves", "short" if me["top"]["style"] in ("tshirt", "polo") else "long") == "short"
        loose = {"slim": 0.4, "regular": 1.0, "loose": 1.7}[me["top"].get("fit", "regular")]
        end = 0.66 if short else 1.88
        collar = collar + (0.004 - 0.024 * ramp(z_, 0.0, 0.07) if kind in ("tshirt", "longsleeve", "gamis") else -0.004)
        tail = 0.93 if kind == "gamis" else 0.835 + (0.045 * ramp(abs(x), 0.05, 0.17) if kind == "shirt" else 0)
        u, F = cut(Q, isskin & np.where(isarm, along < end, (y > tail) & (y < collar)))
        yu, au, lu, wu = y[u], isarm[u], along[u], W[u]
        near = np.clip((collar[u] - yu) / 0.10, 0, 1)  # 0 at the neckline
        near = np.where(au, 1, near)
        # the pattern: wider than the body, straight from the chest down, sleeves as even tubes
        P = V[u] + N[u] * ((0.006 + 0.010 * loose * np.where(au, 0.75 if not short else 1.0, 1)) * (0.25 + 0.75 * near) + 0.016 * loose * ramp(yu, 1.10, 0.93) * ~au)[:, None] * size
        body = np.nonzero(~au & (yu < 1.30))[0]
        mid = P[body][:, [0, 2]].mean(0)
        d = P[body][:, [0, 2]] - mid
        rr, an = np.hypot(*d.T), np.arctan2(d[:, 0], d[:, 1])
        order, wide = np.argsort(-P[body, 1]), np.zeros(72)
        for i in order:
            k = int((an[i] + np.pi) / (2 * np.pi) * 72) % 72
            wide[k] = max(wide[k], rr[i])
            new = max(rr[i], (0.90 + 0.05 * loose) * wide[k])
            P[body[i], [0, 2]] = mid + d[i] / rr[i] * (rr[i] + (new - rr[i]) * float(ramp(yu[body[i]], 1.30, 1.16)))
        P = smoothed(P, F, 30, hold=0.15 + 0.85 * near)
        axis = np.tile([0, 1.0, 0], (len(u), 1))
        extra = np.where(au, 1 + (0.075 if not short else 0.02) * ramp(lu, 0.25, 0.7), 1.0)
        for s in ("left", "right"):
            q = au & (np.sign(x[u]) == (1 if s == "left" else -1))
            A, B, C = (J[ix(s + n)] for n in ("_arm", "_elbow", "_hand"))
            axis[q] = np.where((lu[q] > 1)[:, None], unit(C - B), unit(B - A))
        w0 = smoothed(wu, F, 4)
        if kind == "gamis":  # the skirt grows out of the lower edge, one column for every point of it
            d_ = np.concatenate([F[:, [i, (i + 1) % 4]] for i in range(4)])
            _, i, c = np.unique(np.sort(d_, 1), axis=0, return_index=True, return_counts=True)
            after = {int(a): int(b) for a, b in d_[i[c == 1]] if max(yu[a], yu[b]) < tail + 0.05 and not (au[a] or au[b])}
            ring_ = [next(iter(after))]
            while after[ring_[-1]] != ring_[0] and len(ring_) <= len(after):
                ring_.append(after[ring_[-1]])
            ring_ = np.array(ring_)
            n, m_ = len(ring_), 46
            s_ = np.linspace(0, 1, m_ + 1)[1:]
            top_, c_ = P[ring_], P[ring_].mean(0)
            low_ = V[:, 1].min() + 0.030 * size
            out_ = unit((top_ - c_) * [1, 0, 1])
            t = np.arctan2(out_[:, 0], out_[:, 2])
            flare = (0.075 + 0.055 * loose) * size
            pleat = 0.5 * np.sin(13 * t + 1.6 * np.sin(2 * t + 0.6)) + 0.35 * np.sin(21 * t + 1.1 * np.sin(3 * t))
            wide_ = flare * s_[None] ** 0.9 + 0.030 * size * pleat[:, None] * np.minimum(1, s_ * 1.6)[None]
            skirt = top_[:, None] * [1, 0, 1] + out_[:, None] * wide_[..., None] + np.array([0, 1.0, 0]) * (top_[:, 1:2] + (low_ - top_[:, 1:2]) * s_)[..., None]
            legs_ = np.zeros((n, len(names)))
            side_ = ramp(top_[:, 0], -0.09 * size, 0.09 * size)
            legs_[:, ix("left_leg")], legs_[:, ix("right_leg")] = side_, 1 - side_
            hip = np.eye(len(names))[ix("hips")]
            sw = w0[ring_][:, None] * (1 - ramp(s_, 0, 0.25))[None, :, None] + (hip * 0.7 + legs_ * 0.3)[:, None] * ramp(s_, 0, 0.25)[None, :, None]
            id_ = np.c_[ring_, len(P) + np.arange(n * m_).reshape(n, m_)]
            nx = np.roll(id_, -1, 0)
            F = np.concatenate([F, np.stack([nx[:, :-1], id_[:, :-1], id_[:, 1:], nx[:, 1:]], -1).reshape(-1, 4)])
            more_ = n * m_
            P, w0 = np.concatenate([P, skirt.reshape(-1, 3)]), np.concatenate([w0, sw.reshape(more_, -1)])
            axis, extra = np.concatenate([axis, np.tile([0, 1.0, 0], (more_, 1))]), np.r_[extra, np.ones(more_)]
            near, au, lu = np.r_[near, np.ones(more_)], np.r_[au, np.zeros(more_, bool)], np.r_[lu, np.zeros(more_)]
        held_ = lambda ar, al, nr: np.where(ar, (al > end - 0.10) * (not short), nr < 0.16) * 1.0
        room = lambda P: (0.004 + 0.008 * ramp(P[:, 1], 1.16 * size, 0.95 * size) * (me["bottom"]["style"] != "none")) * size
        gap = room(P)
        X = drape(stance.put(P, w0), F, P, solid, gap, weight=2.4e-5, held=held_(au, lu, near), steps=190, longer=(axis, extra))
        F, X, P, w, ax, ex, nr, ar, al = split(F, X, P, w0, axis, extra[:, None], near[:, None], au[:, None] * 1.0, lu[:, None])
        nr, ar, al = nr[:, 0], ar[:, 0] > 0.5, al[:, 0]
        X = smoothed(X, F, 2)
        # a little more cloth where a body bends, which has to go somewhere: folds
        ease = {"slim": 0.6, "regular": 1.0, "loose": 1.35}[me["top"].get("fit", "regular")]
        yt = P[:, 1] / size
        full = np.where(ar, (0.10 * bump(al, 1.0, 0.28) + 0.09 * bump(al, 1.62, 0.22)) * (not short) + 0.05 * bump(al, 0.12, 0.2),
                        0.055 * bump(yt, 1.06, 0.07) + 0.035 * bump(yt, 1.27, 0.07) * ramp(abs(P[:, 0]) / size, 0.05, 0.15)) * ease * (0.6 if kind == "gamis" else 1)
        ax = unit(ax)
        X = drape(X, F, P, solid, room(P), held_(ar, al, nr), weight=2.4e-5, steps=90, longer=(ax, ex[:, 0] + full), stiff=0.02)
        X = smoothed(X, F, 1, 0.3)
        up = np.zeros(len(P))
        q, k = ~ar, ease * size
        t = np.arctan2(P[:, 0] - P[q, 0].mean(), P[:, 2] - P[q, 2].mean())
        spots = []
        for e_ in (1, -1):
            spots += [(4, 1.235, e_ * 1.05, 0.05, 0.15, e_ * 52, 14, 0.17, 0.0055, 0.011), (3, 1.23, e_ * 2.15, 0.05, 0.15, -e_ * 50, 14, 0.16, 0.005, 0.012),
                      (5, 1.05, e_ * 1.5, 0.075, 0.55, e_ * 6, 20, 0.17, 0.0065, 0.010), (2, 1.00, e_ * 0.55, 0.05, 0.2, e_ * 62, 14, 0.20, 0.004, 0.015)]
        spots += [(4, 1.09, np.pi, 0.06, 0.4, 0, 16, 0.20, 0.0055, 0.012)]
        up[q] = creases(P[q, 1] / size, t[q], 0.155, spots, seed=4) * (0.75 if kind == "gamis" else 1)
        for s, e_ in (("left", 1), ("right", -1)):
            q = ar & (np.sign(P[:, 0]) == e_)
            A, B, C = (J[ix(s + n)] for n in ("_arm", "_elbow", "_hand"))
            b_ = unit(C - A)
            r_, u_ = P[q] - A, unit(np.cross(b_, [0, 0, 1.0])) * e_  # 0 is the front, 90 degrees the underside
            bend, stop = (B - A) @ b_ / size, (C - A) @ b_ / size
            spots = [(3, 0.09, 1.5, 0.04, 0.4, 35, 20, 0.10, 0.005, 0.010)]
            if not short:
                spots += [(7, bend, 0.35, 0.075, 0.5, 0, 30, 0.12, 0.0075, 0.009), (3, bend, 2.9, 0.05, 0.4, 0, 25, 0.10, 0.0045, 0.010),
                          (6, stop - 0.105, 1.2, 0.055, 2.4, 0, 14, 0.12, 0.0065, 0.008), (3, bend * 0.55, 0.9, 0.05, 1.2, 40, 25, 0.13, 0.0045, 0.012)]
            up[q] = creases(r_ @ b_ / size, np.arctan2(r_ @ u_, r_[:, 2]), 0.058, spots, seed=6 + e_)
        X = X + normals(X, F) * (up * k * (1 - held_(ar, al, nr)) * np.clip(nr * 1.6, 0, 1))[:, None]
        # seams: along the hems, and where a sleeve meets the trunk
        rim_ = edge(F, len(X)) > 0
        lines = []
        for q, i, many in ((~ar & (yt < 1.1), rim_ & ~ar & (yt < 1.1), 0.02 if kind != "shirt" else 0.007), (ar & (al > 0.3), rim_ & ar & (al > 0.3), 0.018)):
            v = np.full(len(X), np.nan)
            if i.any() and (short or not i[ar].any()):
                near_ = np.nonzero(q)[0]
                for part in np.array_split(near_, max(1, len(near_) // 2000)):
                    v[part] = np.sqrt(((X[part][:, None] - X[i][None]) ** 2).sum(-1).min(1))
                v[v > 0.05] = np.nan
            lines += [v - many] + ([v - many - 0.004] if kind != "shirt" and kind != "gamis" else [])
        hole = w[:, arms_of].sum(1) - 0.5
        hole[(abs(hole) > 0.45)] = np.nan
        lines = np.stack(lines + [hole + 0.06], 1)
        seam_ = 1 - 0.30 * np.nan_to_num(np.exp(-(hole / 0.05) ** 2))
        sewn = (P.copy(), ar.copy())
        P = stance.back(X, w)
        cloth = material([1, 1, 1], 0.9, fabric=me["top"]["fabric"])
        if me["top"].get("pattern"):
            motif = me["top"]["pattern"]
            cloth["picture"] = draw(motif["style"], me["top"]["color"], motif["colors"])
        surface = (P.copy(), F.copy(), w.copy())
        pts, dirs, pw = np.concatenate([pts, X]), np.concatenate([dirs, normals(X, F)]), np.concatenate([pw, w])
        # where each point lies on the flat cloth, for the print
        flat_ = np.c_[sewn[0], sewn[1]]
        nw = w.shape[1]
        P, F, w = hem(P, F, np.c_[w, flat_], 0.005)
        w, flat_ = w[:, :nw], w[:, nw:]
        main_ = len(F)
        shade = [np.r_[seam_ * (hollows(*surface[:2], normals(*surface[:2])) if keep is None else 1), np.full(len(P) - len(seam_), 0.6)][:, None] * np.ones(3)]
        more = [(P, F, w)]

        own_print = []

        def sew(P, F, w, color=1.0, flat=None):  # flat: where its points lie on the cloth, for a part cut on its own
            if flat is not None:
                own_print.append((sum(len(q[1]) for q in more), flat[F]))
            more.append((P, F, w))
            shade.append(np.ones((len(P), 3)) * (color if np.ndim(color) else [color] * 3))

        P, F, w = surface
        sn = normals(P, F)
        # the line of the neck, by angle: 0 is the front
        e, c = np.unique(sides(F), axis=0, return_counts=True)
        rim = np.unique(e[c == 1])
        rim = rim[(nr[rim] < 0.1) & ~ar[rim]]
        cx, cz = P[rim][:, 0].mean(), P[rim][:, 2].mean()
        polar = lambda q: (np.arctan2(q[:, 0] - cx, q[:, 2] - cz), np.hypot(q[:, 0] - cx, q[:, 2] - cz))
        place = lambda t, r, h: np.stack([cx + r * np.sin(t), h, cz + r * np.cos(t)], -1)
        neck = V[isskin & (y > 1.36) & (y < 1.505) & (abs(x) < 0.10) & (top < 0.97)]
        nt, nr_ = polar(neck)

        def throat(t, h):
            out = np.zeros(np.broadcast(t, h).shape)
            for i, (a, b) in enumerate(zip(np.broadcast_to(t, out.shape).ravel(), np.broadcast_to(h, out.shape).ravel())):
                q = (abs((nt - a + np.pi) % (2 * np.pi) - np.pi) < 0.16) & (abs(neck[:, 1] - b) < 0.009)
                out.ravel()[i] = nr_[q].mean() if q.any() else 0
            return out

        def neckline(t):
            a, r = polar(P[rim])
            r, h = loop(a, t, r, P[rim][:, 1])
            return r, h
        if kind in ("tshirt", "longsleeve", "gamis"):  # a knitted band
            n, m_ = 120, 7
            t = np.linspace(-np.pi, np.pi, n, endpoint=False)
            r, h = (around(v, 6) for v in neckline(t))
            s_ = np.linspace(0, 1, m_)[None]
            hh = h[:, None] - 0.004 * size + 0.019 * size * s_
            inner_ = np.maximum(around(throat(t[:, None], hh), 8), (r - 0.012 * size)[:, None]) + 0.0045 * size
            rr_ = (r[:, None] + 0.004 * size) * (1 - s_) + np.minimum(inner_, r[:, None] + 0.004 * size) * s_
            G = place(t[:, None], rr_, hh)
            f = sheet(n, m_, True)
            G = G.reshape(-1, 3)
            nn = normals(G, f)
            if (nn * (G - [cx, h.mean() - 0.05, cz])).sum() < 0:
                f, nn = f[:, ::-1], -nn
            G += nn * (0.0018 * np.sin(np.linspace(0, 1, m_) * np.pi) ** 0.5)[None, :].repeat(n, 0).reshape(-1, 1)
            G, f = doubled(G, f, nn, 0.0035)
            sew(G, f, np.tile(w[nearest(place(t, r, h), P)][:, None], (1, m_, 1)).reshape(-1, w.shape[1])[np.r_[0:n * m_, 0:n * m_]], np.tile(np.array([0.72, 0.97, 0.90, 0.97, 0.90, 0.97, 0.92]), n * 2)[:, None] * [1, 1, 1])
        if kind in ("shirt", "polo"):
            n, m1, m2 = 108, 5, 9
            open_ = np.radians(5)
            t = np.linspace(open_, 2 * np.pi - open_, n)
            r, h = neckline((t + np.pi) % (2 * np.pi) - np.pi)
            for _ in range(8):
                r[1:-1], h[1:-1] = ((v[:-2] + v[2:] + 2 * v[1:-1]) / 4 for v in (r, h))
            tall_ = (0.030 if kind == "shirt" else 0.022) * size
            s1 = np.linspace(0, 1, m1)
            hh = h[:, None] - 0.004 * size + tall_ * s1
            inner_ = throat(t[:, None], hh)
            inner_ = np.where(inner_ > 0, inner_, inner_.max(1, keepdims=True))
            for _ in range(8):
                inner_[1:-1] = (inner_[:-2] + inner_[2:] + 2 * inner_[1:-1]) / 4
            r1 = np.maximum(inner_ + 0.006 * size, (r[:, None] + 0.003 * size) * (1 - s1) + (r[:, None] - 0.010 * size) * s1)
            front_ = np.minimum(t, 2 * np.pi - t) - open_
            tip = np.exp(-(front_ / 0.42) ** 2)
            s2 = np.linspace(0, 1, m2)[1:]
            deep_ = ((0.044 + 0.030 * tip) * (1 if kind == "shirt" else 0.85) * size)[:, None] * s2
            t2 = t[:, None] + np.where(t < np.pi, 1, -1)[:, None] * 0.26 * tip[:, None] * s2
            top_r, top_h = r1[:, -1:], hh[:, -1:]
            r2 = top_r + 0.0035 * size + deep_ * 0.55
            h2 = top_h + 0.002 * size * np.sin(s2 * np.pi) - deep_ * 0.84
            G = np.concatenate([place(t[:, None], r1, hh), place(t2, r2, h2)], 1)
            M_ = G.shape[1]
            f = sheet(n, M_)
            G = G.reshape(-1, 3)
            box = (P[:, 1] > h.min() - 0.16) & (np.hypot(P[:, 0] - cx, P[:, 2] - cz) < 0.24)
            under = Solid(P[box], sn[box], cell=0.006, margin=0.06)
            fixed = np.tile(np.r_[np.ones(m1), np.zeros(m2 - 1)], n)
            G0 = G.copy()
            for _ in range(12):
                out_, way = under.depth(G)
                G = G + way * (np.clip(0.0055 * size - out_, 0, 0.03) * (1 - fixed))[:, None]
                G = smoothed(G, f, 1, 0.5, hold=1 - fixed)
            G = drape(G, f, G0, under, 0.0055 * size, fixed, steps=140, stiff=0.8, weight=6e-5, buckle=1.0)
            G = smoothed(G, f, 2, 0.4, hold=1 - fixed)
            lies = np.tile(np.r_[np.full(m1, 9.0), 0.0075 + 0.012 * np.sin(s2 * np.pi)], n) * size
            for _ in range(10):  # the points of the collar rest on the shirt, also where a stout chest falls away
                out_, way = under.depth(G)
                G = G - way * (np.clip(out_ - lies, 0, 0.02) * 0.5 * (1 - fixed))[:, None]
                G = smoothed(G, f, 1, 0.3, hold=1 - fixed)
            f, G, row = split(f, G, np.stack([np.tile(np.arange(M_) * 1.0, n), np.repeat(t, M_) * r.mean()], 1))
            G = smoothed(G, f, 1, 0.5)
            nn = normals(G, f)
            outer = row[:, 0] > M_ - 3
            if (nn[outer] * (G[outer] - [cx, h.mean() - 0.12, cz])).sum() < 0:
                f, nn = f[:, ::-1], -nn
            col_ = np.where(abs(row[:, 0] - (M_ - 1.5)) < 0.1, 0.80, 1.0)  # the row of stitches
            w3 = smoothed(w[nearest(place(t, r, h), P)], np.stack([np.arange(n - 1), np.arange(1, n), np.arange(1, n), np.arange(n - 1)], 1), 4)
            w3 = split(sheet(n, M_), np.repeat(w3, M_, 0))[1]
            G, f = doubled(G, f, nn, 0.0028)
            sew(G, f, np.concatenate([w3, w3]), np.r_[col_, col_][:, None] * [1, 1, 1], np.tile(np.c_[row[:, 1], row[:, 0] * 0.0085 * size], (2, 1)))
            # the strip with the buttons
            T_ = np.concatenate([F[:, :3], F[:, [0, 2, 3]]])
            T_ = T_[(abs(P[T_, 0]).max(1) < 0.05) & (P[T_, 2].min(1) > cz)]
            f_top = h[[0, -1]].mean() + 0.001
            f_low = P[(abs(P[:, 0]) < 0.02) & (P[:, 2] > cz)][:, 1].min() + 0.003
            if kind == "polo":
                f_low = f_top - 0.15 * size
            ys = np.linspace(f_top, f_low, 90 if kind == "shirt" else 30)
            xs = np.array([-0.0172, -0.0168, -0.0135, -0.0125, 0.0125, 0.0135, 0.0168, 0.0172]) * size

            def lay(pts, lift):
                d_, i_, b_ = rays(np.c_[pts, np.full(len(pts), 0.5)], np.tile([0, 0, -1.0], (len(pts), 1)), P, T_)
                ok = np.isfinite(d_)
                z = np.where(ok, 0.5 - d_, np.nan)
                full_ = np.nonzero(ok)[0]
                z = z[full_[nearest(pts, pts[full_])]]  # over the opening at the neck: as deep as the cloth next to it
                n_ = np.where(ok[:, None], unit((sn[T_[i_]] * b_[..., None]).sum(1)), [0, 0, 1.0])
                return np.c_[pts, z] + n_ * np.reshape(lift, (-1, 1)), (w[T_[i_]] * b_[..., None]).sum(1), n_
            g_ = np.stack(np.meshgrid(xs, ys, indexing="ij"), -1).reshape(-1, 2)
            G, gw, _ = lay(g_, np.repeat(np.array([-0.001, 0.0028, 0.0030, 0.0030, 0.0030, 0.0030, 0.0028, -0.001]), len(ys)))
            f = sheet(len(xs), len(ys))
            f = f if normals(G, f)[:, 2].mean() > 0 else f[:, ::-1]
            sew(G, f, gw, np.repeat(np.array([0.6, 1, 0.78, 1, 1, 0.78, 1, 0.6]), len(ys))[:, None] * [1, 1, 1])
            bt = np.arange(f_top - 0.020 * size, f_low + (0.05 if kind == "shirt" else 0.02), -(0.086 if kind == "shirt" else 0.05) * size)
            bp, bw, bn = lay(np.c_[np.zeros(len(bt)), bt], 0.003)
            prof, k_ = np.array([[0, 0.0012], [0.5, 0.0012], [0.68, 0.0022], [0.9, 0.0022], [1, 0.0012], [1, -0.001]]), 20
            a_ = np.linspace(0, 2 * np.pi, k_, endpoint=False)
            Bp, Bf, Bw_ = [], [], []
            for i, (c_, n_) in enumerate(zip(bp, bn)):
                right_ = unit(np.cross([0, 1.0, 0], n_))
                up_ = np.cross(n_, right_)
                Bp.append((c_ + (np.cos(a_)[:, None, None] * right_ + np.sin(a_)[:, None, None] * up_) * prof[None, :, :1] * 0.0056 * size + n_ * prof[None, :, 1:]).reshape(-1, 3))
                f = sheet(k_, len(prof), True)
                Bf.append((f if normals(Bp[-1], f) @ n_ @ np.ones(len(Bp[-1])) > 0 else f[:, ::-1]) + i * k_ * len(prof))
                Bw_.append(np.tile(bw[i], (k_ * len(prof), 1)))
            piece("Buttons", np.concatenate(Bp), np.concatenate(Bf), np.concatenate(Bw_), material(me["top"].get("buttons", "#F1EEE6"), 0.35))
            if kind == "shirt" and me["top"].get("pocket", True):  # on the wearer's left
                shape = np.array([[0, 1], [1, 1], [1, 0.12], [0.5, 0], [0, 0.12]])
                n_ = 15
                gx, gy = np.meshgrid(np.linspace(0, 1, n_), np.linspace(0, 1, n_), indexing="ij")
                low_ = np.interp(gx, [0, 0.5, 1], [0.13, 0, 0.13])
                pts = np.stack([((0.050 - 0.008 * me["woman"]) + (0.105 - 0.027 * me["woman"]) * gx) * size, level_chest(J, ix) - 0.120 * size * (1 - (low_ + (1 - low_) * gy))], -1).reshape(-1, 2)
                T_ = np.concatenate([F[:, :3], F[:, [0, 2, 3]]])
                T_ = T_[(P[T_, 0].min(1) > 0.0) & (P[T_, 0].max(1) < 0.20) & (P[T_, 2].min(1) > cz) & (P[T_, 1].min(1) > 1.0 * size)]
                rim_ = np.minimum.reduce([gx, 1 - gx, gy, 1 - gy]).ravel()
                G, gw, _ = lay(pts, np.where(rim_ < 0.01, -0.0005, 0.0026))
                f = sheet(n_, n_)
                f = f if normals(G, f)[:, 2].mean() > 0 else f[:, ::-1]
                sew(G, f, gw, np.where(rim_ < 0.01, 0.62, np.where(gy.ravel() > 0.80, 0.94, 1.0))[:, None] * [1, 1, 1])
        if not short:  # cuffs
            for s in ("left", "right"):
                E_, H_ = J[ix(s + "_elbow")], J[ix(s + "_hand")]
                ax_ = unit(H_ - E_)
                sidew = unit(np.cross(ax_, [0, 0, 1.0]))
                upw = np.cross(ax_, sidew)
                q = P[ar & (al > 1.55) & (np.sign(P[:, 0]) == (1 if s == "left" else -1))]
                L_ = np.linalg.norm(H_ - E_)
                n, high = 48, (0.062 if kind == "shirt" else 0.045) * size
                stop = (end - 1) * L_ + 0.004
                last_ = q[abs((q - E_) @ ax_ - stop) < 0.022]
                c_ = last_.mean(0)
                c_ = c_ - ax_ * ((c_ - E_) @ ax_)
                a_ = np.linspace(-np.pi, np.pi, n, endpoint=False)
                qa, qr = np.arctan2((last_ - c_) @ upw, (last_ - c_) @ sidew), np.linalg.norm((last_ - c_) - ((last_ - c_) @ ax_)[:, None] * ax_, axis=1)
                r_ = around(loop(qa, a_, qr)[0], 14) + 0.0045 * size
                rows = np.array([[0.0, -0.006], [0.0, 0.0], [0.08, 0.001], [0.92, 0.001], [1, 0], [1, -0.004], [0.75, -0.005]])
                back_ = V[isskin & isarm & (np.sign(x) == (1 if s == "left" else -1)) & (along > 1.3)]
                slope = np.clip(np.array([(np.linalg.norm(np.cross(back_[abs((back_ - E_) @ ax_ - (stop - high * (1 - v))) < 0.01] - c_, ax_), axis=1)).mean() for v in (0, 1)]), 0.01, 0.09)
                taper = 1 + (slope[0] / slope[1] - 1) * 0.8 * (1 - rows[:, 0])
                G = c_ + ax_ * (stop - high * (1 - rows[:, 0]))[None, :, None] + (np.cos(a_)[:, None, None] * sidew + np.sin(a_)[:, None, None] * upw) * (r_[:, None] * taper + rows[:, 1])[..., None]
                f, G = sheet(n, len(rows), True), G.reshape(-1, 3)
                f = f if (normals(G, f) * (G - c_ - ax_ * stop)).sum() > 0 else f[:, ::-1]
                sew(G, f, w[nearest(G, P)], np.tile([0.6, 0.75, 1, 1, 0.8, 0.5, 0.3], n)[:, None] * [1, 1, 1])
        k = np.cumsum([0] + [len(q[0]) for q in more])
        piece("Top", np.concatenate([q[0] for q in more]), np.concatenate([q[1] + i for q, i in zip(more, k)]), np.concatenate([q[2] for q in more]), cloth, (1.0 if "picture" in cloth else linear(me["top"]["color"])) * np.concatenate(shade))
        if "picture" in cloth:
            tile = me["top"]["pattern"]["size"] / 100
            _, P, F, *_ = pieces[-1]
            uv = np.zeros((len(F), 4, 2))
            f = F[:main_]
            S_, on_arm = flat_[f][..., :3], flat_[f][..., 3].mean(1) > 0.5
            # trunk and skirt: a front and a back panel, measured around the body from the middle, with the seams at the sides
            yy_ = flat_[flat_[:, 3] < 0.5]
            mid_ = np.array([yy_[:, 0].mean(), yy_[yy_[:, 1] > 1.0 * size][:, 2].mean()])
            rad = np.hypot(yy_[:, 0] - mid_[0], yy_[:, 2] - mid_[1])
            hs_ = np.linspace(yy_[:, 1].min(), yy_[:, 1].max(), 40)
            mean_ = np.array([rad[abs(yy_[:, 1] - h_) < 0.03].mean() for h_ in hs_])
            mean_[hs_ > 1.28 * size] = mean_[hs_ <= 1.28 * size][-1]  # the shoulders are not a circle
            a_ = np.arctan2(S_[..., 0] - mid_[0], S_[..., 2] - mid_[1])
            behind = S_[..., 2].mean(1) < mid_[1]
            a_ = np.where(behind[:, None], (a_ + 2 * np.pi) % (2 * np.pi) - np.pi, a_)
            uv[:main_] = np.stack([a_ * np.interp(S_[..., 1], hs_, mean_), -S_[..., 1]], -1)
            high_ = (~on_arm) & (S_[..., 1].mean(1) > 1.28 * size)  # flat over chest and shoulders
            k_ = ramp(S_[..., 1], 1.22 * size, 1.34 * size)[..., None]
            straight = np.stack([np.where(behind[:, None], -1, 1) * (S_[..., 0] - mid_[0]), -S_[..., 1]], -1)
            uv[:main_] = np.where((~on_arm)[:, None, None], uv[:main_] * (1 - k_) + straight * k_, uv[:main_])
            for s in ("left", "right"):  # sleeves: along the arm, seam below
                q = np.nonzero(on_arm & (np.sign(S_[..., 0].mean(1)) == (1 if s == "left" else -1)))[0]
                A, B = J[ix(s + "_arm")], J[ix(s + "_hand")]
                ax_ = unit(B - A)
                up_ = np.array([0, 1.0, 0]) - ax_ * ax_[1]
                up_, fw_ = unit(up_), np.cross(ax_, unit(up_))
                r_ = S_[q] - A
                bent_, l_ = J[ix(s + "_elbow")] - A, r_ @ ax_  # around the bone, which bends a little at the elbow
                r_ = r_ - np.stack([np.interp(l_, [0, bent_ @ ax_, (B - A) @ ax_], [0, (bent_ - ax_ * (bent_ @ ax_))[i], 0]) for i in range(3)], -1)
                b_ = np.arctan2(r_ @ fw_, r_ @ up_)
                m0 = np.arctan2((r_ @ fw_).mean(1), (r_ @ up_).mean(1))[:, None]
                b_ = m0 + (b_ - m0 + np.pi) % (2 * np.pi) - np.pi
                wide_ = np.hypot(r_ @ fw_, r_ @ up_).mean()
                uv[q] = np.stack([b_ * wide_, r_ @ ax_], -1)
            f = F[main_:]  # parts sewn on lie flat to the front or to the side
            fn = abs(np.cross(P[f[:, 2]] - P[f[:, 0]], P[f[:, 3]] - P[f[:, 1]]))
            uv[main_:] = np.where((fn[:, 2] >= fn[:, 0])[:, None, None], P[f][..., [0, 1]] * [1, -1], P[f][..., [2, 1]] * [1, -1])
            # what lies on the front (button strip, pocket) continues the print of the cloth below it
            front_ = np.nonzero(~on_arm & ~behind)[0]
            f0 = F[:main_][front_].ravel()
            _, i = np.unique(f0, return_index=True)
            f0, u0 = P[f0[i]], uv[front_].reshape(-1, 2)[i]
            q = np.nonzero((abs(P[f][..., 0]).max(1) < 0.2 * size) & (P[f][..., 2].mean(1) > cz))[0]
            corners_, back_ = np.unique(f[q], return_inverse=True)
            got, far = np.zeros((len(corners_), 2)), np.zeros(len(corners_))
            for a in range(0, len(corners_), 400):
                d_ = ((P[corners_[a:a + 400], None] - f0[None]) ** 2).sum(-1)
                i = np.argpartition(d_, 6, 1)[:, :6]
                k_ = 1 / (np.take_along_axis(d_, i, 1) + 1e-8)
                got[a:a + 400], far[a:a + 400] = (u0[i] * k_[..., None]).sum(1) / k_.sum(1, keepdims=True), d_.min(1) ** 0.5
            near_ = far[back_.reshape(-1, 4)].max(1) < 0.012
            uv[main_ + q[near_]] = got[back_.reshape(-1, 4)][near_]
            for a, flat in own_print:
                uv[a:a + len(flat)] = flat
            prints["Top"] = uv / tile
        P, F, w = surface
        if keep is None:
            thread(P, F, w, lines, linear(me["top"]["stitches"]) if me["top"].get("stitches") else linear(me["top"]["color"]) * 0.72)
        else:
            _, P, F, w, *_ = next(q for q in pieces if q[0] == "Top")
            n = len(surface[0])
            keep |= {"skin": V[isskin], "P": P, "F": F, "w": w, "shade": np.concatenate(shade), "uv": uv, "lines": lines, "main": np.array(n), "Fs": surface[1], **dict(zip(("on", "share"), closet.beside(P[n:], P[:n])))}
            b = next((q for q in pieces if q[0] == "Buttons"), None)
            keep |= {"Bp": b[1], "Bf": b[2], "Bw": b[3], "each": np.array(120), "Bon": nearest(b[1], P[:n])} if b else {"Bp": np.zeros((0, 3)), "Bf": np.zeros((0, 4), int), "Bw": np.zeros((0, w.shape[1])), "each": np.array(1), "Bon": np.zeros(0, int)}
            return notes
        hidden |= np.where(isarm, along < end - (0.07 if short else 0.12), (y > (0.14 if kind == "gamis" else 0.90)) & (y < collar - 0.03))

    # ---------- a jacket over it ----------
    if me["over"]["style"] != "none" and keep is None:
        knit, tint_ = me["over"]["style"] == "cardigan", linear(me["over"]["color"])
        g_ = garment({"style": "longsleeve", "fit": "loose"})
        back = lambda P_, N_, w_: (stance.back(P_, w_), unit(np.einsum("nij,nj->ni", np.linalg.inv(stance.of(w_)[0]), N_)))
        under, way_ = back(pts, dirs, pw)
        k = np.min([np.linalg.norm(under - J[ix(q + "_hand")], axis=1) for q in ("left", "right")], 0) > 0.11 * size
        k[:body_] = True  # the end of the sleeve below is not drawn, so the cuff need not go around it
        under, way_ = under[k], way_[k]
        X, _ = closet.wear(g_, V[isskin], Solid(under, way_), 0.0075 * size)
        F, w, n = g_["F"], g_["w"].astype(float), int(g_["main"])
        X[:n] = smoothed(X[:n], g_["Fs"], 3)
        near_ = X[:n][abs(X[:n, 0]) < 0.10 * size]
        hs_ = np.linspace(near_[:, 1].min(), near_[:, 1].max(), 24)
        halves = np.array([[q[:, 2].min(), q[:, 2].max()] for q in (near_[abs(near_[:, 1] - h) < 0.03 * size] for h in hs_)]).mean(1)
        # higher up the body leans, so there the side it faces decides
        ahead_of = lambda P_, N_: np.where(P_[:, 1] > 1.18 * size, N_[:, 2] > 0.1, P_[:, 2] > np.interp(P_[:, 1], hs_, halves))
        wide = (0.075 if knit else 0.060) * float(me["over"].get("open", 1)) * size

        def gap_at(h):  # half the opening: closer at the neck, widest at the chest
            return wide * (0.72 + 0.28 * np.sin(np.clip((h / size - 0.88) / 0.5, 0, 1) * np.pi)) if wide > 0 else np.zeros_like(h)
        front = ahead_of(X, normals(X, F))
        off = np.where(front & (abs(X[:, 0]) < 0.25 * size), abs(X[:, 0]) - gap_at(X[:, 1]), 1.0)
        neck_ = np.array([0, V[isskin & (y > 1.46) & (y < 1.50) & (abs(x) < 0.09)][:, 2].mean()])
        round_ = np.hypot(X[:, 0] - neck_[0], (X[:, 2] - neck_[1]) * 1.1) - (0.112 if me["top"]["style"] in ("shirt", "polo") else 0.092) * size
        off = np.where(X[:, 1] > 1.30 * size, np.minimum(off, round_), off)
        F = F[(F >= n).all(1) & (X[F][..., 1].max(1) < 1.25 * size) | (F < n).all(1)]  # its own neckband goes
        tone = g_["shade"].astype(float).mean(1)
        # cut along the line where `off` is 0: the points just inside it move onto it
        good = off[F] > 0
        F = F[good.any(1) & ~((X[F][..., 0].min(1) < -0.004) & (X[F][..., 0].max(1) > 0.004) & front[F].all(1) & (off[F].min(1) < 0) & (X[F][..., 1].max(1) < 1.36 * size))]
        most, to_ = np.full(len(X), -1.0), np.full(len(X), -1)
        for a_ in range(4):
            for b_ in (1, 2, 3):
                p_, q_ = F[:, a_], F[:, (a_ + b_) % 4]
                k = np.nonzero((off[p_] <= 0) & (off[q_] > 0))[0]
                k = k[np.argsort(off[q_[k]])]
                k = k[off[q_[k]] > most[p_[k]]]
                most[p_[k]], to_[p_[k]] = off[q_[k]], q_[k]
        k = np.nonzero(to_ >= 0)[0]
        share_ = (-off[k] / (off[to_[k]] - off[k]))[:, None]
        X[k] = X[k] * (1 - share_) + X[to_[k]] * share_
        off[k] = 0
        Fs = F[(F < n).all(1)]
        rest_ = X[:n]
        low_ = np.quantile(rest_[~(w[:n][:, arms_of].sum(1) > 0.5), 1], 0.002)
        trunk = w[:n][:, arms_of].sum(1) < 0.5
        lines = [np.where(front[:n] & trunk & (off[:n] < 0.1 * size), off[:n] - 0.0035, np.nan)]
        rows = [np.where(front[:n] & trunk & (off[:n] < 0.1 * size), off[:n] - 0.016 * size, np.nan), np.where(trunk & (rest_[:, 1] < low_ + 0.2), rest_[:, 1] - low_ - 0.050 * size, np.nan)]
        if not knit:  # slanting pockets
            slant = abs(rest_[:, 0]) / size - 0.105 - (1.07 - rest_[:, 1] / size) * 0.42
            rows.append(np.where(front[:n] & trunk & (abs(rest_[:, 1] / size - 1.045) < 0.062), slant, np.nan))
        lines, rows = np.stack(lines, 1), np.stack(rows + [g_["lines"].astype(float)[:, -1]], 1)
        dim = np.ones(len(X))
        dim[:n] = hollows(X[:n], Fs, normals(X[:n], Fs))
        for i in range(1, rows.shape[1]):
            dim[:n] *= 1 - 0.32 * np.nan_to_num(np.exp(-(rows[:, i] / 0.0045) ** 2))
        colour = np.clip(tint_ * (tone * dim)[:, None], 0, 1.2)
        if wide > 0 and not knit:  # the teeth of the zip
            teeth = stitches(X[:n], Fs, normals(X[:n], Fs), w[:n], lines[:, 0], step=0.0034, long_=0.0021, wide=0.0052, lift=0.0014)
            if len(teeth[0]):
                piece("Zip", *teeth, material([0.62, 0.60, 0.56], 0.35, 0.9), None)
        thread(X[:n], Fs, w[:n], rows, tint_ * 0.55 + 0.04)
        # what the jacket covers is not drawn, so nothing can come through
        far_hem, wrists = low_ + 0.045 * size, [J[ix(q + "_hand")] for q in ("left", "right")]
        for i, q in enumerate(pieces):
            if q[0] not in ("Top", "Buttons", "Stitches"):
                continue
            P_, F_ = q[1], q[2]
            c_ = P_[F_].mean(1)
            arm_ = q[3][F_][:, :, arms_of].sum(-1).min(1) > 0.4
            away = np.min([np.linalg.norm(c_ - k, axis=1) for k in wrists], 0) > 0.015 * size
            shown = ahead_of(c_, np.cross(P_[F_[:, 2]] - P_[F_[:, 0]], P_[F_[:, 3]] - P_[F_[:, 1]]) * 1e6) & (abs(c_[:, 0]) < gap_at(c_[:, 1]) + 0.040 * size)
            gone = np.where(arm_, away, (c_[:, 1] > far_hem) & ~shown & (c_[:, 1] < 1.40 * size) & (np.hypot(c_[:, 0], (c_[:, 2] - neck_[1]) * 1.1) > (0.150 if me["top"]["style"] in ("shirt", "polo") else 0.125) * size))
            pieces[i] = (q[0], P_, F_[~gone], *q[3:])
            if q[0] in prints:
                prints[q[0]] = prints[q[0]][~gone]
        m_ = len(X)
        X2, F2, w2 = hem(X, F, w, 0.006)
        if not knit:  # a collar that stands
            e_, c_ = np.unique(sides(Fs), axis=0, return_counts=True)
            rim_ = np.unique(e_[c_ == 1])
            rim_ = rim_[(X[rim_, 1] > 1.30 * size) & (abs(round_[rim_]) < 0.012 * size) & trunk[rim_]]
            t_ = np.arctan2(X[rim_, 0], X[rim_, 2] - neck_[1])
            stop_ = abs(t_).min() if wide > 0 else 0.02
            goal = np.linspace(stop_, 2 * np.pi - stop_, 90)
            line_ = np.stack(loop(t_ % (2 * np.pi), goal, *X[rim_].T), 1)
            line_[1:-1] = (line_[:-2] + 2 * line_[1:-1] + line_[2:]) / 4
            out_ = unit((line_ - [0, 0, neck_[1]]) * [1, 0, 1])
            s_ = np.linspace(0, 1, 7)
            up_ = np.sin(np.pi * np.clip(s_, 0, 1) / 2)
            G = line_[:, None] - np.array([0, 0.004, 0]) + np.array([0, 1.0, 0]) * (0.046 * size * s_)[None, :, None] + out_[:, None] * (size * (0.003 - 0.012 * np.sin(np.pi * s_) - 0.006 * s_))[None, :, None]
            f_, G = sheet(90, 7), G.reshape(-1, 3)
            nn = normals(G, f_)
            if (nn * np.repeat(out_, 7, 0)).sum() < 0:
                f_, nn = f_[:, ::-1], -nn
            wc = np.repeat(w[rim_[nearest(line_, X[rim_])]], 7, 0)
            G, f_ = doubled(G, f_, nn, 0.0045)
            X2, F2, w2 = np.concatenate([X2, G]), np.concatenate([F2, f_ + len(X2)]), np.concatenate([w2, wc, wc])
        piece("Over", X2, F2, w2, material([1, 1, 1], 0.42 if me["over"]["fabric"] == "leather" else 0.88, fabric=me["over"]["fabric"]), np.concatenate([colour, np.tile(tint_ * 0.92, (len(X2) - m_, 1))]))
        used = np.unique(Fs)
        at_ = stance.put(X[used], w[used])
        pts, dirs, pw = np.concatenate([pts, at_]), np.concatenate([dirs, stance.along(normals(X[:n], Fs)[used], w[used])]), np.concatenate([pw, w[used]])

    # ---------- head: hair, brows, glasses ----------
    headbone = np.eye(len(names))[ix("head")]
    centre = V[(groups["head"]) & isskin & (y > 1.58)].mean(0)
    stiff = lambda P: np.tile(headbone, (len(P), 1))
    plain = skin[~groups["ears"][skin].any(1) & (y[skin].min(1) > 1.40) & ~groups["mouth_sock"][skin].any(1) & ~groups["eye_sockets"][skin].any(1)]
    three = np.concatenate([plain[:, :3], plain[:, [0, 2, 3]]])
    style, tint = me["hair"]["style"], me["hair"]["color"]
    level = lambda h: hj[1] + (h - J0[ix("head"), 1]) * H  # a height on the average head -> on this one
    if style in ("buzz", "short", "bob", "bun"):
        n, rows = 144, 34
        turn = np.linspace(0, 2 * np.pi, n, endpoint=False)  # 0 is the face
        side = np.degrees(np.minimum(turn, 2 * np.pi - turn))
        line = np.interp(side, [0, 25, 45, 58, 68, 78, 90, 100, 112, 128, 180], [1.668, 1.669, 1.663, 1.650, 1.630, 1.610, 1.612, 1.634, 1.610, 1.568, 1.550])
        if style == "short":  # higher at the temples, then down in front of the ear
            line = np.interp(side, [0, 14, 28, 40, 50, 58, 66, 76, 88, 100, 112, 128, 180], [1.680, 1.682, 1.690, 1.692, 1.682, 1.662, 1.636, 1.604, 1.606, 1.634, 1.606, 1.566, 1.548])
        if style == "bob":
            line = np.interp(side, [0, 25, 48, 62, 74, 180], [1.664, 1.665, 1.655, 1.635, 1.622, 1.618])
        reach = np.zeros((n, rows))
        # how far down each column goes: the angle at which the skin is as low as the hairline
        test = np.linspace(0.05, 2.6, 60)
        D = lambda t, p: np.stack([np.sin(p) * np.sin(t), np.cos(p), np.sin(p) * np.cos(t)], -1)
        tt, pp = np.meshgrid(turn[::4], test, indexing="ij")
        dist, _, _ = rays(np.tile(centre, (tt.size, 1)), D(tt, pp).reshape(-1, 3), V, three)
        hy = (centre[1] + dist.reshape(tt.shape) * np.cos(pp))
        last = np.array([np.interp(-level(l), -hy[i][np.isfinite(hy[i])], test[np.isfinite(hy[i])]) for i, l in enumerate(line[::4])])
        last = np.interp(turn, np.r_[turn[::4], 2 * np.pi], np.r_[last, last[0]])
        p = last[:, None] * np.linspace(0.0, 1, rows)[None] ** 0.9
        d = D(turn[:, None], p)
        dist, _, _ = rays(np.tile(centre, (d.shape[0] * rows, 1)), d.reshape(-1, 3), V, three)
        dist = dist.reshape(n, rows)
        dist = np.where(np.isfinite(dist), dist, np.nanmedian(np.where(np.isfinite(dist), dist, np.nan)))
        near = 1 - np.linspace(0, 1, rows) ** 0.9
        thick = {"buzz": 0.0012, "short": 0.017, "bob": 0.017, "bun": 0.008}[style] * H
        up = ramp(np.cos(p), -0.2, 0.9)
        ahead = ramp(side, 66, 38)[:, None]  # the part above the face
        full = thick * ((0.20 + 0.75 * up) * (1 + 0.30 * ahead * ramp(near, 0.75, 0.25)) if style == "short" else np.ones_like(p))
        strand = dice.normal(0, 1, n)
        strand = (strand + np.roll(strand, 1)) / 2
        lock = np.sin(turn * 17 + 1.3 * np.sin(turn * 5))[:, None] * 0.10 + strand[:, None] * 0.09
        full = full * (1 + (lock * ramp(p, 0.15, 0.6) if style != "buzz" else 0))
        for _ in range(3):  # the hairline has no corners
            last = (np.roll(last, 1) + np.roll(last, -1) + 2 * last) / 4
        off = -0.0015 * H + (full + 0.0015 * H) * ramp(near, 0.0, (0.14 + 0.10 * ramp(side, 45, 80) + (0.20 + 0.10 * ramp(side, 60, 90) if style == "short" else 0))[:, None]) if style != "bob" else -0.0015 * H + (full + 0.0015 * H) * np.maximum(ramp(near, 0, 0.16), ramp(side, 58, 76)[:, None])
        P = centre + d * (dist + off)[..., None]
        if style == "bob":  # from the ears down it hangs
            hang, start, below = 14, P[:, -1], ramp(side, 60, 78)
            flat = unit((start - centre) * [1, 0, 1])
            s = np.linspace(0, 1, hang + 1)[1:]
            drop = level(1.500) - start[:, 1]
            more = start[:, None] + np.stack([flat[:, 0:1] * 0, np.ones((n, 1)), flat[:, 0:1] * 0], -1) * (below * drop)[:, None, None] * s[None, :, None]
            more += flat[:, None] * (below[:, None] * (0.016 * np.sin(s * np.pi * 0.62) - 0.006 * s ** 4 + 0.0022 * lock * 6 * s))[..., None] * H
            P = np.concatenate([P, more], 1)
        F = grid(n, P.shape[1])
        grid_ = P
        P = P.reshape(-1, 3)
        F = F[:, ::-1] if (normals(P, F) * (P - centre)).sum() < 0 else F
        hairs = None
        if style == "buzz":
            gn = normals(P, F).reshape(grid_.shape)
            many = 9000
            uv = np.stack([dice.uniform(0, n, many), (grid_.shape[1] - 1) * dice.uniform(0, 1, many) ** 0.6], 1).astype(int)
            a_, n_ = grid_[uv[:, 0], uv[:, 1]], gn[uv[:, 0], uv[:, 1]]
            a_ = a_ + (grid_[(uv[:, 0] + 1) % n, uv[:, 1]] - a_) * dice.uniform(0, 1, (many, 1))
            way = unit(n_ + np.array([0, -0.75, 0.35]) + dice.normal(0, 0.16, (many, 3)))
            line_ = a_[:, None] + way[:, None] * (np.linspace(-0.1, 1, 3)[None, :, None] * dice.uniform(0.0045, 0.0085, many)[:, None, None]) * H
            hairs = strands(line_, 0.0013 * H, np.exp(dice.normal(0, 0.25, many))[:, None] * np.ones(3), np.repeat(unit(n_ + dice.normal(0, 0.15, (many, 3)))[:, None], 3, 1))
        else:
            gn, rows_ = normals(P, F).reshape(grid_.shape), grid_.shape[1]

            def on(G_, u_, v_):  # a place on the base: u around, v from the crown down
                u_, v_ = np.mod(u_, n), np.clip(v_, 0, rows_ - 1.001)
                a, b = u_.astype(int), v_.astype(int)
                fu, fv = (u_ - a)[..., None], (v_ - b)[..., None]
                return (G_[a, b] * (1 - fu) + G_[(a + 1) % n, b] * fu) * (1 - fv) + (G_[a, b + 1] * (1 - fu) + G_[(a + 1) % n, b + 1] * fu) * fv
            many, along_ = {"short": 6500, "bob": 2600, "bun": 2200}[style], 7
            s_ = np.linspace(0, 1, along_)[None]
            u0 = dice.uniform(0, n, many)[:, None]
            v0 = (rows_ - 1) * dice.uniform(0.02, 0.97 if style == "short" else 0.80, many)[:, None] ** (0.62 if style != "bob" else 1.0)
            sd = np.interp(u0, np.arange(n + 1), np.r_[side, side[0]])
            if style == "short":
                fade = 1 - 0.72 * ramp(sd, 45, 80) * ramp(v0 / rows_, 0.45, 0.8)  # shorter at the sides and the back
                reach_ = rows_ * dice.uniform(0.22, 0.36, many)[:, None] * fade
                swing = (6.0 * np.cos(np.radians(u0 / n * 360)) + 2.5 + dice.normal(0, 2.2, many)[:, None]) * fade
                up_ = (0.0015 + dice.uniform(0.001, 0.0085, many)[:, None] * fade * (1 - 0.5 * ramp(v0 / rows_, 0.6, 1))) * H
                rise = np.sin(s_ * np.pi * 0.62)
                # above the face it grows back from the hairline and over to one side
                top_ = ramp(sd + dice.normal(0, 5, many)[:, None], 64, 44)
                low_ = 1 - (1 - v0 / rows_) * 0.9
                back_ = top_ * ramp(v0 / rows_, 0.10, 0.35)
                reach_ = reach_ * (1 - back_) - rows_ * dice.uniform(0.26, 0.46, many)[:, None] * back_
                swing = swing * (1 - back_) + (9 + dice.normal(0, 1.8, many)[:, None]) * back_
                up_ = up_ + back_ * low_ ** 3 * dice.uniform(0.002, 0.0085, many)[:, None] * H
            else:
                reach_ = rows_ * (dice.uniform(0.40, 0.75, many) if style == "bob" else dice.uniform(0.3, 0.5, many))[:, None]
                swing = dice.normal(0, 0.9, many)[:, None]
                up_ = dice.uniform(0.0004, 0.0032 if style == "bob" else 0.0016, many)[:, None] * H
                rise = np.sin(s_ * np.pi * 0.8) + 0.25
            vv = v0 + reach_ * s_ * (1 if style != "bun" else -1)
            uu = u0 + swing * s_ ** 1.3
            if style == "bob":  # parted: what grows above the face falls to the sides of it
                a0 = (u0 / n * 360 + 180) % 360 - 180 + 9  # the parting is a little beside the middle
                aim_ = np.where(a0 >= 0, 1, -1) * (64 + 0.42 * abs(a0) + dice.uniform(-3, 5, many)[:, None])
                to_ = np.where(abs(a0) < abs(aim_), aim_, a0)
                uu = uu + (to_ - a0) / 360 * n * ramp(vv / 33, 0.12, 0.92)
            over = np.clip(vv - (rows_ - 1), 0, None) / rows_  # ends that pass the edge hang on
            G_, N_ = on(grid_, uu, vv), on(gn, uu, vv)
            low_edge = on(grid_, uu, np.full_like(vv, rows_ - 1)) - on(grid_, uu, np.full_like(vv, rows_ - 3))
            line_ = G_ + N_ * (up_ * rise)[..., None] + low_edge * (over * rows_ / 2 * (0.55 if style == "short" else 0.35))[..., None]
            hue = np.exp(dice.normal(0, 0.28, many))[:, None] * (1 + 0.05 * dice.standard_normal((many, 3)))
            lit = unit(N_ + unit(np.cross(N_, np.gradient(line_, axis=1))) * dice.normal(0, 0.28, many)[:, None, None])
            hairs = strands(line_, {"short": 0.0021, "bob": 0.0034, "bun": 0.0026}[style] * H, hue, lit)
        if style == "bun":
            t, q = np.meshgrid(np.linspace(0, 2 * np.pi, 28, endpoint=False), np.linspace(0, np.pi, 16), indexing="ij")
            ball = np.stack([np.sin(q) * np.cos(t), np.cos(q), np.sin(q) * np.sin(t)], -1).reshape(-1, 3)
            ball *= 1 + 0.05 * np.sin(7 * t + 5 * q).reshape(-1, 1)
            F = np.concatenate([F, grid(28, 16)[:, ::-1] + len(P)])
            P = np.concatenate([P, np.array([centre[0], level(1.690), centre[2] - 0.092 * H]) + ball * [0.040 * H, 0.036 * H, 0.036 * H]])
        nn, cc = normals(P, F), np.full((len(P), 3), 0.72)
        if hairs:
            F = np.concatenate([F, hairs[1] + len(P)])
            P, nn, cc = np.concatenate([P, hairs[0]]), np.concatenate([nn, hairs[2]]), np.concatenate([cc, hairs[3]])
        piece("Hair", P, F, stiff(P), material([1, 1, 1], 0.42), np.clip(linear(tint) * cc, 0, 1), None, nn)
    if style == "hijab":
        n, rows = 96, 26
        a = np.linspace(0, 2 * np.pi, n, endpoint=False)  # around the face, 0 is up
        c = np.array([centre[0], level(1.592), centre[2]])
        rim = np.interp(np.degrees(np.minimum(a, 2 * np.pi - a)), [0, 45, 90, 135, 180], [30, 42, 58, 62, 60] if me["hair"].get("veil") else [43, 52, 64, 62, 60]) * np.pi / 180
        p = rim[:, None] + (np.pi - rim[:, None]) * np.linspace(0, 1, rows)[None]
        D = np.stack([np.sin(p) * np.sin(a[:, None]), np.sin(p) * np.cos(a[:, None]), np.cos(p)], -1)
        low = plain[y[plain].min(1) > 1.40]
        dist, _, _ = rays(np.tile(c, (D.size // 3, 1)), D.reshape(-1, 3), V, np.concatenate([low[:, :3], low[:, [0, 2, 3]]]))
        dist = np.minimum(np.where(np.isfinite(dist), dist, 0), 0.150 * H).reshape(n, rows)
        for _ in range(3):  # ears and other holes are bridged
            dist = np.maximum(dist, np.median([np.roll(dist, k, 0) for k in range(-4, 5)], 0))
        for _ in range(60):  # tight cloth spans a hollow instead of going into it
            m_ = (np.roll(dist, 1, 0) + np.roll(dist, -1, 0)) / 2
            dist[:, 1:-1] = np.maximum(dist, np.maximum(m_, 0))[:, 1:-1]
            dist[:, 1:-1] = np.maximum(dist[:, 1:-1], (dist[:, :-2] + dist[:, 2:]) / 2 - 0.0002)
        for _ in range(6):
            dist = (np.roll(dist, 1, 0) + np.roll(dist, -1, 0) + 2 * dist) / 4
        P, F = (c + D * (dist + 0.011 * H * ramp(p - rim[:, None], -0.10, 0.20))[..., None]).reshape(-1, 3), grid(n, rows)
        P = smoothed(P, F, 8)
        F = F if (normals(P, F) * (P - c)).sum() > 0 else F[:, ::-1]
        P += normals(P, F) * 0.004 * H
        # the cloth around neck and shoulders
        reach_ = me["hair"].get("long", False)  # down to the hips, longer behind
        fallen = stance
        if reach_:  # it covers the arms, so it is draped with them as low as somebody stands
            fallen = Stance(J, parent, {k: (a_, (np.sign(g) * float(np.clip(33 - 4 * me["build"], 14, 33)) if a_[2] == 1.0 else g)) for k, (a_, g) in turns.items()})
            A_ = stance.of(pw)[0]
            pts, dirs = fallen.put(stance.back(pts, pw), pw), fallen.along(np.einsum("nij,nj->ni", np.linalg.inv(A_), dirs), pw)
        n2, m2 = 120, 64 if reach_ else 30
        t = np.linspace(0, 2 * np.pi, n2, endpoint=False)
        torso = np.nonzero(isskin & (arm < 0.4) & (top < 0.5) & (y < 1.55) & (y > 1.10))[0]
        cz = V[torso][:, 2].mean() + 0.012 * size
        fall = 0.30 + 0.05 * np.exp(-(np.minimum(t, 2 * np.pi - t) / 0.8) ** 2)
        if reach_:
            fall = 0.665 - 0.135 * np.cos(t) + 0.045 * np.cos(2 * t)
        d_ = np.linspace(0, 1, m2)[None] * fall[:, None] * size
        out_ = np.minimum(d_, 0.24 * size) * 0.80 + np.maximum(d_ - 0.24 * size, 0) * 0.20
        down_ = np.minimum(d_, 0.24 * size) * 0.60 + np.maximum(d_ - 0.24 * size, 0) * 0.98
        start_ = level(1.532) - 0.040 * H * np.exp(-(np.minimum(t, 2 * np.pi - t) / 1.0) ** 2)
        ring_ = np.array([np.hypot(P[k, 0] - centre[0], P[k, 2] - cz).max() if (k := (abs(P[:, 1] - start_.mean()) < 0.02) & (abs((np.arctan2(P[:, 0] - centre[0], P[:, 2] - cz) - a_ + np.pi) % (2 * np.pi) - np.pi) < 0.2)).any() else np.nan for a_ in t])
        ring_ = around(np.where(np.isnan(ring_), np.nanmean(ring_), ring_), 12)[:, None] - 0.002
        wave_ = 1 + 0.10 * np.sin(t * 11 + 1.3 * np.sin(3 * t))[:, None] * ramp(d_, 0.08, 0.25)
        C_ = np.stack([centre[0] + (ring_ + out_ * wave_) * np.sin(t)[:, None], start_[:, None] - down_, cz + (ring_ + out_ * wave_) * np.cos(t)[:, None]], -1)
        if reach_:  # it starts outside of everything below it, arms and hands too, or it falls between arm and body and gets caught
            hs3 = np.arange(0, 1.0, 0.01) * size
            rel = pts - [centre[0], 0, cz]
            pa, pr = np.arctan2(rel[:, 0], rel[:, 2]) % (2 * np.pi), np.hypot(rel[:, 0], rel[:, 2])
            most = np.zeros((n2, len(hs3)))
            ia, ih = (pa / (2 * np.pi) * n2).astype(int) % n2, np.round((start_.mean() - pts[:, 1]) / (0.01 * size)).astype(int)
            ok = (ih >= 0) & (ih < len(hs3))
            np.maximum.at(most, (ia[ok], ih[ok]), pr[ok])
            most[:, 0] = np.maximum(most[:, 0], 0)
            most = np.max([np.roll(most, k, 0) for k in range(-3, 4)], 0)
            most = np.maximum.accumulate(np.maximum(most, ring_), 1) + 0.014 * size * ramp(hs3, 0, 0.05 * size)
            most = np.maximum(around(most, 10), most)
            most = around(most, 2)
            most = np.maximum(most, ring_ + np.minimum(hs3, 0.10 * size) * 0.5)
            most = most * (1 + 0.035 * (1 + np.sin(t * 11 + 1.3 * np.sin(3 * t)))[:, None] * ramp(hs3, 0.10 * size, 0.40 * size))
            for i in range(n2):  # rows by length along the cloth
                run = np.r_[0, np.cumsum(np.hypot(np.diff(most[i]), np.diff(hs3)))]
                hh3 = np.interp(d_[i], run, hs3)
                rr3 = np.interp(hh3, hs3, most[i])
                C_[i] = np.stack([centre[0] + rr3 * np.sin(t[i]), start_[i] - hh3, cz + rr3 * np.cos(t[i])], -1)
        cf = grid(n2, m2)
        C_ = C_.reshape(-1, 3)
        cf = cf if (normals(C_, cf) * [0, 1.0, 0]).sum() > 0 else cf[:, ::-1]
        # it lies over body and top, whatever is on the outside
        over_ = Solid(pts, dirs)
        if reach_:
            over_ = Shell(pts[pts[:, 1] > start_.min() - 0.95 * size], over_, [centre[0], 0, cz], start_.min() - 0.17 * size)
        rowc = np.tile(np.arange(m2), n2)
        C0, held = C_, (rowc < 2) * 1.0
        C_ = drape(C_, cf, C0, over_, 0.007 * size, held, steps=230, weight=6e-5, stiff=0.08, buckle=0.95)
        C_ = smoothed(C_, cf, 2, 0.4)
        q = np.nonzero(pts[:, 1] > start_.min() - (0.95 if reach_ else 0.5) * size)[0]
        w2 = pw[q[nearest(C_, pts[q])]]
        if reach_:  # it follows upper and lower arm, never a hand
            for s in ("left", "right"):
                fingers = [i for i, k in enumerate(names) if k.startswith(s + "_hand")]
                w2[:, ix(s + "_elbow")] += w2[:, fingers].sum(1)
                w2[:, fingers] = 0
            w2 = smoothed(w2, cf, 30)
        share = ramp(rowc, 9, 1)[:, None]
        w2 = smoothed(w2, cf, 14)
        w2 = smoothed(w2 * (1 - share) + headbone * share, cf, 6)
        worn_ = (C_.copy(), cf.copy(), w2.copy())
        C_ = fallen.back(C_, w2)
        cf, C_, w2 = split(cf, C_, w2)
        C_ = smoothed(C_, cf, 2, 0.5)
        C_, cf, w2 = hem(C_, cf, w2, 0.004)
        # the cloth follows the jaw
        under = np.unique(low)
        close = np.array([under[((V[under] - q) ** 2).sum(1).argmin()] for q in P])
        follow = {k: np.concatenate([smoothed(d[close], F, 4), np.zeros_like(C_)]) for k, d in move.items()}
        P, F, w = np.concatenate([P, C_]), np.concatenate([F, cf + len(P)]), np.concatenate([stiff(P), w2])
        piece("Hair", P, F, w, material(tint, 0.85, fabric=me["hair"]["fabric"]), hollows(P, F, normals(P, F))[:, None] * np.ones(3), follow)
        # what lies well under the cape is not drawn, so it cannot come through, whatever the arms do
        edge3 = worn_[0].reshape(n2, m2, 3)[:, -1]
        around3 = np.linspace(-np.pi, np.pi, 181)
        hem3 = loop(np.arctan2(edge3[:, 0] - centre[0], edge3[:, 2] - cz), around3, edge3[:, 1])[0]
        hem3 = np.max([np.roll(hem3, k) for k in range(-4, 5)], 0) + (0.10 if reach_ else 0.06) * size  # the height of its lower edge in every direction, and some room
        for i, part in enumerate(pieces):
            if part[0] not in ("Top", "Buttons", "Stitches", "Over", "Zip"):
                continue
            part = list(part)
            q = fallen.put(part[1], part[3])
            gone = q[:, 1] > np.interp(np.arctan2(q[:, 0] - centre[0], q[:, 2] - cz), around3, hem3)
            keep = ~gone[part[2]].all(1)
            part[2] = part[2][keep]
            if part[0] in prints:
                prints[part[0]] = prints[part[0]][keep]
            pieces[i] = tuple(part)
        pieces[:] = [q for q in pieces if len(q[2])]
        if me["hair"].get("veil"):  # tied behind the head just below the eyes, it hangs free from the nose down to the chest
            n3, m3 = 73, 38
            cloth0 = P[:n * rows]
            allp = np.concatenate([V, cloth0, worn_[0]])
            f1, f2 = F[:len(grid(n, rows))] + len(V), worn_[1] + len(V) + len(cloth0)
            allf = np.concatenate([low, f1, f2])
            phi = np.linspace(-1.75, 1.75, n3)
            side3 = np.degrees(abs(phi))
            line_ = level(1.5920) + size * np.interp(side3, [0, 12, 28, 48, 75, 100], [0.0035, -0.0010, -0.0055, -0.0030, 0.006, 0.010])
            long3 = size * (0.21 + 0.07 * np.cos(phi * 0.9).clip(0) ** 1.2)
            s3 = np.linspace(0, 1, m3)
            yy3 = line_[:, None] - long3[:, None] * s3
            out3 = np.stack([np.sin(phi), 0 * phi, np.cos(phi)], -1)
            axis3 = np.array([centre[0], 0, centre[2] - 0.01 * size])
            from_ = (axis3 + out3 * 0.6)[:, None] + yy3[..., None] * [0, 1.0, 0]
            hit, _, _ = rays(from_.reshape(-1, 3), np.repeat(-out3, m3, 0), allp, np.concatenate([allf[:, :3], allf[:, [0, 2, 3]]]))
            hit = np.where(np.isfinite(hit), 0.6 - hit, 0).reshape(n3, m3)
            first = hit[:, 0].copy()
            for _ in range(20):  # the upper edge is pulled tight: it spans the hollow beside the nose
                first[1:-1] = np.maximum(first[1:-1], (first[:-2] + first[2:]) / 2)
            hit[:, 0] = first
            rad3 = np.maximum.accumulate(hit, 1) + 0.0055 * size
            for _ in range(4):
                rad3[1:-1, 1:] = np.maximum(rad3[1:-1, 1:], (rad3[:-2, 1:] + rad3[2:, 1:]) / 2)
            rad3 = rad3 * (1 + 0.035 * np.sin(phi * 7 + 0.8)[:, None] * ramp(s3, 0.25, 0.9))
            X3 = (axis3 + out3[:, None] * rad3[..., None] + yy3[..., None] * [0, 1.0, 0]).reshape(-1, 3)
            f3 = sheet(n3, m3)
            f3 = f3 if (normals(X3, f3) * np.repeat(out3, m3, 0)).sum() > 0 else f3[:, ::-1]
            row3 = np.tile(np.arange(m3), n3)
            dirs3 = [normals(q, f) for q, f in ((V, low), (cloth0, f1 - len(V)), (worn_[0], worn_[1]))]
            use3 = np.unique(low)
            use3 = use3[(V[use3, 2] > centre[2] - 0.02) & (V[use3, 1] > level(1.45))]
            on3 = Solid(np.concatenate([V[use3], cloth0, worn_[0]]), np.concatenate([dirs3[0][use3], dirs3[1], dirs3[2]]), cell=0.006, margin=0.05)
            X3 = drape(X3, f3, X3.copy(), on3, 0.006 * size, (row3 < 1) * 1.0, steps=200, weight=5e-5, stiff=0.10, buckle=0.95)
            X3 = smoothed(X3, f3, 2, 0.4, hold=(row3 > 0) * 1.0)
            base3, bw3 = np.concatenate([cloth0, worn_[0]]), np.concatenate([stiff(cloth0), worn_[2]])
            w3 = bw3[nearest(X3, base3)]
            above = ramp(X3[:, 1], level(1.47), level(1.53))[:, None]
            w3 = smoothed(w3 * (1 - above) + headbone * above, f3, 10)
            X3 = fallen.back(X3, w3)
            f3, X3, w3, r3 = split(f3, X3, w3, row3[:, None] * 1.0)
            X3 = smoothed(X3, f3, 1, 0.5, hold=(r3[:, 0] > 0) * 1.0)
            X3, f3, w3 = hem(X3, f3, w3, 0.003)
            # cheeks and chin push it along while speaking, less where it hangs free
            by3 = use3[nearest(X3, V[use3])]
            much = (0.35 + 0.65 * ramp(X3[:, 1], level(1.555), level(1.585))) * ramp(X3[:, 1], level(1.47), level(1.53))
            push3 = {k: smoothed(d[by3], f3, 6) * much[:, None] for k, d in move.items()}
            # its band runs on around the head and is tied behind
            turn_ = np.linspace(1.70, 2 * np.pi - 1.70, 61)
            high3 = level(1.6020) + size * 0.012 * np.sin((turn_ - 1.70) / (turn_[-1] - 1.70) * np.pi)
            o3 = np.stack([np.sin(turn_), 0 * turn_, np.cos(turn_)], -1)
            v3 = np.linspace(-0.0075, 0.0075, 4) * size
            at3 = (axis3 + o3 * 0.6)[:, None] + (high3[:, None] + v3)[..., None] * [0, 1.0, 0]
            hf = f1 - len(V)
            far3, _, _ = rays(at3.reshape(-1, 3), np.repeat(-o3, 4, 0), cloth0, np.concatenate([hf[:, :3], hf[:, [0, 2, 3]]]))
            far3 = np.where(np.isfinite(far3), 0.6 - far3, np.nan).reshape(61, 4)
            far3 = np.where(np.isnan(far3), np.nanmean(far3), far3)
            strips = [(axis3 + o3[:, None] * (far3 + 0.0035 * size)[..., None] + (high3[:, None] + v3)[..., None] * [0, 1.0, 0], o3)]
            back3 = axis3 + np.array([0, high3[30], -far3[30].mean() - 0.009 * size])
            q3 = np.linspace(0, 1, 26)
            for k3, (long_, side_) in enumerate(((0.20, 1), (0.165, -1))):  # two loose ends
                path = back3 + size * np.stack([side_ * (0.030 * np.sin(q3 * 2.2) + 0.012 * q3), 0.010 * np.sin(np.minimum(q3 * 6, np.pi)) - long_ * q3 ** 1.25, -0.030 * np.sin(np.minimum(q3 * 2.6, np.pi)) - 0.012 * q3], -1)
                wide3 = size * (0.0055 + 0.0035 * q3)[:, None, None] * np.linspace(-1, 1, 4)[None, :, None]
                strips.append((path[:, None] + wide3 * unit(np.array([1, 0, 0.35 * side_])), np.tile([0, 0, -1.0], (26, 1))))
            for G3, o_ in strips:
                f_ = sheet(len(G3), 4)
                G3 = G3.reshape(-1, 3)
                nn = normals(G3, f_)
                if (nn * np.repeat(o_, 4, 0)).sum() < 0:
                    f_, nn = f_[:, ::-1], -nn
                G3, f_ = doubled(G3, f_, nn, 0.0022)
                X3, f3 = np.concatenate([X3, G3]), np.concatenate([f3, f_ + len(X3)])
            uu, vv = np.meshgrid(np.linspace(0, 2 * np.pi, 16, endpoint=False), np.linspace(0, np.pi, 9), indexing="ij")
            K3 = back3 + size * np.stack([0.013 * np.sin(vv) * np.cos(uu), 0.010 * np.sin(vv) * np.sin(uu), 0.009 * np.cos(vv)], -1).reshape(-1, 3)
            f_ = sheet(16, 9, True)
            f_ = f_ if (normals(K3, f_) * (K3 - back3)).sum() > 0 else f_[:, ::-1]
            X3, f3 = np.concatenate([X3, K3]), np.concatenate([f3, f_ + len(X3)])
            w3 = np.concatenate([w3, stiff(X3[len(w3):])])
            push3 = {k: np.concatenate([d, np.zeros((len(X3) - len(d), 3))]) for k, d in push3.items()}
            piece("Veil", X3, f3, w3, material(tint if me["hair"]["veil"] is True else me["hair"]["veil"], 0.85, fabric=me["hair"]["fabric"]), hollows(X3, f3, normals(X3, f3))[:, None] * np.ones(3), push3)
        covered = groups["ears"].copy()
        for _ in range(3):  # the ears and the skin right around them
            covered[skin[covered[skin].any(1)]] = True
        hidden |= covered & groups["head"] & (z_ < 0.075)
    if me["brows"]:
        near_ = np.nonzero((T0[three][:, :, 1].min(1) > 1.60) & (T0[three][:, :, 1].max(1) < 1.65) & (T0[three][:, :, 2].min(1) > 0.05) & (abs(T0[three][:, :, 0]).max(1) < 0.075))[0]
        dark = linear(tint if style not in ("none", "hijab") else "#1B1411")
        lines, lits, moves, ws, hue = [], [], {k: [] for k in move}, [], []
        for s in (1, -1):
            many, m_ = int(190 * min(1.5, 0.45 + 0.55 * me["brows"])), 4
            t = dice.beta(1.15, 1.35, many)
            q = dice.uniform(-1, 1, many)
            half = 0.0034 * me["brows"] ** 0.7 * np.minimum(1, 0.62 + 2 * t) * (1 - 0.80 * t ** 2.2)
            bx, by = 0.0135 + 0.0375 * t, 1.6225 + 0.0058 * np.sin(t ** 0.9 * np.pi * 0.72) - 0.0030 * t ** 3 + q * half
            lean = np.radians(np.interp(t, [0, 0.12, 0.4, 0.75, 1], [70, 48, 24, 4, -20]) - q * 20 + dice.normal(0, 7, many))
            l_ = (0.0062 * dice.uniform(0.75, 1.2, many) * (1 - 0.25 * t))[:, None] * np.linspace(0, 1, m_)
            pts = np.stack([s * (bx[:, None] + np.cos(lean)[:, None] * l_), by[:, None] + np.sin(lean)[:, None] * l_], -1).reshape(-1, 2)
            _, i, b = rays(np.c_[pts, np.full(len(pts), 0.4)], np.tile([0, 0, -1.0], (len(pts), 1)), T0, three[near_])
            i = near_[i]
            mixed = lambda X: (X[three[i]] * b[..., None]).sum(1).reshape(many, m_, -1)
            n_ = unit(mixed(N))
            lines.append(mixed(V) + n_ * (np.linspace(0.0003, 0.0013, m_)[None] * H)[..., None])
            lits.append(n_)
            ws.append(mixed(W))
            hue.append(np.exp(dice.normal(0, 0.2, many))[:, None] * np.ones(3))
            for k in moves:
                moves[k].append(mixed(move[k]))
        two = lambda X: np.repeat(np.concatenate(X).reshape(-1, X[0].shape[-1]), 2, 0)
        P, F, nn, cc = strands(np.concatenate(lines), 0.00085 * H, np.concatenate(hue), np.concatenate(lits))
        piece("Brows", P, F, two(ws), material([1, 1, 1], 0.7), np.clip(dark * cc * 0.8, 0, 1), {k: two(v) for k, v in moves.items()}, nn)
    # lashes grow from the edge of the lids
    rim_f = skin[groups["eye_sockets"][skin].any(1) & ~groups["eye_sockets"][skin].all(1)]
    lid = np.unique(rim_f)
    lid = lid[~groups["eye_sockets"][lid]]
    lines, lits, moves, ws, hue = [], [], {k: [] for k in move}, [], []
    upper_lid = np.zeros(len(T0))
    for s, n_ in ((1, "left_eye"), (-1, "right_eye")):
        e_ = J0[ix(n_)]
        q = lid[(x[lid] * s > 0) & (z_[lid] > e_[2] - 0.004)]
        if not len(q):
            continue
        mid_ = T0[q].mean(0)
        an = np.arctan2((y[q] - mid_[1]) * 2.2, (x[q] - mid_[0]) * s)  # 0 is the outer corner
        up_ = q[(an > 0.10) & (an < 2.75)]
        upper_lid[up_] = 1
        up_ = up_[np.argsort(-x[up_] * s)]
        many, m_ = 64, 4
        k_ = np.linspace(0, len(up_) - 1.001, many)
        a, fr = k_.astype(int), (k_ - k_.astype(int))[:, None]
        mixed = lambda X: X[up_[a]] * (1 - fr) + X[up_[a + 1]] * fr
        outer_ = 1 - np.linspace(0, 1, many)
        l_ = (0.0034 + 0.0034 * np.sin(np.clip(outer_ * 0.85 + 0.1, 0, 1) * np.pi * 0.75)) * (0.75 + 0.5 * me["woman"]) * H * dice.uniform(0.85, 1.1, many)
        way = unit(np.stack([s * (outer_ - 0.42) * 0.9, np.full(many, 0.10), np.full(many, 1.0)], 1))
        c_ = np.linspace(0, 1, m_)[None, :, None]
        root = mixed(V)[:, None]
        lines.append(root + way[:, None] * l_[:, None, None] * c_ + np.array([0, 1.0, 0]) * l_[:, None, None] * 0.55 * c_ ** 2)
        lits.append(np.tile(unit(np.array([0, 0.6, 1.0])), (many, m_, 1)))
        ws.append(np.repeat(mixed(W)[:, None], m_, 1))
        hue.append(np.ones((many, 3)))
        for k in moves:
            d_ = np.repeat(mixed(move[k])[:, None], m_, 1)
            if k == "blink":
                d_ = d_ + np.array([0, -1.0, 0]) * l_[:, None, None] * 0.75 * c_
            moves[k].append(d_)
    if lines:
        two = lambda X: np.repeat(np.concatenate(X).reshape(-1, X[0].shape[-1]), 2, 0)
        P, F, nn, cc = strands(np.concatenate(lines), 0.0006 * H, np.concatenate(hue), np.concatenate(lits))
        piece("Lashes", P, F, two(ws), material("#0D0A09", 0.8), None, {k: two(v) for k, v in moves.items()}, nn)
    if me["glasses"]:
        parts, t = [], np.linspace(0, 2 * np.pi, 40, endpoint=False)
        eye = [J[ix(n)] for n in ("left_eye", "right_eye")]
        face = V[isskin & groups["head"]]
        for e in eye:
            s, ahead = np.sign(e[0] - centre[0]), 0.030 * H
            r = lambda c: np.sign(c) * abs(c) ** 0.75
            parts.append(tube(np.stack([e[0] + 0.0245 * H * r(np.cos(t)), e[1] - 0.002 * H + 0.0195 * H * r(np.sin(t)), np.full(40, e[2] + ahead)], 1), 0.0013 * H, True))
            a = np.array([e[0] + s * 0.0245 * H, e[1] + 0.004 * H, e[2] + ahead])
            wide = abs(face[(abs(face[:, 1] - a[1]) < 0.012) & (abs(face[:, 2] - centre[2]) < 0.04)][:, 0] - centre[0])
            ear = np.array([centre[0] + s * (np.percentile(wide, 60) + 0.003), a[1], centre[2] - 0.010 * H])
            parts.append(tube([a, a + [s * 0.012 * H, 0, -0.006 * H], (a + ear) / 2 + [s * 0.006 * H, 0, 0], ear, ear + [0, -0.018 * H, -0.018 * H]], 0.0012 * H))
        b = (eye[0] + eye[1]) / 2 + [0, 0.002 * H, 0.031 * H]
        parts.append(tube([b + [k * 0.0068 * H, 0.0025 * H * (1 - k * k), 0] for k in (-1, -0.5, 0, 0.5, 1)], 0.0013 * H))
        n = np.cumsum([0] + [len(p[0]) for p in parts])
        P = np.concatenate([p[0] for p in parts])
        piece("Glasses", P, np.concatenate([p[1] + k for p, k in zip(parts, n)]), stiff(P), material(me["glasses"] if isinstance(me["glasses"], str) else "#17181B", 0.35, 0.3))

    # ---------- skin, mouth, eyes ----------
    soft = lambda c, s: np.exp(-(c / s) ** 2)
    color = np.ones((len(T0), 3))
    tinted = lambda c, w: color * (1 - w[:, None]) + color * np.array(c) * w[:, None]
    ahead = ramp(z_, 0.06, 0.10)
    color = tinted((1.05, 0.80, 0.78), 0.55 * ahead * (soft(abs(x) - 0.045, 0.02) * soft(y - 1.565, 0.02) + soft(x, 0.016) * soft(y - 1.567, 0.014)))
    color = tinted((1.08, 0.72, 0.70), 0.45 * ahead * soft(x, 0.012) * soft(y - 1.572, 0.010))  # tip of the nose
    color = tinted((0.80, 0.70, 0.74), 0.55 * ahead * soft(abs(x) - 0.030, 0.014) * soft(y - 1.589, 0.0055))  # below the eyes
    color = tinted((1.04, 1.02, 0.92), 0.5 * ahead * soft(x, 0.045) * soft(y - 1.655, 0.02))
    beard = ahead * ramp(y, 1.480, 1.500) * ramp(y, 1.560, 1.545) * (1 - soft(x, 0.022) * soft(y - 1.533, 0.009)) + 0.6 * soft(x, 0.024) * soft(y - 1.552, 0.005) * ahead
    color = tinted((0.72, 0.76, 0.80), 0.30 * (1 - me["woman"]) * np.clip(beard, 0, 1))
    color = color * (1 - 0.45 * upper_lid[:, None])
    lips = groups["upper_lip"] | groups["lower_lip"]
    color[lips] = color[lips] * (1 - np.array([0.12, 0.62, 0.60]) * me["lips"])
    color[groups["mouth_sock"]] = (0.16, 0.06, 0.06)
    color[groups["eye_sockets"]] *= 0.6
    if style in ("buzz", "short", "bun"):
        under = groups["head"] & (y > np.interp(np.degrees(np.arctan2(abs(x), z_ - 0.02)), [0, 48, 74, 84, 97, 130, 180], [1.680, 1.676, 1.630, 1.628, 1.655, 1.592, 1.576])) & ~groups["ears"]
        k = under * 1.0
        if style == "short":  # thinning out towards the edge
            a_ = np.degrees(np.arctan2(abs(x), z_ - 0.02))
            stop = np.interp(a_, [0, 28, 40, 50, 60, 70, 80, 92, 100, 112, 128, 180], [1.688, 1.697, 1.698, 1.686, 1.660, 1.628, 1.604, 1.606, 1.634, 1.604, 1.562, 1.545])
            k = (groups["head"] & ~groups["ears"]) * ramp(y, stop - 0.004, stop + 0.016)
        k = 0.78 * k[:, None]
        color = color * (1 - k) + k * np.minimum(1, linear(tint) / linear(me["skin"]))

    def part_of(name, F, mat, c, delta):
        u, f = np.unique(F, return_inverse=True)
        piece(name, V[u], f.reshape(-1, 4), W[u], mat, None if c is None else c[u], {k: d[u] for k, d in move.items()} if delta else None)

    # drawn from one side only: where the wall inside the mouth would come through a cheek, its back is not shown
    bare = material(me["skin"], 0.55, bumps=[0.05, 9]) | {"doubleSided": False}
    seen = skin[~hidden[skin].all(1)]
    face_ = groups["head"][seen].any(1)
    part_of("Face", seen[face_], bare, color, True)
    if (~face_).any():
        part_of("Body", seen[~face_], bare, color, False)
    c = np.ones((len(T0), 3)) * [0.34, 0.09, 0.085]
    c[groups["teeth"]] = (0.78, 0.74, 0.66)
    c[component == 4] = (0.40, 0.12, 0.11)
    # little light comes past the lips: without this the back teeth shine as bright as the front ones
    mouth_ = np.isin(component, (3, 4))
    c *= (1 - 0.75 * ramp(T0[mouth_, 2].max() - T0[:, 2], 0.010, 0.032))[:, None]
    part_of("Mouth", faces(3, 4), material([1, 1, 1], 0.4), c, True)
    c = np.ones((len(T0), 3)) * [0.66, 0.62, 0.58]
    for s_ in (1, -1):  # white is only bright beside the iris; the lids shade it, the corners are red
        q = (component == 1) & (x * s_ > 0)
        ir = q & groups["irises"]
        c0, r0 = T0[ir].mean(0), 0
        r_ = np.hypot(x - c0[0], y - c0[1])
        r0 = r_[ir].max()
        k = ramp(r_, r0 * 1.05, r0 * 2.3)[:, None]
        white = (np.array([0.70, 0.67, 0.63]) * (1 - k) + np.array([0.50, 0.33, 0.29]) * k) * (1 - 0.5 * ramp(y - c0[1], 0.0015, 0.0065)[:, None])
        c[q] = white[q]
        a_ = np.arctan2(y - c0[1], x - c0[0])
        inner_ = 0.75 + 0.75 * soft(r_ / r0 - 0.55, 0.22) + 0.22 * np.sin(a_ * 17) * np.sin(a_ * 7 + 1)
        c[ir] = (linear(me["eyes"]) * (inner_ * (1 - 0.8 * ramp(r_ / r0, 0.80, 1.0)) * (1 - 0.45 * ramp(y - c0[1], 0, 0.005)))[:, None])[ir]
    c[groups["pupils"]] = 0.002
    part_of("Eyes", faces(1), material([1, 1, 1], 0.06), c, False)

    # ---------- write ----------
    floor = min(p[1][:, 1].min() for p in pieces)
    lift = np.array([0, floor, 0])
    g, bone = Glb(), {}
    # the distance to the clothed trunk at every place around it, negative inside, so that hands and forearms can stay out
    arms_ = [i for i, n in enumerate(names) if any(q in n for q in ("_arm", "_elbow", "_hand"))]
    cloud, dirs = [], []
    for name, P, F, w, *_ in pieces:
        if name in ("Top", "Over", "Hair", "Veil", "Body", "Bottom"):
            drawn = np.zeros(len(P), bool)  # cloth left out below a cape is no surface any more
            drawn[F.ravel()] = True
            q = (w[:, arms_].sum(1) < 0.45) & (P[:, 1] - floor > 0.5) & (P[:, 1] - floor < 1.75)
            if me["hair"].get("long"):  # a long cape is the surface in front of chest and belly; beside the hips the hands hang free
                front3 = (abs(P[:, 0]) < 0.17 + 0.03 * max(me["build"], 0)) & (P[:, 2] > 0) & (P[:, 1] - floor < 1.75)
                q = np.where(front3, drawn & (P[:, 1] - floor > 0.5), q & (name != "Hair") | q & (P[:, 1] - floor > 1.2))
            else:
                q &= drawn
            n = normals(P, F) if own_normals.get(name) is None else own_normals[name]
            cloud.append((P[q] - lift)), dirs.append(n[q])
    cloud, dirs = np.concatenate(cloud), np.concatenate(dirs)
    step_, low_ = 0.04, np.array([-0.48, 0.60, -0.40])
    many_ = np.array([25, 28, 21])
    G = low_ + np.stack(np.meshgrid(*[np.arange(k) for k in many_], indexing="ij"), -1).reshape(-1, 3) * step_
    field = np.zeros(len(G))
    few_, few_n = cloud[::3], dirs[::3]
    block = np.unique(np.floor((G - low_) / (4 * step_) + 1e-6).astype(int), axis=0, return_inverse=True)[1].ravel()
    for b in range(block.max() + 1):  # places close together share the points that can be nearest
        i = np.nonzero(block == b)[0]
        c = G[i].mean(0)
        far = np.linalg.norm(few_ - c, axis=1)
        near = np.nonzero(far < np.partition(far, 6)[6] + 2 * np.linalg.norm(G[i] - c, axis=1).max() + 1e-6)[0]
        d2 = ((G[i, None] - few_[near]) ** 2).sum(-1)
        k = np.argpartition(d2, 6, axis=1)[:, :6]  # several near points decide together what is inside
        out_ = ((G[i, None] - few_[near][k]) * few_n[near][k]).sum(-1).mean(1)
        field[i] = np.sqrt(d2.min(1)) * np.where(out_ < 0, -1, 1)
    J = (J - lift) * UNIT
    for i, n in enumerate(names):
        q = J[i] - (J[parent[i]] if parent[i] >= 0 else 0)
        g.d["nodes"].append({"name": n, "translation": [round(float(v), 6) for v in q]})
        if parent[i] >= 0:
            g.d["nodes"][parent[i]].setdefault("children", []).append(i)
    bind = np.tile(np.eye(4, dtype="f"), (len(names), 1, 1))
    bind[:, 3, :3] = -J  # column after column
    g.d["skins"] = [{"joints": list(range(len(names))), "skeleton": 0, "inverseBindMatrices": g.add(bind.reshape(-1, 16), "MAT4")}]
    order, corners = [0], 0
    for name, P, F, w, mat, col, delta in pieces:
        n = normals(P, F) if own_normals.get(name) is None else own_normals[name]
        uv = None
        if name in prints:  # a point on a seam of the print is there twice
            key = np.c_[F.reshape(-1, 1), np.round(prints[name].reshape(-1, 2) * 4096)].astype(np.int64)
            _, i, j = np.unique(key, axis=0, return_index=True, return_inverse=True)
            at_, uv = F.ravel()[i], prints[name].reshape(-1, 2)[i]
            P, w, n, col, F = P[at_], w[at_], n[at_], col[at_], j.reshape(-1, 4)
        F3 = np.concatenate([F[:, :3], F[:, [0, 2, 3]]])
        F3 = F3[(F3[:, 0] != F3[:, 1]) & (F3[:, 1] != F3[:, 2]) & (F3[:, 0] != F3[:, 2])]
        corners += len(F3)
        four = np.argsort(-w, 1)[:, :4]
        s = np.take_along_axis(w, four, 1)
        s[s < 0.004] = 0
        s /= s.sum(1, keepdims=True)
        X = ((P - lift) * UNIT).astype("f")
        a = {"POSITION": g.add(X, "VEC3", 34962, True), "NORMAL": g.add(n.astype("f"), "VEC3", 34962), "JOINTS_0": g.add(four.astype("u1"), "VEC4", 34962), "WEIGHTS_0": g.add(s.astype("f"), "VEC4", 34962)}
        if col is not None:
            a["COLOR_0"] = g.add(np.clip(col, 0, 12 if name == "Bottom" else 1.2).astype("f"), "VEC3", 34962)
        if uv is not None:
            a["TEXCOORD_0"] = g.add(uv.astype("f"), "VEC2", 34962)
            mat = dict(mat)
            view = g.view(np.frombuffer(mat.pop("picture"), "u1"))
            g.d |= {"images": [{"bufferView": view, "mimeType": "image/png"}], "samplers": [{"magFilter": 9729, "minFilter": 9987, "wrapS": 10497, "wrapT": 10497}], "textures": [{"source": 0, "sampler": 0}]}
            mat["pbrMetallicRoughness"] = {**mat["pbrMetallicRoughness"], "baseColorTexture": {"index": 0}}
        g.d["materials"].append({"name": name if name not in ("Face", "Body") else "Skin", **mat})
        prim = {"attributes": a, "indices": g.add(F3.astype("<u4").ravel(), "SCALAR", 34963), "material": len(g.d["materials"]) - 1}
        me_ = {"name": name, "primitives": [prim]}
        if delta:
            prim["targets"] = []
            for k, d in delta.items():
                few = np.nonzero(np.linalg.norm(d, axis=1) > 2e-5)[0]
                few = few if len(few) else np.array([0])
                dn = (normals(P + d, F) - n if own_normals.get(name) is None else n * 0).astype("f")
                prim["targets"].append({"POSITION": g.add((d * UNIT).astype("f"), "VEC3", None, True, few), "NORMAL": g.add(dn, "VEC3", None, False, few)})
            me_["extras"], me_["weights"] = {"targetNames": list(delta)}, [0] * len(delta)
        g.d["meshes"].append(me_)
        order.append(len(g.d["nodes"]))
        g.d["nodes"].append({"name": name, "mesh": len(g.d["meshes"]) - 1, "skin": 0})
    g.d["scenes"] = [{"nodes": order, "extras": {"height": round(max(p[1][:, 1].max() for p in pieces) * UNIT - floor * UNIT, 3), "eyes": round(float(J[ix("left_eye"), 1]), 3), "field": {"low": (low_ * UNIT).tolist(), "step": step_ * UNIT, "many": many_.tolist(), "d": np.round(field * UNIT, 2).tolist()}}}]
    g.save(out)
    print(f"{out}: {Path(out).stat().st_size / 1e6:.1f} MB, {corners:,} triangles, {', '.join(p[0] for p in pieces)}", file=sys.stderr)
    return notes


if __name__ == "__main__":
    if "--model" in sys.argv:
        f = model_file()
        print(f"{'ready' if f.is_file() else 'missing'}: {f}\nfrom: {URL} (75 MB, Apache-2.0, by Google)")
        sys.exit(0 if f.is_file() else 1)
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    if np is None:
        inside = [p for p in sorted(glob.glob("/Applications/Blender*.app/Contents/Resources/*/python/bin/python3*") + glob.glob("/usr/share/blender/*/python/bin/python3*") + glob.glob("C:/Program Files/Blender Foundation/*/*/python/bin/python.exe")) if "config" not in p]
        if not inside or os.environ.get("VLOW_GNM_SECOND"):
            sys.exit("numpy is missing. Ask the user, then install it (pip install numpy) or install Blender, which brings it along")
        sys.exit(subprocess.run([inside[-1], "-B", __file__, *sys.argv[1:]], env={**os.environ, "VLOW_GNM_SECOND": "1"}).returncode)
    for note in make(json.loads(Path(sys.argv[1]).read_text(encoding="utf-8")), sys.argv[2]):
        print("! " + note)
