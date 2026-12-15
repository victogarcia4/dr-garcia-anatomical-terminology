from studio import *
from direct import human


@lru_cache(None)
def panel():
    vs = """#version 330
 in vec3 pos;
 in vec2 uv0;
 out vec2 uv;
 void main(){uv=uv0;gl_Position=vec4(pos.x/8.,pos.y/4.5,-pos.z*.04,1.-pos.z/20.);}"""
    fs = """#version 330
 in vec2 uv;
 out vec4 result;
 uniform vec3 c;
 uniform float alpha;
 void main(){float r=max(abs(uv.x-.5),abs(uv.y-.5));
 result=vec4(c,alpha+(1.-alpha)*smoothstep(.484,.496,r));}"""
    prog = O.ctx.program(vertex_shader=vs, fragment_shader=fs)
    buf = O.ctx.buffer(reserve=80)
    return prog, buf, O.ctx.vertex_array(prog, [(buf, "3f 2f", "pos", "uv0")])


def pane(origin, x, y, c="007d8b", alpha=0.18):
    prog, b, v = panel()
    prog["c"] = tuple(col(c))
    prog["alpha"] = alpha
    arr = [
        [*list(V(origin) + ix * V(x) + iy * V(y)), ix, iy]
        for iy in [0, 1]
        for ix in [0, 1]
    ]
    b.write(V(arr, "f4").tobytes())
    O.ctx.enable(O.gl.BLEND)
    O.ctx.blend_func = O.gl.SRC_ALPHA, O.gl.ONE_MINUS_SRC_ALPHA, O.gl.ZERO, O.gl.ONE
    v.render(O.gl.TRIANGLE_STRIP)
    O.ctx.disable(O.gl.BLEND)


def section(t, u, axis):
    a = [-0.78, -0.48, 0.30][axis] + 0.14 * sin(t * 0.39)
    tilt = 0.19 if axis != 2 else 0.48 + 0.8 * ease(u)
    R = rot(a, tilt)
    center = V([0, 1.32, 0])
    s = 10.9 if axis != 2 else 22
    keys = (
        inside
        + bones
        + ["intercostals_r", "intercostals_l", "neck_muscles_l", "neck_muscles_r"]
    )
    w = [
        0.16 * (1 - ease(u * 1.42)),
        0.15 - 0.15 * ease(u),
        1.44 - 0.145 * ease(1.34 * u),
    ][axis]
    cut = [(1, 0, 0, -w), (0, 0, 1, -w), (0, 1, 0, -w)][axis]
    anatomy(keys, center, s, a, tilt, cut=cut)
    if axis == 0:
        base, dx, dy = (w, 0.995, -0.19), (0, 0, 0.38), (0, 0.67, 0)
    if axis == 1:
        base, dx, dy = (-0.265, 0.995, w), (0.53, 0, 0), (0, 0.67, 0)
    if axis == 2:
        base, dx, dy = (-0.164, w, -0.139), (0.328, 0, 0), (0, 0, 0.278)
    pane(
        [2.12, 0, 0] + R @ (V(base) - center) * s,
        R @ V(dx) * s,
        R @ V(dy) * s,
        "00879e",
        0.19,
    )


def mapbody(t, u, j, m):
    center = V([0, 1.044, 0])
    s = 16.3
    offset = V([1.99, 0, 0])
    anatomy(
        gut + renal + ["pelvis", "spine_lumbar", "spine_thoracic", "diaphragm"],
        center,
        s,
        0,
        offset=offset,
    )
    height = 0.398 / m
    width = 0.292 / m
    for row in range(m):
        for k in range(m):
            ix = min(m - 1, int(u * m))
            if m == 2:
                ix = int(u > (0.56 if j == 1 else 0.58))
            if m == 3 and j in (1, 2):
                ix = ([0, 2, 1] if j == 1 else [1, 0, 2])[ix]
            on = row == j - (m == 2) and k == ix
            x = -0.146 + width * k
            y = 1.237 - height * (row + 1)
            pane(
                offset + s * (V([x, y, 0.125]) - center),
                [width * s, 0, 0],
                [0, height * s, 0],
                "ef9317" if on else "005b72",
                0.33 if on else 0.042,
            )


@lru_cache(None)
def ring(slant):
    a, r = np.meshgrid(np.linspace(0, 2 * pi, 106), np.linspace(0, 1, 22))
    x = np.cos(a)
    z = np.sin(a)
    edge = 0.83 * x * slant
    outer = surface(
        np.stack([x * 1.49, -2.9 + r * (3.8 + edge), z * 1.49], 2), "c05546"
    )
    inner = surface(
        np.stack([x * 1.12, -2.9 + r * (3.8 + edge * 0.75), z * 1.12], 2), "7f2d3d"
    )
    cap = surface(
        np.stack(
            [
                x * (1.12 + 0.37 * r),
                0.9 + edge * (0.75 + 0.25 * r),
                z * (1.12 + 0.37 * r),
            ],
            2,
        ),
        "f3a281",
    )
    return outer, inner, cap


def tubes(t, u, j):
    for k in range(2):
        M = rot(0.4 * sin(t * 0.35), 0.54 + 0.28 * cos(0.32 * t), 0.16)
        pos = V([-0.02 + 4.38 * k, 0.53, 0])
        if j == 1 and k == 1:
            O.mesh["cut"] = (0, 0, 1, 0.0)
        for r in ring(k if j == 2 else 0):
            r.draw(pos, 1.22, M)
        O.mesh["cut"] = default


def serosa(t, u, j):
    R = rot(0.58 + 0.19 * sin(t * 0.43), 0.16, 0.14)
    T = V([2.18, 0, 0])
    for k, (r, c) in enumerate([(2.13, "ad3436"), (2.27, "eb997f"), (2.74, "559a9c")]):
        if k:
            O.mesh["cut"] = (-0.47, 0.03, 1.0, -0.26 if k == 1 else 0.02)
        orb(c, 1.0, 1.17, 0.82).draw(T, r, R)
        O.mesh["cut"] = default
    q = np.linspace(0, pi * 2, 94) + t * 0.19
    xyz = V([2.10 * np.cos(q), 2.83 * np.sin(q), 1.03 * np.cos(q) + 0.13]).T
    O.show(particles(T + xyz @ R.T, 0.068, "82c8db"))


def terminology(i, j, t, u, p):
    a = 0.35 * sin(t * 0.31)
    if i == 0:
        keys = muscles + bones
        if j == 0:
            anatomy(
                keys,
                (0, 0.9, 0),
                4.54,
                0.018,
                high={
                    n: "12898b"
                    for n in [
                        "forearm_muscles_r",
                        "hand_muscles_r",
                        "hand_r",
                        "forearm_r",
                        "upper_arm_muscles_r",
                        "deltoid_r",
                    ]
                },
            )
        if j == 1:
            anatomy(keys, (0, 0.87, 0), 4.66, 0.1 * sin(0.47 * t))
        if j == 2:
            anatomy(keys, (0, 0.87, 0), 4.63, 0, 0, -ease(u) * pi / 2)
    elif i == 1:
        if j == 0:
            anatomy(bones + inside, (0, 1.34 - 0.13 * u, 0), 8.92, a)
        if j == 1:
            anatomy(
                ["sternum", "heart", "coronary_arteries", "spine_thoracic", "aorta"],
                (0, 1.30, 0),
                25,
                1.18 + 0.4 * u,
                high={"sternum": "27a3a6"},
            )
        if j == 2:
            human(t, u, 1)
    elif i == 2:
        if j == 0:
            anatomy(
                ["hand_r", "forearm_r", "humerus_r"],
                (-0.24, 1.01, 0),
                10.8,
                a,
                0,
                0.43,
                high={"hand_r": "12898b"},
            )
        if j == 1:
            anatomy(
                [
                    "forearm_r",
                    "humerus_r",
                    "forearm_muscles_r",
                    "upper_arm_muscles_r",
                    "hand_r",
                ],
                (-0.24, 1.08, 0),
                12,
                a,
                cut=(0, 0, 1, 0.082 - 0.11 * u),
            )
        if j == 2:
            opp = "r" if u < 0.5 else "l"
            anatomy(
                bones,
                (0, 0.864, 0),
                4.67,
                0.12 * a,
                high={"hand_r": "07858b", "foot_" + opp: "07858b"},
            )
    elif i == 3:
        if j == 0:
            anatomy(
                bones,
                (0, 0.87, 0),
                4.63,
                a,
                high={
                    n: "268f99"
                    for n in bones
                    if "spine" in n
                    or n.startswith(("ribs", "sternum", "skull", "mandible"))
                },
            )
        if j == 1:
            anatomy(
                [
                    "forearm_r",
                    "humerus_r",
                    "forearm_muscles_r",
                    "upper_arm_muscles_r",
                    "hand_r",
                    "deltoid_r",
                ],
                (-0.24, 1.12, 0),
                11,
                a,
                0,
                0.41,
                high={"forearm_muscles_r": "268f99"},
            )
        if j == 2:
            anatomy(
                muscles + bones,
                (0, 0.48, 0),
                9,
                pi + a,
                high={"calf_r": "268f99", "calf_l": "268f99"},
            )
    elif i == 4:
        if j == 0:
            section(t, u, 0)
        if j == 1:
            from other import head

            head(t, u, True)
        if j == 2:
            section(t, u, 1)
    elif i == 5:
        if j == 0:
            section(t, u, 2)
        else:
            tubes(t, u, j)
    elif i == 6:
        mapbody(t, u, j, 2)
    elif i == 7:
        mapbody(t, u, j, 3)
    elif i == 8:
        if j == 0:
            anatomy(
                ["skull", "mandible"]
                + brain
                + ["spine_cervical", "spine_thoracic", "spine_lumbar", "pelvis"],
                (0, 1.32, 0),
                8.2,
                pi + a,
                cut=(0, 0, -1, -0.054),
            )
        if j == 1:
            anatomy(
                thorax + gut + ["pelvis"],
                (0, 1.121, 0),
                11.7,
                a,
                high={"diaphragm": "1f999c"},
            )
        if j == 2:
            human(t, u, 1)
    elif i == 9:
        if j < 2:
            serosa(t, u, j)
        else:
            anatomy(
                thorax + gut,
                (0, 1.29 - 0.235 * u, 0),
                16.8,
                a,
                beat=beat(t),
                breath=sin(t * 2),
            )


lab = [
    [
        ["Subject’s right", "On your left in a front view"],
        ["Anatomical position", "Stand upright, palms forward"],
        ["Same reference", "Body position can change"],
    ],
    [
        ["Superior and inferior", "Head above chest and abdomen"],
        ["Front and back", "Sternum, heart and spine"],
        ["Medial and lateral", "Heart between the lungs"],
    ],
    [
        ["Proximal and distal", "Shoulder to fingertips"],
        ["Superficial and deep", "Muscle over bone"],
        ["Comparing sides", "Ipsilateral and contralateral"],
    ],
    [
        ["Axial skeleton", "Skull, spine and thoracic cage"],
        ["Upper limb", "Arm and forearm"],
        ["Posterior leg", "Sural region highlighted"],
    ],
    [
        ["Sagittal plane", "Right and left portions"],
        ["Midsagittal", "Through the midline"],
        ["Frontal plane", "Anterior and posterior portions"],
    ],
    [
        ["Transverse plane", "Superior and inferior portions"],
        ["Cuts through a tube", "Cross section and longitudinal cut"],
        ["Oblique section", "A slanted cut produces an oval"],
    ],
    [
        ["Four quadrants", "The subject faces you"],
        ["Upper quadrants", "Right (liver)   •   left (stomach)"],
        ["Lower quadrants", "Right (appendix)   •   left (colon)"],
    ],
    [
        ["Upper row", "Hypochondriac • epigastric • hypochondriac"],
        ["Middle row", "Lumbar • umbilical • lumbar"],
        ["Lower row", "Iliac • hypogastric • iliac"],
    ],
    [
        ["Dorsal cavity", "Cranial and vertebral spaces"],
        ["Diaphragm", "Thoracic and abdominal boundary"],
        ["Mediastinum", "Central compartment of the chest"],
    ],
    [
        ["Visceral layer", "On the organ surface"],
        ["Parietal layer", "Fluid lies between the layers"],
        ["Serous membranes", "Pleura, pericardium and peritoneum"],
    ],
]
