from studio import *


def blood(t, u, plug=False, hormones=False):
    R = rot(0.18 * cos(t * 0.27), 0.38 * sin(t * 0.24), 0.20)
    T = V([1.6, -0.2, -0.6])
    vessel().draw(T, 1, R)
    for k in range(27):
        x = ((k * 1.73 + t * 2.21) % 17) - 8.5
        v = V([x, 1.14 * sin(k * 8 + 0.48 * t), 1.22 * cos(k * 5 + t * 0.84)])
        orb("c71d29", 1, 0.65, 1, "rbc").draw(
            T + R @ v,
            0.56 + 0.127 * sin(k),
            R @ rot(k + 0.36 * t, sin(0.75 * t + k) * 1.39, k + 0.32 * t),
        )
    if plug:
        for k in range(66):
            w = clamp(1.76 * u - 0.012 * k)
            x = -7 + 8 * ease(w) + 0.91 * cos(k * 41)
            pos = V([x, 1.91 * w + 0.38 * sin(k * 0.9), sin(k * 7) * 0.78])
            orb("f3bc65", 1, 0.68, 1, "clot").draw(
                T + R @ pos, 0.26, R @ rot(x, k, k * 0.4)
            )
    else:
        q = np.arange(42)
        v = (q * 0.72 + t * 0.39) % 1
        if hormones:
            O.show(
                particles(
                    T
                    + np.stack(
                        [
                            (q * 1.73 + t * 2.21) % 17 - 8.5,
                            1.2 * np.sin(q * 5 + t),
                            1.4 * np.cos(q * 7),
                        ],
                        1,
                    )
                    @ R.T,
                    0.11,
                    "ffb02e",
                    0.18,
                )
            )
        else:
            O.show(
                particles(
                    T
                    + np.stack(
                        [
                            np.sin(q * 13) * 4 - 1 + v * 2,
                            1 + v * 2.55,
                            0.87 * np.cos(q * 7),
                        ],
                        1,
                    )
                    @ R.T,
                    0.066,
                    "38aebf",
                    0.18,
                )
            )


@lru_cache(None)
def vessel():
    a, x = np.meshgrid(np.linspace(0.05, pi - 0.05, 70), np.linspace(-10, 10, 151))
    r = 2.11 + 0.04 * np.sin(x * 5 + a * 2) + 0.03 * np.cos(a * 11)
    return surface(np.stack([x, r * np.cos(a), -r * np.sin(a)], 2), "cf6865")


def human(t, u, k=0):
    a = 0.54 * sin(t * 0.33)
    if k == 0:
        anatomy(muscles + bones, (0, 0.87, 0), 4.65, a)
    if k == 1:
        anatomy(
            chest + ["spine_thoracic"],
            (0, 1.32, 0),
            24,
            a,
            beat=beat(t),
            breath=sin(t * 2),
        )
    if k == 2:
        anatomy(["heart"] + vessels + bones, (0, 1.06, 0), 6.35, a, beat=beat(t))
    if k == 3:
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
                "arteries_leg_r",
                "arteries_leg_l",
            ],
            (0, 0.64, 0),
            10.8,
            a + 0.39,
        )


def level(i, j, t, u, p):
    if i == 0:
        if j == 0:
            anatomy(
                ["hand_r", "forearm_r", "arteries_arm_r"],
                (-0.26, 0.91, 0.036),
                20,
                0.4 - t * 0.17,
                0,
                0.72,
            )
        elif j == 1:
            heartshot(t, u)
        else:
            blood(t, u)
    if i == 1:
        if j <= 3:
            atomshot(t, j, u)
        elif j == 4:
            water(t, u)
        else:
            folded(t, u)
    if i == 2:
        mitochondria(t, j, u)
    if i == 3:
        tissue(t, u)
    if i == 4:
        if j == 0:
            tissue(t, u)
        elif j == 1:
            heartshot(t, u, -0.45)
        else:
            anatomy(
                heart + lungs,
                (0, 1.31, 0),
                28,
                0.45 * sin(0.26 * t),
                beat=beat(t),
                breath=sin(1.6 * t),
            )
    if i == 5:
        if j == 0:
            anatomy(
                vessels + ["heart"],
                (0, 1.26 - 0.20 * u, 0),
                13 - 0.8 * u,
                0.36 * cos(t * 0.39),
                beat=beat(t),
            )
        if j == 1:
            blood(t, u)
        if j == 2:
            human(t, u, 2)
    if i == 6:
        human(t, u, [3, 1, 0][j])


labels = [
    [
        ["Radial artery", "A pulse at the wrist"],
        ["The heart", "Structure and function"],
        ["Blood flow", "From organs to atoms"],
    ],
    [
        ["Helium-4", "2 protons (+) • 2 neutrons (0)"],
        ["Electron cloud", "2 electrons (−)   •   scale exaggerated"],
        ["Atomic number", "Count the protons"],
        ["Hydrogen", "One proton in the nucleus"],
        ["Water", "Two hydrogen atoms and one oxygen"],
        ["Myoglobin", "A folded protein in muscle"],
    ],
    [
        ["Mitochondrion", "Cutaway view"],
        ["Cristae", "Inner membrane folds"],
        ["Cardiac muscle cell", "Many mitochondria supply ATP"],
    ],
    [
        ["Cardiac tissue", "Connected muscle cells"],
        ["Contraction", "Electrical signals coordinate the cells"],
        ["Muscle tissue", "One of four primary tissue types"],
    ],
    [
        ["Heart muscle", "A tissue"],
        ["The heart", "Several tissues form an organ"],
        ["Inside the chest", "Heart and lungs"],
    ],
    [
        ["Arteries", "Carry blood away from the heart"],
        ["Gas exchange", "Oxygen moves into nearby tissues"],
        ["Circulation", "Heart, vessels and blood"],
    ],
    [
        ["Working muscle", "Energy demand rises"],
        ["Oxygen delivery", "Breathing and circulation"],
        ["The organism", "Systems work together"],
    ],
]


def setup(n, w=1920):
    global W, H, root, sc, lesson, lessonID, lab, shot
    W = w
    H = w * 9 // 16
    O.init(w, H)
    init_micro()
    lessonID = n
    root = Path(names[n])
    sc = json.loads((root / "production/cache/scenes.json").read_text())
    lesson = json.loads((root / "production/lesson.json").read_text())
    if n == 0:
        lab, shot = labels, level
    else:
        import other

        lab, shot = other.lessons[n]


@lru_cache(100)
def font(size, bold):
    return ImageFont.truetype(
        "C:/Windows/Fonts/" + ("segoeuib" if bold else "segoeui") + ".ttf",
        max(10, round(size * W / 1920)),
    )


def paint(i, j, region=None):
    a = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(a)
    s = W / 1920

    def txt(x, y, text, size, color, bold=True, width=680, anchor="lm"):
        while font(size, bold).getlength(text) > width * s:
            size -= 1
        d.text((x * s, y * s), text, font=font(size, bold), fill=color, anchor=anchor)

    if i >= len(sc):
        a.paste("#f6fafc", (0, 0, W, H))
        path = root / "app/assets/author-victor-garcia.png"
        z = int(161 * s)
        photo = Image.open(path).convert("RGB").resize((z, z))
        mask = Image.new("L", (z, z))
        ImageDraw.Draw(mask).ellipse((0, 0, z - 1, z - 1), 255)
        a.paste(photo, ((W - z) // 2, int(110 * s)), mask)
        for y, line, size in [
            (350, "Dr. Victor Garcia Martinez, MSN-FNP, RN", 59),
            (438, "Associate Professor   •   Lone Star College-North Harris", 42),
            (525, "Narration   /   Kokoro af_heart   •   US English", 32),
            (662, "Anatomy adapted from open-anatomy-3d   •   BodyParts3D © DBCLS", 33),
            (
                715,
                "Human Reference Atlas, HuBMAP   •   CC BY 4.0   /   MakeHuman   •   CC0",
                32,
            ),
            (
                769,
                "github.com/MervinR07/open-anatomy-3d   •   Rendered and recolored for BIOL 2401",
                30,
            ),
            (
                836,
                "Myoglobin   /   RCSB PDB 1MBN"
                if lessonID == 0
                else "Chapter 01   /   Introduction to Anatomy and Physiology",
                31,
            ),
        ]:
            txt(960, y, line, size, "#103957", y == 350, 1780, "mm")
    else:
        title, detail = lab[i][j]
        if region is not None:
            title, detail = region
        txt(
            96,
            112,
            "BIOL 2401    /    " + lesson["short"].upper(),
            28,
            "#075c68",
            True,
            655,
        )
        txt(96, 413, sc[i]["loc"].upper(), 31, "#a82a3c", True, 606)
        txt(89, 509, title, 87, "#063357", True, 642)
        import textwrap

        for k, line in enumerate(textwrap.wrap(detail, 36)):
            txt(96, 612 + 58 * k, line, 43, "#173c53", False, 624)
    O.overlay.write(a.tobytes())


last = None


def frame(i, j, t, u, p, fade=1):
    global last
    O.begin()
    if i < len(sc):
        shot(i, j, t, u, p)
    region = None
    if lessonID == 3 and i == 6 and j >= 1:
        region = [
            ("Right upper", "RUQ   •   most of the liver"),
            ("Left upper", "LUQ   •   most of the stomach"),
            ("Right lower", "RLQ   •   usual appendix location"),
            ("Left lower", "LLQ   •   sigmoid colon"),
        ][2 * (j - 1) + int(u > (0.56 if j == 1 else 0.58))]
    if lessonID == 3 and i == 7:
        ix = min(2, int(u * 3))
        if j in (1, 2):
            ix = ([0, 2, 1] if j == 1 else [1, 0, 2])[ix]
        region = (
            [
                "Right hypochondriac",
                "Epigastric",
                "Left hypochondriac",
                "Right lumbar",
                "Umbilical",
                "Left lumbar",
                "Right iliac",
                "Hypogastric",
                "Left iliac",
            ][3 * j + ix],
            ["Upper row", "Middle row", "Lower row"][j],
        )
    if (i, j, region) != last:
        paint(i, j, region)
        last = (i, j, region)
    return O.end(0, 0.37, fade, 0.99)


def samples(n, w=768):
    setup(n, w)
    out = Image.new(
        "RGB", (4 * 384, 216 * math.ceil(sum(len(c["lines"]) for c in sc) / 4))
    )
    k = 0
    for i, c in enumerate(sc):
        for j, (st, en, _) in enumerate(c["lines"]):
            t = (st + en) * 0.5 - c["start"]
            pic = (
                Image.frombytes(
                    "RGBA", (W, H), frame(i, j, t, 0.5, t / (c["end"] - c["start"]))
                )
                .transpose(Image.Transpose.FLIP_TOP_BOTTOM)
                .convert("RGB")
            )
            pic.save(f"stills/{n}-{i}-{j}.jpg", quality=94)
            out.paste(pic.resize((384, 216)), (k % 4 * 384, k // 4 * 216))
            k += 1
    out.save(f"check{n}.jpg", quality=94)


if __name__ == "__main__":
    samples(int(sys.argv[1]))
