from studio import *
from micro import *
from direct import human, blood, heartshot


@lru_cache(None)
def lymphset():
    objs = []
    for k in [-1, 1]:
        a = np.linspace(0, 1, 78)
        objs.append(
            tube(
                np.stack(
                    [a * 5 * k, 0.41 * np.sin(a * 5) * k, 0.24 * np.sin(8 * a)], 1
                ),
                0.245,
                "419488",
            )
        )
    for k in [-1, 1]:
        for j in [-1, 1]:
            a = np.linspace(0, 1, 48)
            objs.append(
                tube(
                    np.stack(
                        [
                            (2.38 + 2.28 * a) * k,
                            j * 2.43 * a + 0.24 * np.sin(6 * a) * k,
                            0.15 * np.cos(a * 7),
                        ],
                        1,
                    ),
                    0.127,
                    "72b59f",
                )
            )
    return objs


def lymph(t, j, u):
    R = rot(0.24 * sin(t * 0.39), 0.31 * cos(t * 0.38), 0.4)
    T = V([2.25, 0, 0])
    for g in lymphset():
        g.draw(T, 1, R)
    for x, y in [(0, 0), (-2.42, -0.27), (2.42, 0.27)]:
        orb("398d87", 0.78, 0.61, 0.56, "clot").draw(T + R @ [x, y, 0], 1, R)
    for k in range(36):
        x = 10 * ((t * 0.14 + k * 0.083) % 1) - 5
        if abs(x) > 4.8:
            continue
        O.show(
            particles(
                [
                    T
                    + R
                    @ [
                        x,
                        0.41 * sin(x) + 0.014 * cos(4 * t + k),
                        0.24 * sin(abs(x) * 1.6) + 0.238,
                    ]
                ],
                0.074,
                "eeffb3",
                0.37,
            )
        )
    if j == 2:
        for k in range(6):
            a = k * 1.13 + 0.27 * t
            orb("f3cba7", 1, 1, 1, "clot").draw(
                T + R @ [0.76 * cos(a), 0.55 * sin(a), 0.47], 0.147, rot(t, k)
            )


def systems(i, j, t, u, p):
    a = 0.47 * sin(0.39 * t)
    if i == 0:
        if j == 0:
            leg(t, u)
        elif j == 1:
            human(t, u, 0)
        else:
            anatomy(bones + inside, (0, 1.10, 0), 6.2, a, beat=beat(t))
    elif i == 1:
        skin(t, u, ["surface", "surface", "sweat"][j])
    elif i == 2:
        if j == 0:
            anatomy(bones, (0, 0.88, 0), 4.57, a)
        elif j == 1:
            anatomy(
                [
                    "pelvis",
                    "femur_r",
                    "femur_l",
                    "spine_lumbar",
                    "patella_r",
                    "lower_leg_r",
                ],
                (0, 0.794, 0),
                14,
                a,
                0.2,
                high={"femur_r": "e29d67"},
            )
        else:
            leg(t, u)
    elif i == 3:
        if j == 0:
            signal(t, u)
        if j == 1:
            blood(t, u, hormones=True)
        if j == 2:
            anatomy(
                [
                    "kidney_r",
                    "kidney_l",
                    "adrenal_r",
                    "adrenal_l",
                    "pancreas",
                    "spleen",
                    "aorta",
                    "vena_cava_inferior",
                ],
                (0, 1.119, 0),
                32,
                a,
                0.17,
                cut=(0, 1, 0, -1.19),
            )
    elif i == 4:
        if j == 0:
            anatomy(lungs, (0, 1.34, 0), 23.5, a, breath=sin(t * 2.1))
        if j == 1:
            alveoli(t, u)
        if j == 2:
            heartshot(t, u)
    elif i == 5:
        if j == 0:
            blood(t, u)
        else:
            lymph(t, j, u)
    elif i == 6:
        if j == 0:
            anatomy(
                ["stomach", "esophagus", "small_intestine", "pancreas", "spleen"],
                (0, 1.082, 0),
                20,
                a,
                cut=(0, 1, 0, -1.303),
            )
        if j == 1:
            anatomy(
                ["colon", "small_intestine", "appendix"],
                (0, 1.01, 0),
                23.5,
                a,
                high={"colon": "cc7153", "small_intestine": "eac8a7"},
            )
        if j == 2:
            anatomy(
                renal,
                (0, 0.99, 0),
                20,
                a,
                high={"ureter_l": "f09c57", "ureter_r": "f09c57"},
            )
    elif i == 7:
        if j == 0:
            anatomy(female, (0, 0.856, -0.016), 63, a, 0.15)
        if j == 1:
            anatomy(
                female,
                (0, 0.876, -0.016),
                68,
                0.47 * sin(t * 0.44),
                -0.18,
                high={"f_ovary_l": "ffac34", "f_ovary_r": "ffac34"},
            )
        if j == 2:
            human(t, u, 0)


lab = [
    [
        ["Taking a step", "Hip and thigh muscles"],
        ["Movement", "Muscles pull on bones"],
        ["Eleven systems", "A coordinated response"],
    ],
    [
        ["Skin", "A protective barrier"],
        ["Accessory structures", "Hair and sweat glands"],
        ["Evaporation", "Heat leaves the skin"],
    ],
    [
        ["Skeleton", "Support, protection and leverage"],
        ["Bone", "Mineral storage and marrow"],
        ["Skeletal muscle", "Force transfers to bone"],
    ],
    [
        ["Nervous system", "Rapid electrical signaling"],
        ["Endocrine system", "Hormones travel in blood"],
        ["Pancreas", "Insulin helps regulate glucose"],
    ],
    [
        ["Respiration", "Trachea, bronchi and lungs"],
        ["Alveoli", "A surface for gas exchange"],
        ["Circulation", "The heart propels blood"],
    ],
    [
        ["Tissue fluid", "Fluid leaves blood capillaries"],
        ["Lymphatic vessels", "Fluid returns to circulation"],
        ["Lymph nodes", "Immune cells monitor lymph"],
    ],
    [
        ["Digestion", "Stomach and small intestine"],
        ["Large intestine", "Water absorption"],
        ["Urinary system", "Kidneys, ureters and bladder"],
    ],
    [
        ["Reproduction", "Female reproductive organs"],
        ["Ovaries and uterus", "Gametes and development"],
        ["One step uphill", "Muscles, lungs and circulation"],
    ],
]


def leg(t, u):
    O.mesh["flex"] = 0.79 * sin(pi * u) ** 2
    anatomy(
        [
            "quadriceps_r",
            "quadriceps_l",
            "hamstrings_r",
            "hamstrings_l",
            "femur_r",
            "femur_l",
            "pelvis",
            "patella_l",
            "patella_r",
            "lower_leg_l",
            "lower_leg_r",
            "calf_r",
            "calf_l",
            "shin_muscles_r",
            "shin_muscles_l",
            "foot_l",
            "foot_r",
            "foot_muscles_l",
            "foot_muscles_r",
            "adductors_l",
            "adductors_r",
            "gluteal_r",
            "gluteal_l",
        ],
        (0, 0.51, 0.045),
        7.7,
        -0.93 + 0.24 * sin(0.6 * t),
    )
    O.mesh["flex"] = 0.0
