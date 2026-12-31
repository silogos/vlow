"""Clothes made once and worn by everybody. A garment is sewn and draped on a standard body, one for men and one for women, and kept in a file.
A point of the skin has the same number on every body, so the garment follows the skin below it to any other body. Needs numpy only."""
import hashlib
import json
import os
import tempfile
from pathlib import Path

import numpy as np

from cloth import threads

HERE = Path(__file__).resolve().parent


def place(model, top, woman):
    """The file of a garment. Colour and print are not part of it; the scripts are, so a better pattern is made anew."""
    cut = {k: top.get(k) for k in ("style", "sleeves", "fit", "pocket")}
    code = hashlib.sha1(b"".join((HERE / f).read_bytes() for f in ("person.py", "cloth.py")) + json.dumps([cut, woman], sort_keys=True).encode()).hexdigest()[:10]
    for folder in (Path(model).parent / "garments", Path(tempfile.gettempdir()) / "vlow-gnm-garments"):
        try:
            folder.mkdir(parents=True, exist_ok=True)
            if os.access(folder, os.W_OK):
                return folder / ("-".join([top["style"], "woman" if woman else "man", *(f"{k}_{v}" for k, v in cut.items() if k != "style" and v is not None)]) + f"-{code}.npz")
        except OSError:
            pass
    return None


def save(path, garment):
    if path:
        part = path.with_name(f"{path.stem}-{os.getpid()}.npz")
        np.savez_compressed(part, **{k: v.astype("f4") if v.dtype == float else v for k, v in garment.items()})
        os.replace(part, path)
        for older in path.parent.glob(path.stem.rsplit("-", 1)[0] + "-??????????.npz"):  # the same garment by an earlier version of the scripts
            if older != path:
                older.unlink(missing_ok=True)


def follow(P, old, new, many=20):
    """How far each place moves when the body `old` becomes the body `new`: as the skin near it does, evened out."""
    cell = 0.05
    out = np.zeros_like(P)
    key = np.floor(P / cell).astype(int)
    groups, back = np.unique(key, axis=0, return_inverse=True)
    back = back.ravel()
    order = np.argsort(back)
    ends = np.r_[0, np.cumsum(np.bincount(back))]
    for g in range(len(groups)):  # places close together share their candidates
        i = order[ends[g]:ends[g + 1]]
        c = (groups[g] + 0.5) * cell
        far = np.sqrt(((old - c) ** 2).sum(1))
        near = np.nonzero(far < np.partition(far, many)[many] + cell * 1.8)[0]
        d2 = ((P[i, None] - old[near]) ** 2).sum(-1)
        soft = np.partition(d2, many, 1)[:, many][:, None]  # the share runs out at the farthest one, so nothing jumps
        k = np.clip(1 - d2 / soft, 0, 1) ** 2 / (d2 + 0.012 ** 2)
        out[i] = (k @ (new - old)[near]) / k.sum(1, keepdims=True)
    return out


def beside(P, cloth, many=10):
    """The points of the cloth around each place, and their shares."""
    at, share = np.zeros((len(P), many), int), np.zeros((len(P), many))
    for a in range(0, len(P), 300):
        d2 = ((P[a:a + 300, None] - cloth[None]) ** 2).sum(-1)
        i = np.argpartition(d2, many, 1)[:, :many]
        k = 1 / (np.take_along_axis(d2, i, 1) + 0.006 ** 2)
        at[a:a + 300], share[a:a + 300] = i, k / k.sum(1, keepdims=True)
    return at, share


def even(D, F, times):
    e = threads(F)[0]
    n = len(D)
    many = np.maximum(np.bincount(e.ravel(), minlength=n), 1)[:, None]
    for _ in range(times):
        D = (D + np.stack([np.bincount(e[:, 0], D[e[:, 1], q], n) + np.bincount(e[:, 1], D[e[:, 0], q], n) for q in range(3)], 1) / many) / 2
    return D


def wear(garment, skin_new, solid, gap):
    """garment: from save(). skin_new: the same skin points on this body. solid: what the cloth has to stay out of. -> places of the top and of its buttons."""
    P, F = garment["P"].astype(float), garment["F"]
    old = garment["skin"].astype(float)
    main = int(garment["main"])
    X = P + follow(P, old, skin_new)
    Fm = garment["Fs"]
    for step in range(5):  # out of the body, and the cloth around it goes along
        out, way = solid.depth(X[:main])
        push = way * np.clip(gap - out, 0, 0.05)[:, None]
        if (gap - out).max() < 0.0005:
            break
        soft = even(push, Fm, 4)
        need = np.maximum(np.linalg.norm(push, axis=1), 1e-9)[:, None]
        push = np.where((soft * push).sum(1, keepdims=True) / need < need, push, soft)
        X[:main] += push
        # what is sewn on goes where the cloth below it goes
        X[main:] += (push[garment["on"]] * garment["share"][..., None]).sum(1)
    B = garment["Bp"].astype(float)
    if len(B):
        each = int(garment["each"])
        at = garment["Bon"].reshape(-1, each)
        B = B + np.repeat((X - P)[at].mean(1), each, 0)
    return X, B
