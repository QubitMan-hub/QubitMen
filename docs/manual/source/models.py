"""Detailed, coloured models of everything that is bought, in the place where it ends up (same numbers as hardware/cad/qubitmen.py)."""

import sys, math, pathlib, json, functools, numpy as np, trimesh, shapely
from shapely.geometry import Polygon, Point, box as rect
from shapely import affinity, union_all
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

ROOT = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "hardware/brain_board"))
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import parts as PCB
from draw import Part, rot

# colours
K = dict(
    wood=(214, 170, 110),
    black=(38, 38, 42),
    dark=(66, 68, 74),
    grey=(150, 154, 160),
    light=(205, 208, 212),
    silver=(196, 200, 206),
    white=(244, 244, 240),
    gold=(222, 178, 74),
    copper=(206, 128, 66),
    red=(214, 40, 40),
    blue=(38, 92, 190),
    navy=(30, 52, 110),
    green=(24, 120, 78),
    yellow=(246, 200, 44),
    orange=(240, 122, 32),
    brown=(120, 74, 44),
    beige=(226, 202, 158),
    teal=(24, 140, 160),
    purple=(130, 70, 160),
    cyan=(88, 214, 240),
    ally=(240, 239, 233),
    bo=(92, 112, 140),
    eve=(244, 116, 36),
    print=(58, 60, 66),
)
Y = 49.5  # top of the brain board


# ---- shapes
def bx(x0, x1, y0, y1, z0, z1):
    m = trimesh.creation.box((abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)))
    m.apply_translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
    return m


def ax(m, a):
    return (
        m
        if a == "z"
        else (
            (m.apply_transform(trimesh.transformations.rotation_matrix(math.pi / 2, (0, 1, 0))), m)[1]
            if a == "x"
            else (m.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, (1, 0, 0))), m)[1]
        )
    )


def cyl(a, u, v, r, a0, a1, n=48):  # a: axis; (u, v): the two other coordinates in x, y, z order
    m = ax(trimesh.creation.cylinder(r, abs(a1 - a0), sections=n), a)
    q = (a0 + a1) / 2
    m.apply_translation((q, u, v) if a == "x" else (u, q, v) if a == "y" else (u, v, q))
    return m


def ball(p, r):
    m = trimesh.creation.icosphere(3, r)
    m.apply_translation(p)
    return m


def extr(
    poly, h, plane="z", at=0.0
):  # flat shape made h thick. plane z: shape in x, y; plane y: shape in x, z (seen from above); plane x: shape in z, y (seen from the right)
    V, F, n = [], [], 0
    for g in (poly.geoms if hasattr(poly, "geoms") else [poly]):
        if g.is_empty or g.area < 1e-6:
            continue
        g = shapely.set_precision(g, 1e-4)
        T = shapely.constrained_delaunay_triangles(g)
        for t in T.geoms:
            c = np.array(t.exterior.coords)[:3]
            c = c if Polygon(c).exterior.is_ccw else c[::-1]
            V += [[*p, h] for p in c] + [[*p, 0] for p in c[::-1]]
            F += [[n, n + 1, n + 2], [n + 3, n + 4, n + 5]]
            n += 6
        for r in [g.exterior, *g.interiors]:
            c = np.array(r.coords)
            c = c if (r.is_ccw == (r is g.exterior)) else c[::-1]
            for p, q in zip(c, c[1:]):
                V += [[*p, 0], [*q, 0], [*q, h], [*p, h]]
                F += [[n, n + 1, n + 2], [n, n + 2, n + 3]]
                n += 4
    m = trimesh.Trimesh(np.array(V, float), F, process=False)
    m.merge_vertices()
    v = m.vertices
    if plane == "z":
        m.vertices = v + (0, 0, at)
    elif plane == "y":
        m.vertices = np.stack([v[:, 0], v[:, 2] + at, v[:, 1]], 1)
        m.invert()
    else:
        m.vertices = np.stack([v[:, 2] + at, v[:, 1], v[:, 0]], 1)
        m.invert()
    return m


FP = FontProperties(family="DejaVu Sans", weight="bold")


@functools.lru_cache(None)
def glyphs(s):
    P = [Polygon(q) for q in TextPath((0, 0), s, size=10, prop=FP).to_polygons() if len(q) > 3]
    g = Polygon()
    for q in sorted(P, key=lambda q: -q.area):
        g = g.symmetric_difference(q.buffer(0))
    return g


def words(s, x, y, h, a="c", turn=0, mirror=False):  # flat text, h = height of a capital letter
    g = glyphs(s)
    k = h / 7.29
    a0, _, a1, _ = g.bounds
    g = affinity.translate(g, -(a0 + a1) / 2 if a == "c" else -a0 if a == "l" else -a1, -3.645)
    g = affinity.scale(g, -k if mirror else k, k, origin=(0, 0))
    return affinity.translate(affinity.rotate(g, turn, origin=(0, 0)), x, y)


def curve(P, n=14):  # smooth line through points
    P = np.array(P, float)
    Q = np.vstack([2 * P[0] - P[1], P, 2 * P[-1] - P[-2]])
    out = []
    for i in range(1, len(Q) - 2):
        a, b, c, d = Q[i - 1 : i + 3]
        L = max(3, int(n * min(1, np.linalg.norm(c - b) / 6)))
        for t in np.linspace(0, 1, L, endpoint=False):
            out.append(
                0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t**3)
            )
    return np.array(out + [P[-1]])


def tube(P, r=0.55, n=10, smooth=True):
    P = curve(P) if smooth and len(P) > 2 else np.array(P, float)
    keep = [0] + [i for i in range(1, len(P)) if np.linalg.norm(P[i] - P[i - 1]) > 1e-4]
    P = P[keep]
    T = np.gradient(P, axis=0)
    T /= np.linalg.norm(T, axis=1, keepdims=True)
    u = np.cross(T[0], (0, 1, 0) if abs(T[0][1]) < 0.9 else (1, 0, 0))
    u /= np.linalg.norm(u)
    V = []
    a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for p, t in zip(P, T):
        u = u - t * (u @ t)
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        V.append(p + r * (np.cos(a)[:, None] * u + np.sin(a)[:, None] * w))
    V = np.concatenate(V)
    F = []
    m = len(P)
    for i in range(m - 1):
        for j in range(n):
            a0, a1, b0, b1 = i * n + j, i * n + (j + 1) % n, (i + 1) * n + j, (i + 1) * n + (j + 1) % n
            F += [[a0, a1, b1], [a0, b1, b0]]
    c0, c1 = len(V), len(V) + 1
    V = np.vstack([V, P[0], P[-1]])
    F += [[c0, (j + 1) % n, j] for j in range(n)] + [[c1, (m - 1) * n + j, (m - 1) * n + (j + 1) % n] for j in range(n)]
    t = trimesh.Trimesh(V, F, process=False)
    if t.volume < 0:
        t.invert()
    return t


def stl(bot, name, col):
    import glob, os

    f = glob.glob(f"{os.environ.get('QM_ASM', ROOT/'build/asm')}/{bot}__*__{name}.stl")[0]
    m = trimesh.load(f)
    m.merge_vertices()
    return Part([(m, K[col] if isinstance(col, str) else col)], name)


# ---- brain board and its small parts; every one is drawn in its final place
@functools.lru_cache(None)
def pcb():
    d = json.load(open(ROOT / "hardware/brain_board/board_drawing.json"))
    x0, x1, z0, z1 = PCB.BOARD
    holes = union_all([Point(p[2], p[3]).buffer(p[6] / 2, quad_segs=5) for p in d["pads"] if p[0] != "link"])
    b = rect(x0, z0, x1, z1).buffer(-1).buffer(1, quad_segs=6).difference(holes)
    rings = union_all(
        [Point(p[2], p[3]).buffer(p[5] / 2, quad_segs=6) for p in d["pads"] if p[0] != "link"]
    ).difference(holes)
    silk = union_all([Polygon(r[0], r[1:]).buffer(0) for r in d["silk"]])
    return Part(
        [
            (extr(b, 1.6, "y", Y - 1.6), K["green"]),
            (extr(rings, 0.04, "y", Y), K["gold"]),
            (extr(rings, 0.04, "y", Y - 1.64), K["gold"]),
            (extr(silk, 0.03, "y", Y), K["white"]),
        ],
        "board",
        lines=False,
    )


def blob(x, z, r=0.95):
    m = trimesh.creation.cone(r, 1.5, sections=18)
    m = ax(m, "y")
    m.apply_scale((1, -1, 1))
    m.invert()
    m.apply_translation((x, Y - 1.6, z))
    return (m, K["silver"])  # solder under the board


BANDS = {
    "10k": "brown black orange",
    "470": "yellow purple brown",
    "100k": "brown black yellow",
    "1k": "brown black red",
    "330": "orange orange brown",
    "47": "yellow purple black",
    "3k": "orange black red",
}


def res(
    a, b, code, r=1.15, L=6.3, lift=0.0, body="beige"
):  # lying resistor between two holes, with its real colour rings
    a, b = np.array(a, float), np.array(b, float)
    d = (b - a) / np.linalg.norm(b - a)
    m = (a + b) / 2 + (0, r + 0.1 + lift, 0)
    up = np.array((0, 1, 0))
    y = m[1]
    P = [
        (
            tube([a - (0, 2.6, 0), a + (0, y - a[1] - 0.5, 0), a + (0, y - a[1], 0) + d * 0.6, m - d * L / 2], 0.3),
            K["silver"],
        ),
        (
            tube([b - (0, 2.6, 0), b + (0, y - b[1] - 0.5, 0), b + (0, y - b[1], 0) - d * 0.6, m + d * L / 2], 0.3),
            K["silver"],
        ),
    ]

    def seg(t0, t1, rr, c):
        P.append((tube([m + d * t0, m + d * t1], rr, 24, False), K[c]))

    seg(-L / 2, L / 2, r, body)
    for k, c in enumerate(code.split() + ["gold"]):
        t = -L / 2 + L * (0.16 + 0.2 * k + (0.08 if k == 3 else 0))
        seg(t, t + L * 0.09, r * 1.03, c)
    return P


def small(n):  # part n of the brain board
    k, v, L = PCB.P[n]
    p = [np.array((l[1], Y, l[2])) for l in L]
    q = [blob(l[1], l[2]) for l in L]
    xs = [l[1] for l in L]
    zs = [l[2] for l in L]
    if k == "r":
        q += res(p[0], p[1], BANDS[v])
    elif k == "rbig":
        q += res(p[0], p[1], BANDS[v], 1.75, 9.2)
    elif k in ("do41", "do35"):
        a, b = p
        d = (b - a) / np.linalg.norm(b - a)
        r, H = (1.3, 5.2) if k == "do41" else (0.95, 4.0)
        m = (a + b) / 2 + (0, r + 0.1, 0)
        leg = lambda e, s: tube(
            [e - (0, 2.6, 0), e + (0, r - 0.4, 0), e + (0, r + 0.1, 0) + s * d * 0.6, m - s * d * H / 2],
            0.35 if k == "do41" else 0.26,
        )
        q += [
            (leg(a, 1), K["silver"]),
            (leg(b, -1), K["silver"]),
            (tube([m - d * H / 2, m + d * H / 2], r, 24, False), K["black"] if k == "do41" else K["orange"]),
            (
                tube([m + d * (H / 2 - 1.35), m + d * (H / 2 - 0.45)], r * 1.04, 24, False),
                K["light"] if k == "do41" else K["black"],
            ),
        ]
    elif k == "cap":
        m = (p[0] + p[1]) / 2
        big = v == "106"
        r = 2.6 if big else 2.2
        t = 1.4 if big else 1.0
        d = cyl("z", m[0], Y + 1.9 + r, r, m[2] - t, m[2] + t, 36)
        q += [
            (d, K["yellow"] if big else K["orange"]),
            (extr(words(v, m[0], Y + 1.9 + r, 1.3), 0.05, "z", m[2] + t), K["black"]),
        ]
        q += [
            (tube([e - (0, 2.6, 0), e + (0, 0.6, 0), e + ((m - e) * 0.35) + (0, 2.2, 0)], 0.28), K["silver"]) for e in p
        ]
    elif k == "can":
        m = (p[0] + p[1]) / 2
        q += [
            (cyl("y", m[0], m[2], 4.0, Y + 0.1, Y + 12), K["navy"]),
            (cyl("y", m[0], m[2], 3.4, Y + 12, Y + 12.1), K["silver"]),
        ]
        sec = extr(
            Point(0, 0).buffer(4.06, quad_segs=24).intersection(Polygon([(0, 0), (9, -4), (9, 4)])), 11.6, "y", Y + 0.2
        )
        sec.apply_translation((m[0], 0, m[2]))
        q.append((sec, K["light"]))
        for yy in (3.2, 6.2, 9.2):
            q.append((bx(m[0] + 4.0, m[0] + 4.16, Y + yy - 0.3, Y + yy + 0.3, m[2] - 0.9, m[2] + 0.9), K["black"]))
        q += [(cyl("y", e[0], e[2], 0.3, Y - 2.6, Y + 0.2), K["silver"]) for e in p]
    elif k == "to92":
        c = p[1]
        f = Point(c[0] + 0.4, c[2]).buffer(2.3, quad_segs=16).intersection(rect(c[0] - 1.2, -99, 99, 99))
        q += [
            (extr(f, 4.6, "y", Y + 3.0), K["black"]),
            (extr(words("S8050", c[2], Y + 5.6, 1.0, mirror=False), 0.04, "x", c[0] - 1.24), K["light"]),
        ]
        q += [
            (
                tube([e - (0, 2.6, 0), e + (0, 1.2, 0), (c[0] + 0.2, Y + 3.1, c[2] + (e[2] - c[2]) * 0.5)], 0.27),
                K["silver"],
            )
            for e in p
        ]
    elif k in ("xh2", "xh3"):
        cz = sum(zs) / len(zs)
        x = xs[0]
        H = 4.95 if k == "xh3" else 3.7
        a, b = x - 2.35, x + 3.4
        q += [
            (bx(a, b, Y + 0.05, Y + 1.4, cz - H, cz + H), K["white"]),
            (bx(b - 0.8, b, Y + 1.4, Y + 7, cz - H, cz + H), K["white"]),
            (bx(a, b, Y + 1.4, Y + 7, cz - H, cz - H + 0.8), K["white"]),
            (bx(a, b, Y + 1.4, Y + 7, cz + H - 0.8, cz + H), K["white"]),
        ]
        q += [
            (bx(a, a + 0.8, Y + 1.4, Y + 7, cz - H, cz - H + 2.0), K["white"]),
            (bx(a, a + 0.8, Y + 1.4, Y + 7, cz + H - 2.0, cz + H), K["white"]),
            (bx(a, a + 0.8, Y + 1.4, Y + 3.4, cz - H, cz + H), K["white"]),
        ] + [(bx(x - 0.32, x + 0.32, Y - 2.6, Y + 6.0, z - 0.32, z + 0.32), K["silver"]) for z in zs]
    elif k == "idc":
        cx_, cz = sum(xs) / 10, sum(zs) / 10
        a, b, c, d = cx_ - 10.18, cx_ + 10.18, cz - 4.37, cz + 4.37
        h = Y + 9.0
        q += [
            (bx(a, b, Y + 0.05, Y + 1.6, c, d), K["black"]),
            (bx(a, b, Y + 1.6, h, c, c + 1.1), K["black"]),
            (bx(a, a + 1.2, Y + 1.6, h, c, d), K["black"]),
            (bx(b - 1.2, b, Y + 1.6, h, c, d), K["black"]),
            (bx(a, cx_ - 2.2, Y + 1.6, h, d - 1.1, d), K["black"]),
            (bx(cx_ + 2.2, b, Y + 1.6, h, d - 1.1, d), K["black"]),
            (bx(cx_ - 2.2, cx_ + 2.2, Y + 1.6, Y + 3.0, d - 1.1, d), K["black"]),
        ]
        q += [(bx(x - 0.32, x + 0.32, Y - 2.6, Y + 7.6, z - 0.32, z + 0.32), K["gold"]) for x, z in zip(xs, zs)]
    elif k == "socket":
        for z in (PCB.BB, PCB.BF):
            s = rect(xs[0] - 1.27, z - 1.25, xs[7] + 1.27, z + 1.25).difference(
                union_all([rect(x - 0.4, z - 0.4, x + 0.4, z + 0.4) for x in xs[:8]])
            )
            q.append((extr(s, 8.5, "y", Y + 0.05), K["black"]))
            q += [(bx(x - 0.3, x + 0.3, Y - 2.6, Y + 0.1, z - 0.2, z + 0.2), K["silver"]) for x in xs[:8]]
        if KEY:
            q.append(
                (cyl("y", xs[5], PCB.BB, 0.62, Y + 4, Y + 8.75, 16), K["wood"])
            )  # the key: a bit of toothpick in the hole of the unused pin
    return Part(q, n)


KEY = True


def brain(up=0.0):  # ESP32-C3 SuperMini with its pins, USB to the left
    y = Y + 8.6 + 2.5 + up
    x0 = PCB.BX[0] - 1.5
    m = (PCB.BB + PCB.BF) / 2
    q = [(extr(rect(x0, m - 9, x0 + 22.5, m + 9).buffer(-0.8).buffer(0.8), 1.2, "y", y), K["black"])]
    t = y + 1.2
    q += [
        (bx(x0 - 1.8, x0 + 5.6, t, t + 3.2, m - 4.45, m + 4.45), K["silver"]),
        (bx(x0 - 1.85, x0 - 1.7, t + 0.6, t + 2.6, m - 3.6, m + 3.6), K["black"]),
        (bx(x0 + 9.5, x0 + 14.5, t, t + 0.9, m - 2.5, m + 2.5), K["dark"]),
        (bx(x0 + 20.0, x0 + 21.6, t, t + 0.8, m - 3.5, m + 3.5), K["red"]),
    ]
    for z in (m - 5.8, m + 5.8):
        q += [
            (bx(x0 + 7.0, x0 + 9.6, t, t + 1.2, z - 1.6, z + 1.6), K["silver"]),
            (cyl("y", x0 + 8.3, z, 0.7, t + 1.2, t + 1.7, 16), K["gold"]),
        ]
    for z, ns in (
        (PCB.BB, ["5V", "G", "3.3", "4", "3", "2", "1", "0"]),
        (PCB.BF, ["5", "6", "7", "8", "9", "10", "20", "21"]),
    ):
        q.append((bx(PCB.BX[0] - 1.27, PCB.BX[7] + 1.27, y - 2.5, y - 0.02, z - 1.25, z + 1.25), K["black"]))
        for x, s in zip(PCB.BX, ns):
            q += [(cyl("y", x, z, 0.85, y - 0.02, t + 0.04, 16), K["gold"])] + (
                [(bx(x - 0.32, x + 0.32, y - 8.4, t + 1.0, z - 0.32, z + 0.32), K["silver"])] if s != "2" else []
            )
            q.append(
                (
                    extr(
                        affinity.scale(
                            words(s, x, z + (1.9 if z < m else -1.9), 0.95, turn=0),
                            1,
                            -1,
                            origin=(x, z + (1.9 if z < m else -1.9)),
                        ),
                        0.03,
                        "y",
                        t,
                    ),
                    K["white"],
                )
            )
    return Part(q, "brain")


WCOL = {1: "red"}


def xhplug(
    n, cols, up=0.0, tail=None
):  # white plug that fits the board's POWER (3) or SPEAKER (2) socket; wires leave upward
    L = PCB.P[n][2]
    x = L[0][1]
    zs = [l[2] for l in L]
    cz = sum(zs) / len(zs)
    H = len(zs) * 1.25 + 0.9
    y = Y + 1.6 + up
    q = [
        (bx(x - 1.5, x + 2.5, y, y + 7.6, cz - H, cz + H), K["white"]),
        (bx(x - 2.3, x - 1.4, y + 0.3, y + 6.6, cz - 1.0, cz + 1.0), K["white"]),
    ]
    for z, c, k in zip(zs, cols, range(9)):
        P = [(x + 0.4, y + 7.0, z), (x + 0.4, y + 10.5, z)] + ([] if tail is None else [tuple(t) for t in tail[k]])
        q.append((tube(P, 0.62), K[c]))
    return Part(q, n + "_plug")


def idcplug(up=0.0, tail=None, flat=9.5):  # grey ribbon cable with its black plug; red edge = wire 1 = left
    xs = PCB.FX
    cx_ = sum(xs) / 5
    cz = (PCB.FO + PCB.FE) / 2
    y = Y + 2.0 + up
    q = [
        (bx(cx_ - 8.6, cx_ + 8.6, y, y + 8.2, cz - 3.0, cz + 3.0), K["dark"]),
        (bx(cx_ - 1.9, cx_ + 1.9, y + 0.5, y + 5, cz + 2.9, cz + 3.7), K["dark"]),
        (bx(cx_ - 8.6, cx_ + 8.6, y + 9.0, y + 11.0, cz - 3.0, cz + 3.0), K["dark"]),
    ]
    P = tail or [(0, y + 8.6, cz - 1), (0, y + 8.6, cz + 6), (0, y + 8.0, cz + 14)]
    for i in range(10):
        o = cx_ - 5.72 + 1.27 * i
        q.append((tube([(p[0] + o, p[1], p[2]) for p in P], 0.62, 8), K["red"] if i == 0 else K["grey"]))
    q.append(
        (
            extr(Polygon([(cx_ - 8.2, cz + 1.9), (cx_ - 6.6, cz + 1.9), (cx_ - 7.4, cz + 0.4)]), 0.05, "y", y + 11.0),
            K["white"],
        )
    )
    return Part(q, "ribbon")
