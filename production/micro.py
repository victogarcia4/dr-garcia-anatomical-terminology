from studio import *


@lru_cache(None)
def skinset():
    group = []
    # Surface and exposed edge with a wavy epidermal junction
    x, z = np.meshgrid(np.linspace(-5.45, 5.45, 135), np.linspace(-3.2, 1.02, 51))
    h = (
        0.048 * np.sin(x * 6 + z * 1.6)
        + 0.026 * np.cos(x * 4.8 - z * 3)
        + 0.016 * np.cos(z * 16 - x * 2)
    )
    group.append(surface(np.stack([x, 1.51 + h, z], 2), "e69978"))
    x, v = np.meshgrid(np.linspace(-5.45, 5.45, 135), np.linspace(0, 1, 11))
    h = (
        0.048 * np.sin(x * 6 + 1.02 * 1.6)
        + 0.026 * np.cos(x * 4.8 - 1.02 * 3)
        + 0.016 * np.cos(1.02 * 16 - x * 2)
    )
    base = 1.08 + 0.105 * np.sin(x * 11) + 0.027 * np.sin(x * 17)
    group.append(
        surface(
            np.stack([x, base + (1.51 + h - base) * v, np.ones_like(x) * 1.02], 2),
            "d07557",
        )
    )
    group.append(
        surface(
            np.stack([x, base - (1 - v) * 3.5, np.ones_like(x) * 0.17], 2), "eba580"
        )
    )
    # Eccrine duct and secretory coil
    q = np.linspace(0, 11 * pi, 261)
    group.append(
        tube(
            np.stack(
                [
                    0.40 * np.sin(q),
                    -1.05 + 0.35 * np.cos(1.44 * q) + q * 0.011,
                    0.70 + 0.30 * np.cos(q),
                ],
                1,
            ),
            0.13,
            "ebba79",
        )
    )
    q = np.linspace(-0.98, 1.54, 121)
    group.append(
        tube(
            np.stack([0.073 * np.sin(q * 11), q, 0.74 + 0.076 * np.cos(q * 11)], 1),
            0.094,
            "d8924f",
        )
    )
    for x0 in [-3.57, 2.05, 3.34]:
        q = np.linspace(0, 1, 34)
        group.append(
            tube(
                np.stack([x0 - 0.6 * q, -0.58 + 3.53 * q, 0.61 + q * 0.086], 1),
                0.092 * (1 - q * 0.90),
                "683c2c",
            )
        )
        group.append(
            tube(
                np.stack([x0 - 0.6 * q, -0.58 + 1.64 * q, 0.64 + q * 0.086], 1),
                0.178 * (1 - q * 0.41),
                "a84d43",
            )
        )
    rng = np.random.default_rng(18)
    fat = []
    for x0 in np.arange(-5.2, 5.38, 0.40):
        for y0 in [-2.58, -2.23]:
            fat.append(
                [
                    x0 + rng.uniform(-0.14, 0.14),
                    y0 + rng.uniform(-0.1, 0.1),
                    0.51 + rng.uniform(-0.18, 0.18),
                    rng.uniform(0.22, 0.35),
                    *col("ffc36c"),
                    0,
                ]
            )
    group.append(Object(fat))
    return group


@lru_cache(None)
def afferent():
    group = []
    for k in range(5):
        v = np.linspace(0, 1, 51)
        group.append(
            tube(
                np.stack(
                    [
                        -1.72 + 0.12 * np.sin(v * 6) + (k - 2) * 0.35 * v,
                        -0.89 + v * (1.75 - 0.083 * abs(k - 2)),
                        0.72 + 0.10 * np.sin(v * 11),
                    ],
                    1,
                ),
                0.047,
                "ffe393",
            )
        )
    v = np.linspace(0, 1, 51)
    group.append(
        tube(
            np.stack(
                [
                    -1.72 - 3.69 * v,
                    -0.89 - 0.25 * v + 0.093 * np.sin(v * 11),
                    0.72 + 0.08 * np.cos(v * 9),
                ],
                1,
            ),
            0.093,
            "f4c04b",
        )
    )
    return group


@lru_cache(None)
def capillary():
    v = np.linspace(-5.38, 5.38, 151)
    return tube(np.stack([v, -0.10 * np.sin(v * 2), v * 0], 1), 0.20, "b52d3a")


def skin(t, u, mode):
    R = rot(0.14 * sin(0.36 * t), 0.33 + 0.084 * cos(0.29 * t), 0.025)
    T = V([2.1, 0.0, -0.55])
    s = 1.04
    for ob in skinset() + afferent():
        ob.draw(T, s, R)
    size = 0.48 + 0.64 * (
        ease(u) if mode == "wide" else 1 - ease(u) if mode == "cold" else 0.7
    )
    V0 = T + R @ V([0, -1.73, 0.8])
    capillary().draw(V0, s, R @ np.diag([1.0, size, size]))
    v = np.arange(20)
    x = (v * 0.52 + 1.67 * t) % 10.4 - 5.2
    O.show(
        particles(
            V0
            + np.stack([x, -0.10 * size * np.sin(x * 2), x * 0 + 0.176 * size], 1)
            @ R.T
            * s,
            0.068,
            "f58e77",
        )
    )
    if mode == "sensor":
        a = (t * 0.45) % 1
        pos = [
            -1.72 - 3.69 * max(0, a - 0.32) / 0.68,
            0.86 - 1.75 * min(1, a / 0.32) - 0.19 * a,
            0.88,
        ]
        O.show(particles([T + s * R @ pos], 0.163, "fff494", 0.69))
    if mode in ("sweat", "wide", "cool"):
        for k in range(3):
            v = (t * 0.29 + k * 0.34) % 1
            sz = (0.02 + 0.24 * sin(v * pi)) * (1 - 0.91 * u if mode == "cool" else 1.0)
            a = [0.11 * k, 1.54 + sz, 0.74 - 0.43 * k]
            orb("4cb7dc", 1, 0.89, 1).draw(T + R @ a * s, sz, R)
        q = np.arange(46)
        v = (q * 0.037 + t * 0.48) % 1
        O.show(
            particles(
                T
                + np.stack(
                    [
                        np.sin(q * 3) * v * 0.65,
                        1.66 + 1.86 * v,
                        0.66 + np.cos(q * 3) * v * 0.65,
                    ],
                    1,
                )
                @ R.T
                * s,
                0.052 * (1 - v),
                "419ecb",
                0.27,
            )
        )


@lru_cache(None)
def neuron():
    items = []
    rng = np.random.default_rng(42)
    for k in range(11):
        a = (k + 0.88) * 2 * pi / 12
        v = np.linspace(0, 1, 81)
        end = 2.2 + 0.85 * sin(k * 8)
        path = np.stack(
            [
                -1.93 + end * v * cos(a) + 0.136 * np.sin(v * 8),
                end * v * sin(a) + 0.115 * np.cos(v * 9),
                0.52 * np.cos(v * 5 + k),
            ],
            1,
        )
        items.append(tube(path, 0.143 * (1.08 - v), "d38142"))
        for m in [25, 48, 68]:
            b = a + rng.choice([-1, 1]) * 0.68
            arr = path[m] + np.stack(
                [
                    v * cos(b) + 0.053 * np.cos(9 * v),
                    v * sin(b) + 0.10 * np.sin(v * 7),
                    v * 0.45,
                ],
                1,
            )
            items.append(tube(arr, 0.065 * (1.06 - v), "d39657", 7))
    v = np.linspace(-2, 5, 102)
    items.append(
        tube(
            np.stack([v, 0.26 * np.sin(v * 1.45), 0.12 * np.sin(v * 0.7)], 1),
            0.117,
            "d58142",
        )
    )
    return items


def signal(t, u):
    R = rot(0.31 * sin(t * 0.35), 0.28 * sin(t * 0.48), 0.20)
    T = V([2, 0, 0])
    for ob in neuron():
        ob.draw(T, 1, R)
    orb("db8e54", 0.94, 0.91, 0.77, "clot").draw(T + R @ [-1.95, 0, 0], 1, R)
    orb("884351", 0.35, 0.35, 0.34).draw(T + R @ [-1.95, 0, 0.61], 1, R)
    for x in np.arange(-0.57, 4.6, 1.04):
        orb("e7c990", 0.48, 0.234, 0.26).draw(
            T + R @ [x, 0.26 * sin(x * 1.45), 0.12 * sin(x * 0.7)],
            1,
            R @ rot(0, 0, 0.32 * cos(x * 1.45)),
        )
    v = ((t * 0.38) % 1) * 6.9 - 2
    O.show(
        particles(
            [T + R @ [v, 0.26 * sin(v * 1.45), 0.12 * sin(v * 0.7) + 0.23]],
            0.187,
            "ffdd51",
            0.74,
        )
    )


@lru_cache(None)
def sacs():
    obs = []
    rng = np.random.default_rng(71)
    for k in range(9):
        a = k * 0.74
        v = np.linspace(0, 1, 75)
        obs.append(
            tube(
                np.stack(
                    [
                        1.8 * np.cos(a + v * 0.9) * v,
                        2.65 - 3.95 * v,
                        1.87 * np.sin(a + v * 0.9) * v,
                    ],
                    1,
                ),
                0.14,
                "e99175",
            )
        )
        for j in range(7):
            v = np.linspace(0, 1, 43)
            b = 2 * pi * j / 7
            c = np.array(
                [
                    1.8 * cos(a + 0.9) + 0.60 * cos(b),
                    -1.45 + 0.52 * sin(b),
                    1.87 * sin(a + 0.9) + rng.uniform(-0.6, 0.6),
                ]
            )
            obs.append((c, rng.uniform(0.52, 0.72)))
            o = np.stack(
                [
                    0.62 * np.cos(v * pi * 1.64),
                    0.63 * np.sin(v * pi * 1.64),
                    0.15 * np.sin(v * 9),
                ],
                1,
            )
            obs.append(tube(c + o, 0.047, "bd3743" if j % 2 else "4879a6", 7))
    return obs


def alveoli(t, u):
    R = rot(t * 0.28, -0.38, 0.22)
    T = V([2.15, 0.31, 0])
    for ob in sacs():
        if isinstance(ob, tuple):
            orb("ec9b88").draw(T + R @ ob[0], ob[1] * (1 + 0.105 * sin(t * 2.33)), R)
        else:
            ob.draw(T, 1, R)
    v = (np.arange(17) * 0.12 + t * 0.31) % 1
    O.show(
        particles(
            T
            + np.stack(
                [0.35 * np.sin(34 * v), 3.77 - 4.89 * v, 0.35 * np.cos(38 * v)], 1
            )
            @ R.T,
            0.106,
            "50baca",
            0.35,
        )
    )
