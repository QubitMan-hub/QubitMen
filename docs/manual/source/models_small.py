"""Second half of the models: power parts, motor, screens, sensors, plugs, screws. Flat parts are drawn lying in x, y with their parts side toward +z, then placed."""

from models import *
import os

sys.path.insert(0, os.environ.get("QM_CAD", str(ROOT / "hardware/cad")))
import qubitmen as CAD

YM, HORN, CB1, CH_Y, SPK_Y, BOOST_X = CAD.YM, CAD.HORN, CAD.CB[1], CAD.CH_Y, CAD.SPK_Y, CAD.BOOST_X
SW, DOORZ = (CAD.SW_X, CAD.SW_Y), CAD.ZR + 0.1
ZB, ZI = -30.0, -27.0


def M3(ex, ey, ez):
    return np.array([ex, ey, ez], float).T  # where the own x, y, z directions of a part end up


def put(p, R=np.eye(3), d=(0, 0, 0)):
    return p.move(d, R)


def pad(x, y, z=0, r=0.9):
    return (cyl("z", x, y, r, z - 0.03, z + 0.05, 20), K["silver"])


def txt(s, x, y, z, h, c="white", **k):
    return (extr(words(s, x, y, h, **k), 0.04, "z", z), K[c])


def lead(P, c, r=0.6):
    return (tube(P, r), K[c])


def dot(p, r=0.95):
    return (ball(p, r), K["silver"])  # a solder joint


# ---- charger (TP4056 with protection), its own axes: USB up, parts side to the viewer
CH = dict([("OUT-", (-7.0, -12.6)), ("B-", (-3.9, -12.6)), ("B+", (3.9, -12.6)), ("OUT+", (7.0, -12.6))])


def charger(res3k=True):
    q = (
        [(extr(rect(-8.7, -14.25, 8.7, 14.25), 1.6, "z", 0), K["blue"])]
        + [pad(x, y, 1.6, 1.15) for x, y in CH.values()]
        + [
            txt(n, x * (0.94 if abs(x) > 5 else 0.72), -10.6 if abs(x) > 5 else -9.3, 1.6, 0.95)
            for n, (x, y) in CH.items()
        ]
    )
    q += [(ax(extr(affinity.translate(rect(-2.9, -1.1, 2.9, 1.1).buffer(0.5), 0, 0), 7.4, "z", 0), "z"), K["silver"])]
    m = q[-1][0]
    m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, (1, 0, 0)))
    m.apply_translation((0, 8.2, 3.2))
    q += [
        (bx(-2.6, 2.6, 15.55, 15.65, 2.4, 4.0), K["black"]),
        (bx(-2.0, 2.0, -1.5, 3.5, 1.6, 3.2), K["black"]),
        (bx(-1.6, 1.6, -7.4, -5.2, 1.6, 2.6), K["black"]),
        (bx(3.2, 6.0, -7.6, -4.8, 1.6, 2.6), K["black"]),
        (bx(6.0, 7.2, 5.2, 7.0, 1.6, 2.2), K["red"]),
        (bx(6.0, 7.2, 2.2, 4.0, 1.6, 2.2), K["blue"]),
        (bx(3.6, 5.2, 1.0, 3.6, 1.6, 2.6), K["brown"]),
    ]
    x, y = -4.6, 0.6  # the resistor next to the chip that sets the charging speed
    q += [
        (bx(x - 0.85, x + 0.85, y + 1.1, y + 1.9, 1.6, 1.75), K["silver"]),
        (bx(x - 0.85, x + 0.85, y - 1.9, y - 1.1, 1.6, 1.75), K["silver"]),
    ]
    if not res3k:
        q += [
            (bx(x - 0.75, x + 0.75, y - 1.5, y + 1.5, 1.75, 2.3), K["black"]),
            (extr(words("122", x, y, 0.8, turn=90), 0.04, "z", 2.3), K["white"]),
        ]
    else:
        q += [(m, c) for m, c in RES((x, y + 1.5, 1.75), (x - 0.0, y - 1.5, 1.75))]
    return Part(q, "charger")


def RES(a, b):  # a small wired 3.0 k resistor soldered on two flat pads, standing beside the chip
    a, b = np.array(a), np.array(b)
    m = (a + b) / 2 + (-1.1, 0, 1.5)
    P = [
        (tube([a, a + (-0.4, 0.6, 0.8), m + (0, 2.4, 0), m + (0, 1.5, 0)], 0.25), K["silver"]),
        (tube([b, b + (-0.4, -0.6, 0.8), m - (0, 2.4, 0), m - (0, 1.5, 0)], 0.25), K["silver"]),
        dot(a, 0.55),
        dot(b, 0.55),
        (tube([m - (0, 1.7, 0), m + (0, 1.7, 0)], 0.85, 20, False), K["beige"]),
    ]
    for t, c in ((-1.1, "orange"), (-0.45, "black"), (0.2, "red"), (1.0, "gold")):
        P.append((tube([m + (0, -t - 0.17, 0), m + (0, -t + 0.17, 0)], 0.89, 20, False), K[c]))
    return P


CH_R, CH_D = M3((0, -1, 0), (0, 0, -1), (1, 0, 0)), (CB1 + 0.2, CH_Y, -12.7)


def ch_at(n, up=1.8):
    x, y = CH[n]
    return CH_R @ np.array((x, y, up)) + CH_D  # a charger pad in the rack


# ---- booster (MT3608), its own axes: OUT end left
BO = {"VOUT+": (-16.4, 5.9), "VOUT-": (-16.4, -5.9), "VIN+": (16.4, 5.9), "VIN-": (16.4, -5.9)}


def booster(turn=0):
    q = [(extr(rect(-18.5, -8.5, 18.5, 8.5), 1.6, "z", 0), K["navy"])] + [pad(x, y, 1.6, 1.2) for x, y in BO.values()]
    q += [txt(n, x + (2.0 if x < 0 else -2.0), y, 1.6, 1.25, a="l" if x < 0 else "r") for n, (x, y) in BO.items()]
    coil = Point(0, 0).buffer(3.6, quad_segs=16)
    q += [
        (extr(coil, 4.0, "z", 1.6), K["dark"]),
        (cyl("z", 0, 0, 1.7, 5.6, 5.8), K["black"]),
        (bx(4.6, 7.0, -1.5, 1.5, 1.6, 2.8), K["black"]),
        (bx(7.8, 9.6, -3.4, 3.4, 1.6, 3.0), K["brown"]),
        (bx(-6.4, -4.4, 1.0, 5.0, 1.6, 3.4), K["black"]),
        (bx(-8.6, -7.0, 0.5, 5.5, 1.6, 3.0), K["brown"]),
    ]
    q += [
        (bx(-11.0, -4.2, -7.9, -3.0, 1.6, 7.0), (40, 110, 200)),
        (cyl("z", -9.4, -5.5, 1.15, 7.0, 7.9, 24), K["gold"]),
    ]
    s = affinity.rotate(rect(-9.4 - 1.0, -5.5 - 0.18, -9.4 + 1.0, -5.5 + 0.18), turn, origin=(-9.4, -5.5))
    q.append((extr(s, 0.05, "z", 7.9), K["black"]))
    return Part(q, "booster")


BO_R, BO_D = M3((0, -1, 0), (1, 0, 0), (0, 0, 1)), (BOOST_X, 33.9, DOORZ + 1.8 + 1.0)


def bo_at(n, up=1.8):
    x, y = BO[n]
    return BO_R @ np.array((x, y, up)) + BO_D


def foam():
    return Part([(bx(-15, 15, -6.5, 6.5, -1.0, 0), K["light"])], "foam")


# ---- switch, speaker (already in their final place)
TAB = [(SW[0] + 0.0, SW[1], ZB + 14.0), (SW[0] + 5.0, SW[1], ZB + 14.0)]


def switch(on=False):
    x, y = SW
    q = [
        (extr(rect(x - 7.5, y - 5.25, x + 7.5, y + 5.25), 1.5, "z", ZB - 1.5), K["black"]),
        (bx(x - 6.6, x + 6.6, y - 4.5, y + 4.5, ZB, ZB + 8.7), K["black"]),
    ] + [(bx(x + s * 6.6, x + s * 7.2, y - 2, y + 2, ZB + 2.1, ZB + 4.3), K["dark"]) for s in (-1, 1)]
    P = Polygon([(-5.3, 0), (5.3, 0), (5.3, 2.4 if not on else 0.5), (0, 0.9), (-5.3, 0.5 if not on else 2.4)])
    m = extr(P, 6.4, "z", -3.2)
    v = m.vertices.copy()
    m.vertices = np.stack([x + v[:, 0], y + v[:, 2], ZB - 1.5 - v[:, 1]], 1)
    m.fix_normals()
    q.append((m, K["dark"]))
    q += [(bx(t[0] - 0.2, t[0] + 0.2, y - 1.85, y + 1.85, ZB + 8.7, ZB + 15), K["copper"]) for t in TAB]
    return Part(q, "switch")


def speaker():
    z = ZI + 0.05
    q = [
        (cyl("z", 0, SPK_Y, 5, z, z + 2.9), K["silver"]),
        (cyl("z", 0, SPK_Y, 4.2, z + 2.9, z + 3.3), K["black"]),
        (cyl("z", 0, SPK_Y, 4.0, z - 0.05, z), K["dark"]),
    ]
    return Part(
        q
        + [
            pad(-2.2, SPK_Y, z + 3.3),
            pad(2.2, SPK_Y, z + 3.3),
            txt("+", -2.2, SPK_Y + 2.0, z + 3.3, 1.2),
            txt("-", 2.2, SPK_Y + 2.0, z + 3.3, 1.2),
        ],
        "speaker",
    )


SPKP = [(-2.2, SPK_Y, ZI + 3.6), (2.2, SPK_Y, ZI + 3.6)]


# ---- motor and its arm, final place (shaft down)
def servo(cable=None):
    q = [(bx(-16.6, 5.9, YM, YM + 22.7, -6.1, 6.1), K["blue"])]
    ear = rect(-21.5, -6.1, 10.7, 6.1).difference(union_all([Point(x, 0).buffer(1.1) for x in (-19.2, 8.4)]))
    q.append((extr(ear, 2.5, "y", YM + 4.3), K["blue"]))
    q += [
        (cyl("y", 0, 0, 5.9, YM - 4, YM), K["blue"]),
        (cyl("y", -6.3, 0, 2.5, YM - 4, YM), K["blue"]),
        (cyl("y", 0, 0, 2.4, YM - 7.2, YM - 4), K["white"]),
        (bx(-16.7, -16.6, YM + 8, YM + 20, -4.5, 4.5), K["light"]),
    ]
    if cable is not None:
        for o, c in ((-1.3, "brown"), (0, "red"), (1.3, "orange")):
            q.append(
                lead(
                    [
                        (
                            (p[0], p[1], p[2] + o)
                            if len(p) == 3
                            else (p[0], p[1] + (o if p[3] == "y" else 0), p[2] + (o if p[3] == "z" else 0))
                        )
                        for p in cable
                    ],
                    c,
                    0.62,
                )
            )
    return Part(q, "servo")


def arm():
    y = YM - HORN
    P = (
        Polygon([(-16, -2), (0, -2.9), (16, -2), (16, 2), (0, 2.9), (-16, 2)])
        .buffer(-0.8)
        .buffer(0.8, quad_segs=8)
        .difference(
            union_all(
                [Point(s * x, 0).buffer(0.5) for x in (6, 8, 10, 12, 14) for s in (-1, 1)] + [Point(0, 0).buffer(1.1)]
            )
        )
    )
    return Part([(extr(P, 2.0, "y", y), K["white"]), (cyl("y", 0, 0, 3.4, y + 2, YM - 4.4), K["white"])], "arm")


# ---- battery in its drawer
def battery(wires=None):
    b = extr(rect(-23.2, -26, 17.4, 4.5).buffer(-1).buffer(1), 5.6, "y", 36.7)
    q = [
        (b, K["silver"]),
        (bx(17.4, 19.8, 36.9, 42.0, -25.5, 4.0), K["yellow"]),
        (
            extr(affinity.scale(words("3.7V 600mAh", -3, -10.7, 3.2), 1, -1, origin=(-3, -10.7)), 0.05, "y", 42.3),
            K["dark"],
        ),
    ]
    for w, c in wires or []:
        q.append(lead(w, c, 0.65))
    return Part(q, "battery")


BATP = {"red": (19.7, 40.6, 1.0), "black": (19.7, 38.6, 1.0)}


def sm(
    kind, wires=None, live=False
):  # JST-SM plug along x; "a": the one with the hidden metal, "b": the one with the open pins
    if kind == "a":
        q = [(bx(0, 14, -3.0, 3.0, -4.2, 4.2), K["white"]), (bx(3, 11, 3.0, 3.9, -1.3, 1.3), K["white"])] + [
            (bx(-0.05, 0.1, -1.0, 1.0, z - 1.0, z + 1.0), K["black"]) for z in (-2.0, 2.0)
        ]
        e = 14
    else:
        q = [
            (extr(rect(-4.6, -3.5, 4.6, 3.5).difference(rect(-3.7, -2.6, 3.7, 2.6)), 11, "z", 0), K["white"]),
            (extr(rect(-4.6, -3.5, 4.6, 3.5), 5, "z", -5), K["white"]),
        ] + [(bx(z - 0.35, z + 0.35, -0.35, 0.35, 0, 8), K["gold"]) for z in (-2.0, 2.0)]
        q = [
            ((m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (0, 1, 0))), m)[1], c)
            for m, c in q
        ]
        e = -5
    for z, c, w in zip((-2.0, 2.0), ("red", "black") if kind == "a" else ("black", "red"), wires or [None] * 2):
        z = {"red": 2.0, "black": -2.0}[c]
        q.append(lead([(e, 0, z), (e + (4 if kind == "a" else -4), 0, z)] + (list(w) if w else []), c, 0.65))
    return Part(q, "sm_" + kind)


# ---- face parts, own axes: seen from the front (glass or feeling side toward +z)
def screen(kind, names=("GND", "VCC", "SCL", "SDA")):  # own zero: middle of the board, front of the board at z = 0
    pw, ph, pt, gw, gh, gt, lw, lh, off = {
        "1.3": (35.4, 33.5, 1.2, 34.5, 23.0, 1.5, 29.42, 14.70, 2.05),
        "0.96": (27.3, 27.8, 1.2, 26.7, 19.3, 1.5, 21.74, 10.86, 2.10),
    }[kind]
    b = rect(-pw / 2, -ph / 2, pw / 2, ph / 2).difference(
        union_all([Point(sx * (pw / 2 - 2), sy * (ph / 2 - 2)).buffer(1.1) for sx in (-1, 1) for sy in (-1, 1)])
    )
    xs = [-3.81 + 2.54 * i for i in range(4)]
    y = ph / 2 - 1.6
    q = [
        (extr(b, pt, "z", -pt), K["navy"]),
        (bx(-gw / 2, gw / 2, -gh / 2, gh / 2, 0, gt), K["black"]),
        (bx(-lw / 2, lw / 2, off - lh / 2, off + lh / 2, gt, gt + 0.03), (24, 26, 34)),
    ]
    q += (
        [pad(x, y, 0, 0.85) for x in xs]
        + [(cyl("z", x, y, 0.85, -pt - 0.05, -pt + 0.03, 20), K["silver"]) for x in xs]
        + [
            (extr(words(n, x, y - 2.1, 0.70, mirror=True), 0.04, "z", -pt - 0.04), K["white"])
            for n, x in zip(names, xs)
        ]
    )
    q += [
        (bx(-pw / 2 + 4, -pw / 2 + 9, -6, -1, -pt - 1.2, -pt), K["black"]),
        (bx(3, 7, -9, -7.5, -pt - 0.8, -pt), K["brown"]),
        (bx(-3, 1, -9, -7.5, -pt - 0.8, -pt), K["brown"]),
        (bx(6, 8, -4, 0, -pt - 0.8, -pt), K["dark"]),
    ]
    return Part(q, "screen")


def scr_pin(kind, i):
    ph = {"1.3": 33.5, "0.96": 27.8}[kind]
    return (-3.81 + 2.54 * i, ph / 2 - 1.6, -1.6)


TP = {"GND": (-2.54, -4.2), "I/O": (0, -4.2), "VCC": (2.54, -4.2)}  # seen from the PARTS side


def touchpad():  # own axes: finger side at -z, parts side toward +z, holes at the bottom
    q = [
        (
            extr(
                rect(-7.5, -5.5, 7.5, 5.5).difference(union_all([Point(x, y).buffer(0.45) for x, y in TP.values()])),
                1.2,
                "z",
                0,
            ),
            K["red"],
        ),
        (extr(Point(0, 1.2).buffer(3.6).difference(Point(0, 1.2).buffer(3.1)), 0.04, "z", -0.04), K["white"]),
        (extr(words("TOUCH", 0, 1.2, 1.2, mirror=True), 0.04, "z", -0.04), K["white"]),
    ]
    q += [
        (bx(-1.5, 1.5, 0.8, 2.4, 1.2, 2.3), K["black"]),
        (bx(4, 5.6, 0.5, 1.3, 1.2, 1.7), K["brown"]),
        (bx(-5.6, -4, 0.5, 1.3, 1.2, 1.7), K["brown"]),
    ]
    q += [
        (extr(Point(x, y).buffer(0.85).difference(Point(x, y).buffer(0.45)), 0.04, "z", 1.2), K["silver"])
        for x, y in TP.values()
    ] + [txt(n, x, -2.5, 1.2, 0.74) for n, (x, y) in TP.items()]
    return Part(q, "touch")


LEDP = {"5V": (-2.2, -2.6), "DIN": (0, -2.6), "GND": (2.2, -2.6)}


def ledboard():  # own axes: light toward +z, round, 9.4 mm; joints on the back
    q = [
        (cyl("z", 0, 0, 4.7, -1.2, 0), K["white"]),
        (bx(-2.5, 2.5, -2.5, 2.5, 0, 1.6), K["white"]),
        (cyl("z", 0, 0, 1.9, 1.6, 1.65), K["yellow"]),
    ]
    q += [(cyl("z", x, y, 0.8, -1.25, -1.17, 16), K["gold"]) for x, y in LEDP.values()] + [
        (extr(words(n, x * 1.0, y + 1.6, 0.56, mirror=True), 0.04, "z", -1.24), K["dark"]) for n, (x, y) in LEDP.items()
    ]
    return Part(q, "light")


def hall(legs=9.0):  # own axes: PRINTED side toward +z, legs down: VCC GND OUT from left
    f = Polygon([(-2.05, -0.8), (2.05, -0.8), (1.2, 0.75), (-1.2, 0.75)])
    m = extr(f, 3.0, "z", 0)
    v = m.vertices.copy()
    m.vertices = np.stack([v[:, 0], v[:, 2], v[:, 1]], 1)
    m.fix_normals()
    return Part(
        [(m, K["black"]), (extr(words("49E", 0, 1.5, 1.0), 0.03, "z", 0.75), K["light"])]
        + [(bx(x - 0.2, x + 0.2, -legs, 0, -0.2, 0.2), K["silver"]) for x in (-1.27, 0, 1.27)],
        "hall",
    )


def magnet(pen=1):
    return Part(
        [(cyl("z", 0, 0, 4, -1.5, 1.5), K["silver"]), (cyl("z", 0, 0, 1.0, pen * 1.5, pen * 1.56), K["red"])], "magnet"
    )


def screw(L=8, head=2.0, r=0.95, slot=True):  # own axes: tip toward -z, head at z = 0 .. 1.5
    q = [(trimesh.creation.cylinder(r * 0.8, L - 0.8, sections=20), K["silver"])]
    q[0][0].apply_translation((0, 0, -(L - 0.8) / 2))
    c = trimesh.creation.cone(r * 0.8, 1.0, sections=20)
    c.apply_scale((1, 1, -1))
    c.invert()
    c.apply_translation((0, 0, -(L - 0.8)))
    q.append((c, K["silver"]))
    a = np.linspace(0, 2 * np.pi * (L - 1.4) / 0.9, int(20 * (L - 1.4) / 0.9))
    q.append(
        (
            tube(np.stack([r * 0.8 * np.cos(a), r * 0.8 * np.sin(a), -a / (2 * np.pi) * 0.9 - 0.3], 1), 0.22, 5, False),
            K["grey"],
        )
    )
    h = trimesh.creation.cylinder(head, 1.3, sections=32)
    h.apply_translation((0, 0, 0.65))
    q.append((h, K["silver"]))
    if slot:
        q += [
            (bx(-1.2, 1.2, -0.25, 0.25, 1.28, 1.34), K["black"]),
            (bx(-0.25, 0.25, -1.2, 1.2, 1.28, 1.34), K["black"]),
        ]
    return Part(q, "screw", lines=False)


def dupont(
    kind, col=("brown", "red", "orange")
):  # own axes: three-way plug along +x (open end at x = 0), wires at the other end
    q = [(bx(-14, 0, -1.3, 1.3, -3.85, 3.85), K["black"])]
    q += [
        (
            (bx(0, 6.0, -0.32, 0.32, z - 0.32, z + 0.32), K["gold"])
            if kind == "pins"
            else (bx(-0.05, 0.05, -0.5, 0.5, z - 0.5, z + 0.5), K["dark"])
        )
        for z in (-2.54, 0, 2.54)
    ]
    q += [lead([(-14, 0, z), (-20, 0, z)], c, 0.65) for z, c in zip((2.54, 0, -2.54), col)]
    return Part(q, "dupont_" + kind)


def felt():
    return Part([(cyl("y", 0, 0, 5, 0, 1.2), K["dark"])], "felt")


def merge(ps, name):
    p = Part.__new__(Part)
    p.name = name
    p.lines = True
    p.v = np.concatenate([q.v for q in ps])
    p.n = np.concatenate([q.n for q in ps])
    p.c = np.concatenate([q.c for q in ps])
    k = 0
    out = []
    [out.append((q.k + 7 * i) % 240) for i, q in enumerate(ps)]
    p.k = np.concatenate(out)
    return p
