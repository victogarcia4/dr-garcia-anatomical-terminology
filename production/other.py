from studio import *
from micro import *
from direct import human, blood, heartshot


def head(t, u, section=False):
    angle = -1.43 + 0.22 * sin(t * 0.39)
    keys = brain + (
        ["skull", "mandible", "teeth", "tongue", "spine_cervical", "pharynx"]
        if section
        else []
    )
    anatomy(
        keys,
        (0, 1.589 if section else 1.637, -0.016),
        26.5 if section else 36,
        angle,
        0.065,
        cut=(1, 0, 0, 0) if section else default,
    )


def regulation(i, j, t, u, p):
    if i == 0:
        if j == 0:
            human(t, u, 3)
        elif j == 1:
            human(t, u, 2)
        else:
            head(t, u, True)
    elif i == 1:
        if j == 0:
            tissue(t, u)
        elif j == 1:
            skin(t, u, "sensor")
        else:
            signal(t, u)
    elif i == 2:
        if j == 0:
            head(t, u, True)
        if j == 1:
            head(t, u)
        if j == 2:
            signal(t, u)
    elif i == 3:
        skin(t, u, ["sweat", "wide", "cool"][j])
    elif i == 4:
        if j == 0:
            skin(t, u, "cold")
        if j == 1:
            tissue(t, u, True)
        if j == 2:
            human(t, u, 3)
    elif i == 5:
        blood(t, p, True)
    elif i == 6:
        if j == 0:
            skin(t, u, "sweat")
        if j == 1:
            blood(t, u, True)
        if j == 2:
            human(t, u)


home = [
    [
        ["Exercise", "Active muscles release heat"],
        ["Homeostasis", "A stable internal environment"],
        ["Set point", "A reference for regulation"],
    ],
    [
        ["Stimulus", "Internal temperature rises"],
        ["Receptors", "Nerve endings detect change"],
        ["Sensory input", "A signal travels to the brain"],
    ],
    [
        ["Hypothalamus", "Deep in the brain"],
        ["Control center", "Integrates temperature signals"],
        ["Motor output", "Nerves activate effectors"],
    ],
    [
        ["Sweat glands", "Evaporation draws away heat"],
        ["Vasodilation", "Skin blood flow increases"],
        ["Cooling subsides", "Temperature approaches the target"],
    ],
    [
        ["Vasoconstriction", "Less blood reaches the skin"],
        ["Shivering", "Contractions generate heat"],
        ["Negative feedback", "The response opposes cooling"],
    ],
    [
        ["Vessel injury", "Platelet adhesion begins"],
        ["Recruitment", "Platelets release local signals"],
        ["Platelet plug", "Recruitment reinforces itself"],
    ],
    [
        ["Opposition", "Sweating counters heating"],
        ["Amplification", "Platelets attract more platelets"],
        ["Feedback", "Direction describes the response"],
    ],
]
lessons = {1: (home, regulation)}


import systems

lessons[2] = (systems.lab, systems.systems)
import terms

lessons[3] = (terms.lab, terms.terminology)
