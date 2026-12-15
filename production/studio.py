from pathlib import Path
import os, json, sys, time, subprocess, math
from functools import lru_cache
from math import sin, cos, pi
import numpy as np
from PIL import Image, ImageFont, ImageDraw
import optics as O
from optics import rot, Object
from stage import names
from imageio_ffmpeg import get_ffmpeg_exe

os.chdir(Path(__file__).parent)
data = json.loads(Path("parts/index.json").read_text())
V = np.array
default = (0.0, 0.0, 0.0, -10.0)


def col(h):
    return np.array(bytes.fromhex(h).hex() and list(bytes.fromhex(h))) / 255


def clamp(t):
    return min(1, max(0, t))


def ease(t):
    t = clamp(t)
    return t * t * (3 - 2 * t)


def tint(n):
    if n.startswith("f_"):
        return "ed8878" if "ovary" not in n else "ffbf76"
    g = data[n][0]
    if g == "skeleton":
        return "e7cdac"
    if g == "vessels":
        return "3c678f" if "vein" in n or "vena_" in n or "pulmonary" in n else "d42d37"
    if g == "muscles":
        return "ad3b39" if "chest" not in n else "c95245"
    if "lung" in n:
        return "df8e89"
    if "kidney" in n:
        return "9c3438"
    if "brain" in n or "cerebell" in n:
        return "e49a83"
    if n in ["trachea", "bronchi", "larynx"]:
        return "a6cbcc"
    if "adrenal" in n or n in ["pituitary", "pancreas"]:
        return "f7ad53"
    return dict(
        heart="ae3b3c",
        liver="923336",
        gallbladder="58815c",
        spleen="943c58",
        stomach="ed9384",
        colon="c77d63",
        small_intestine="e4a077",
        spinal_cord="f1c272",
        eye_l="ece2d1",
        eye_r="ece2d1",
        skin="d69271",
        appendix="bb4239",
    ).get(n, "daa479")


def group(g):
    return [n for n in data if data[n][0] == g]


bones = group("skeleton")
muscles = group("muscles")
vessels = group("vessels")
chest = "heart coronary_arteries aorta lung_l lung_r trachea bronchi pulmonary_vessels vena_cava_superior vena_cava_inferior".split()
lungs = "lung_l lung_r trachea bronchi".split()
gut = "liver gallbladder stomach pancreas spleen colon small_intestine appendix esophagus".split()
brain = "brain cerebellum brainstem pituitary spinal_cord".split()
renal = "kidney_l kidney_r bladder ureter_l ureter_r".split()
female = [n for n in data if n.startswith("f_")]
thorax = chest + ["diaphragm"]
inside = thorax + gut + brain + renal + ["eye_l", "eye_r"]
body = bones + muscles + inside
heart = [
    "heart",
    "coronary_arteries",
    "aorta",
    "pulmonary_vessels",
    "vena_cava_superior",
]


@lru_cache(None)
def part(n, c):
    group, count, tri = data[n]
    a = np.fromfile("parts/" + n + ".bin", np.float32)
    x = a[: count * 6].reshape(-1, 6)
    face = a[count * 6 :].view("u4")
    lo = x[:, :3].min(0)
    hi = x[:, :3].max(0)
    rgb = np.tile(col(c), (count, 1))
    if group == "muscles":
        rgb *= 1 + 0.06 * np.sin(x[:, 0:1] * 1200 + x[:, 2:3] * 980)
    return Object(np.hstack((x, rgb)), face), (lo + hi) / 2, (hi - lo) / 2


def anatomy(
    keys,
    center,
    scale,
    angle=0,
    tilt=0,
    roll=0,
    offset=(2.12, 0, 0),
    high={},
    cut=default,
    beat=0,
    breath=0,
    muted=False,
):
    R = rot(angle, tilt, roll)
    T = V(offset) - R @ V(center) * scale
    O.mesh["freq"] = scale
    O.mesh["cut"] = cut
    for n in dict.fromkeys(keys):
        if n in ("lung_l", "lung_r"):
            side = 1 if n == "lung_l" else -1
            size = scale * (1 + 0.027 * breath)
            lobe(side).draw(
                T + R @ V([side * 0.072, 1.34, 0]) * (scale - size), size, R
            )
            continue
        if n not in data:
            continue
        ob, c, r = part(n, high.get(n, "c0cbd0" if muted else tint(n)))
        pc = T + R @ c * scale
        rad = abs(R) @ r * scale
        if (
            abs(pc[1]) > 5 + rad[1] + 0.24 * (rad[2] - pc[2])
            or abs(pc[0]) > 8.4 + rad[0] + 0.42 * (rad[2] - pc[2])
            or pc[2] - rad[2] > 10
        ):
            continue
        s = scale
        if n in ("heart", "coronary_arteries"):
            s *= 1 - 0.066 * beat
        if n.startswith("lung_"):
            s *= 1 + 0.032 * breath
        ob.draw(T + R @ c * (scale - s), s, R)
    O.mesh["freq"] = 1.0
    O.mesh["cut"] = default


def surface(p, c):
    a, b = p.shape[:2]
    idx = np.arange(a * b).reshape(a, b)[:-1, :-1].flatten()
    f = (idx[:, None] + np.array([0, 1, b, 1, b + 1, b])).ravel()
    n = np.cross(np.gradient(p, axis=1), np.gradient(p, axis=0))
    n /= np.maximum(1e-9, np.linalg.norm(n, axis=2, keepdims=True))
    colors = col(c) if isinstance(c, str) else c
    return Object(
        np.concatenate([p, n, np.broadcast_to(colors, p.shape)], axis=2).reshape(-1, 9),
        f,
    )


@lru_cache(None)
def orb(c, rx=1, ry=1, rz=1, shape=""):
    a, b = np.meshgrid(np.linspace(0, 2 * pi, 65), np.linspace(-1.57, 1.57, 42))
    u = np.cos(a) * np.cos(b)
    v = np.sin(b)
    w = np.sin(a) * np.cos(b)
    if shape == "rbc":
        v *= 0.32 + 1.28 * (u * u + w * w)
    if shape == "clot":
        v += 0.10 * np.sin(u * 17) * np.cos(w * 8)
        u += 0.07 * np.sin(18 * w + v * 8)
    return surface(np.stack([u * rx, v * ry, w * rz], 2), c)


def tube(points, r, c, res=13):
    p = V(points)
    t = np.gradient(p, axis=0)
    t /= np.maximum(1e-9, np.linalg.norm(t, axis=1, keepdims=True))
    normal = np.cross(t, np.eye(3)[np.argmin(abs(t).max(0))])
    normal /= np.maximum(1e-9, np.linalg.norm(normal, axis=1, keepdims=True))
    b = np.cross(t, normal)
    a = np.linspace(0, 2 * pi, res)[None, :, None]
    return surface(
        p[:, None, :]
        + np.asarray(r).reshape(-1, 1, 1)
        * (normal[:, None, :] * np.cos(a) + b[:, None, :] * np.sin(a)),
        c,
    )


def particles(x, r, c, g=0):
    x = np.array(x).reshape(-1, 3)
    return np.column_stack(
        [
            x,
            np.broadcast_to(r, len(x)),
            np.broadcast_to(col(c), x.shape),
            np.full(len(x), g),
        ]
    )


def beat(t):
    return (
        0.95 * max(0, sin(t * 2 * pi * 1.16)) ** 4
        + 0.25 * max(0, sin(t * 4 * pi * 1.16)) ** 6
    )


def heartshot(t, u, side=0):
    anatomy(
        heart,
        [0.019, 1.306, 0.018],
        53 + 6 * sin(u * pi),
        side + 0.41 * sin(0.26 * t),
        -0.12 + 0.08 * cos(t * 0.23),
        -0.08,
        beat=beat(t),
        cut=(0, 1, 0, -1.375),
    )


def atomshot(t, j, u):
    # Helium-4, protons and neutrons in a tetrahedral cluster. Cloud is a probability visualization.
    R = rot(0.42 * t, 0.32 * sin(0.67 * t), 0.18 * t)
    T = V([2.0, 0.0, 0.0])
    s = 1.17 - 0.44 * ease((t - 4) / 5)
    if j == 3 or (j == 2 and u > 0.55):
        orb("df483b").draw(T, 1.29 + 0.11 * sin(t), R)
    else:
        for k, a in enumerate([(1, 1, 1), (-1, -1, 1), (1, -1, -1), (-1, 1, -1)]):
            orb("eb493a" if k < 2 else "426897").draw(T + R @ V(a) * s * 0.658, s, R)
    cloud.draw(T, 1 + 0.06 * sin(t), rot(0.14 * t, 0, 0.07 * t))


def water(t, u):
    R = rot(0.78 * sin(t * 0.51), 0.46 * sin(0.38 * t), 0.31 * sin(0.43 * t))
    T = V([2.05, 0.06, 0])
    orb("e23834").draw(T, 1.53, R)
    for side in [-1, 1]:
        v = R @ V([1.77 * side, -1.37, 0])
        orb("e2eef8").draw(T + v * (1 + 0.78 * (1 - ease(u * 2.4))), 0.95, R)
        if u > 0.16:
            O.show(
                particles(
                    T + np.linspace(0, 1, 35)[:, None] * v * ease((u - 0.16) * 4),
                    0.30,
                    "a3cbdb",
                )
            )


def folded(t, u):
    protein.draw((2, 0, 0), 0.142 + 0.015 * sin(pi * u), rot(t * 0.31, t * 0.16))


def init_micro():
    global protein, cloud
    rng = np.random.default_rng(131)
    xyz = rng.normal(size=(7700, 3)) * 1.58
    xyz = xyz[np.linalg.norm(xyz, axis=1) < 3.88]
    cloud = Object(particles(xyz, rng.uniform(0.005, 0.020, len(xyz)), "3499bf", 0.14))
    atoms = [
        l
        for l in Path("myoglobin.pdb").read_text().splitlines()
        if l.startswith(("ATOM  ", "HETATM"))
    ]
    p = V([[float(l[i : i + 8]) for i in (30, 38, 46)] for l in atoms])
    p -= p.mean(0)
    protein = Object(
        [
            list(v)
            + [1.4]
            + list(
                col(
                    {"N": "4a73b8", "O": "de483b", "C": "52a6a0", "S": "ffb152"}.get(
                        l[76:78].strip(), "ffa057"
                    )
                    if "HEM" not in l
                    else "f1a03d"
                )
            )
            + [0.03]
            for v, l in zip(p, atoms)
        ]
    )


@lru_cache(None)
def mito():
    a, b = np.meshgrid(np.linspace(0, 2 * pi, 125), np.linspace(0, 1.57, 42))
    u = np.cos(a) * np.cos(b)
    v = np.sin(a) * np.cos(b)

    def bend(x):
        return 0.34 * x * x - 0.22 + 0.13 * np.sin(x * 3)

    wall = surface(np.stack([2.10 * u, v + bend(u), -np.sin(b)], 2), "ba4829")
    rim = tube(np.stack([2.10 * u[0], v[0] + bend(u[0]), v[0] * 0], 1), 0.067, "f49247")
    a, b = np.meshgrid(np.linspace(0, 2 * pi, 851), np.linspace(0, 1.57, 42))
    x = np.cos(a) * np.cos(b)
    y = np.sin(a) * np.cos(b)
    y *= 0.85 * (
        1
        - 1.38
        * np.exp(-((np.sin(4 * pi * x + 0.74 * np.sign(y)) / 0.34) ** 2))
        * np.minimum(1, abs(y) * 2)
    )
    y += bend(x)
    return [
        wall,
        rim,
        surface(np.stack([1.94 * x, y, -0.82 * np.sin(b)], 2), "e17b3a"),
        tube(np.stack([1.94 * x[0], y[0], y[0] * 0], 1), 0.046, "ffcb6c"),
    ]


def mitochondria(t, j, u):
    R = rot(0.22 * sin(t * 0.5), 0.53 * cos(t * 0.36), 0.30 + 0.16 * sin(0.26 * t))
    T = V([2, 0.25, 0])
    s = 1.81 + 0.14 * sin(0.23 * t)
    if j == 2:
        s *= 1 - 0.62 * ease(u * 1.6)
    for o in mito():
        o.draw(T, s, R)
    if j == 1:
        q = np.arange(35)
        v = (q * 0.732 + t * 0.24) % 1
        O.show(
            particles(
                T
                + np.stack(
                    [np.sin(q * 322) * 2.6, np.cos(q * 31) + v * 1.35, v * 2.5], 1
                )
                @ R.T,
                0.09,
                "00b8bc",
                0.31,
            )
        )
    if j == 2:
        for k in range(7):
            a = k * 2 * pi / 7
            for o in mito():
                o.draw(
                    T + V([cos(a) * 3.85, sin(a) * 2.5, -2.1]) * 1.2,
                    0.47,
                    rot(0.3, a, 0.66 * sin(a + t * 0.21)),
                )


@lru_cache(None)
def musclefiber():
    x, a = np.meshgrid(np.linspace(-1, 1, 241), np.linspace(0, 2 * pi, 40))
    r = (0.38 + 0.026 * np.sin(x * 17) + 0.012 * np.sin(a * 8)) * (
        1 - 0.19 * abs(x) ** 15
    )
    p = np.stack([2.25 * x, r * np.sin(a) + 0.083 * np.sin(x * 4), r * np.cos(a)], 2)
    band = 0.65 + 0.19 * np.sin(x * 78) + 0.11 * np.cos(x * 156) + 0.06 * np.sin(a * 17)
    return surface(p, col("ef7467") * band[:, :, None] + 0.075)


def tissue(t, u, fast=False):
    R = rot(0.24 * sin(0.3 * t), 0.1, 0.32 + 0.06 * sin(t * 0.23))
    for j in range(-4, 5):
        for k in range(-1, 2):
            phase = (t * (3.5 if fast else 1.35) - k * 0.19 - j * 0.04) % 1
            v = sin(pi * phase) ** 6
            center = V([2, 0, -abs(j) * 0.28]) + R @ V(
                [k * 4.32 + sin(j) * 0.62, j * 0.91, 0]
            )
            M = R @ np.diag([1 - 0.037 * v, 1 + 0.12 * v, 1 + 0.12 * v])
            musclefiber().draw(center, 1, M)
            orb("694167", 0.47, 0.17, 0.16).draw(center + M @ V([0.1, 0, 0.31]), 1, M)
            if phase < 0.37:
                O.show(
                    particles(
                        [center + M @ V([(phase / 0.37 - 0.5) * 4.3, 0.22, 0.36])],
                        0.091,
                        "ffd572",
                        0.68,
                    )
                )


@lru_cache(None)
def lobe(side):
    a, t = np.meshgrid(np.linspace(0, 2 * pi, 131), np.linspace(-1.568, 1.568, 101))
    h = np.sin(t)
    r = np.maximum(0, np.cos(t)) ** 0.60 * (1 - 0.28 * h)
    z = -0.011 + 0.077 * np.sin(a) * r
    x = 0.073 + 0.050 * np.cos(a) * r - 0.014 * h
    y = 1.323 + 0.113 * h + 0.029 * np.exp(-(((h + 1) * 4) ** 2)) * np.cos(a + pi)
    # indentation along the medial border of the left lung
    if side == 1:
        x += (
            0.037
            * np.maximum(0, -np.cos(a)) ** 2
            * np.exp(-(((h + 0.27) / 0.63) ** 2))
            * np.maximum(0.1, np.sin(a))
        )
    groove = np.exp(-(((h + 0.33 + z * 6.4) / 0.034) ** 2))
    if side == -1:
        groove += np.exp(-(((h - 0.06 + z * 0.56) / 0.024) ** 2)) * np.maximum(
            0, np.sin(a)
        )
    x -= groove * 0.002 * np.cos(a)
    z -= groove * 0.002 * np.sin(a)
    colors = col("ea9897")[None, None, :] * (
        1
        - 0.30 * groove[:, :, None]
        + 0.04 * np.sin(a * 18 + t * 12)[:, :, None] * np.cos(t * 23)[:, :, None]
    )
    return surface(np.stack([side * x, y, z], 2), colors)
