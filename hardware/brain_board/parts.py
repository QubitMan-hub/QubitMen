"""The brain board: every part, where it sits and what each leg is called.
x = right, z = toward the front edge, in mm, seen from above (the same numbers as in ../cad/qubitmen.py)."""

BOARD = (-22.0, 22.0, -25.5, 7.5)  # left, right, back, front edge
NETS = {}  # filled below: net -> [(part, leg)]
R_X = [-19.1 + 2.85 * k for k in range(7)]
RB, RF = -20.6, -12.98


def res(k, top, bottom):
    return [("a", R_X[k], RB, top), ("b", R_X[k], RF, bottom)]


BX = [-15.24 + 2.54 * k for k in range(8)]
BB, BF = -22.96, -7.72
FX = [2.54 + 2.54 * k for k in range(5)]
FO, FE = 3.87, 1.33  # front plug: odd row (notch side, front) and even row
RIBBON = ["3V3", "SCL", "SDA", "HEAD", "BELLY", "LIGHT+", "DIN", "MAG_R", "MAG_L", "GND"]  # wire 1 (striped) to wire 10
# name: (kind, printed value, legs [(leg, x, z, net)])
P = {
    "BRAIN": (
        "socket",
        "",
        [
            (n, BX[k], BB, t)
            for k, (n, t) in enumerate(
                [
                    ("5V", "B5V"),
                    ("G", "GND"),
                    ("3.3", "3V3"),
                    ("4", "HEAD"),
                    ("3", "MAG_R"),
                    ("2", None),
                    ("1", "MAG_L"),
                    ("0", "BAT_HALF"),
                ]
            )
        ]
        + [
            (n, BX[k], BF, t)
            for k, (n, t) in enumerate(
                [
                    ("5", "BELLY"),
                    ("6", "SDA"),
                    ("7", "SCL"),
                    ("8", None),
                    ("9", None),
                    ("10", "SPK_D"),
                    ("20", "MOT_D"),
                    ("21", "DIN_D"),
                ]
            )
        ],
    ),
    "FRONT": ("idc", "", [(str(w + 1), FX[w // 2], FO if w % 2 == 0 else FE, RIBBON[w]) for w in range(10)]),
    "POWER": ("xh3", "", [("BAT", -17.0, -2.6, "BAT"), ("GND", -17.0, -0.1, "GND"), ("5V", -17.0, 2.4, "5V")]),
    "SPEAKER": ("xh2", "", [("+", -8.4, -2.6, "SPK+"), ("-", -8.4, -0.1, "SPK-")]),
    "MOTOR": ("wires", "", [("S", -10.6, 5.4, "MOT"), ("5V", -8.06, 5.4, "5V"), ("G", -5.52, 5.4, "GND")]),
    # seven small resistors in one row
    "R1": ("r", "10k", res(0, "GND", "MOT")),
    "R2": ("r", "470", res(1, "MOT_D", "MOT")),
    "R3": ("r", "100k", res(2, "BAT", "BAT_HALF")),
    "R4": ("r", "100k", res(3, "GND", "BAT_HALF")),
    "R5": ("r", "1k", res(4, "BASE", "SPK_D")),
    "R6": ("r", "10k", res(5, "GND", "BASE")),
    "R7": ("r", "330", res(6, "DIN", "DIN_D")),
    "R8": ("rbig", "47", [("a", 6.9, -13.3, "SPK+"), ("b", 19.6, -13.3, "5V")]),
    "D1": ("do41", "1N5819", [("+", 18.36, -9.7, "5V"), ("stripe", 8.2, -9.7, "B5V")]),
    "D2": (
        "do35",
        "4148",
        [("+", 17.12, -6.8, "B5V"), ("stripe", 9.5, -6.8, "LIGHT+")],
    ),  # all three stripes point left
    "D3": ("do35", "4148", [("+", 17.12, -4.0, "SPK-"), ("stripe", 9.5, -4.0, "SPK+")]),
    "C1": ("can", "470uF", [("+", 13.4, -20.0, "5V"), ("stripe", 16.9, -20.0, "GND")]),
    "C2": ("cap", "106", [("a", 0.3, -19.5, "B5V"), ("b", 5.38, -19.5, "GND")]),
    "C3": ("cap", "106", [("a", 0.3, -15.1, "3V3"), ("b", 5.38, -15.1, "GND")]),
    "C4": ("cap", "104", [("a", 0.3, -10.9, "BAT_HALF"), ("b", 5.38, -10.9, "GND")]),
    "C5": ("cap", "104", [("a", -11.4, -10.6, "MAG_R"), ("b", -16.48, -10.6, "GND")]),
    "C6": ("cap", "104", [("a", -3.0, -10.6, "MAG_L"), ("b", -8.08, -10.6, "GND")]),
    "Q1": ("to92", "S8050", [("E", 8.5, -22.5, "GND"), ("B", 8.5, -19.96, "BASE"), ("C", 8.5, -17.42, "SPK-")]),
}
for n, (_, _, legs) in P.items():
    for l, x, z, net in legs:
        if net:
            NETS.setdefault(net, []).append((n, l))
POWER = {
    "5V": 1.2,
    "BAT": 0.6,
    "B5V": 0.8,
    "SPK+": 0.6,
    "SPK-": 0.6,
    "LIGHT+": 0.5,
    "3V3": 0.6,
    "GND": 0.5,
}  # wider lines
PADS = 1.6  # copper around a normal 1.0 mm hole
DRILL = {"do41": 1.1, "wires": 1.1}
PAD = {"do41": 2.0, "wires": 1.9, "rbig": 1.9, "can": 1.8}


def body(n):  # the room each part takes, seen from above (largest version sold)
    from shapely.geometry import box, Point
    from shapely import union_all

    k, v, L = P[n]
    xs = [l[1] for l in L]
    zs = [l[2] for l in L]
    cx, cz = (min(xs) + max(xs)) / 2, (min(zs) + max(zs)) / 2
    r = lambda a, b, c=None, d=None: box(cx - a, cz - b, cx + (a if c is None else c), cz + (b if d is None else d))
    if k == "socket":
        return union_all([box(xs[0] - 1.3, z - 1.27, xs[7] + 1.3, z + 1.27) for z in (BB, BF)])
    if k == "can":
        return Point(cx, cz).buffer(4.25)
    return dict(
        r=r(1.3, 3.4),
        rbig=r(4.75, 1.8),
        do41=r(2.6, 1.35),
        do35=r(2.5, 1.15),
        cap=r(3.0, 2.0) if v == "106" else r(3.25, 1.5),
        to92=r(1.6, 2.4, 2.3),
        xh3=r(2.35, 4.95, 3.4),
        xh2=r(2.35, 3.7, 3.4),
        idc=r(10.2, 4.45),
        wires=r(3.5, 0.95),
    )[k]
