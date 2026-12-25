"""Draws the brain board: routes the lines, writes the factory files (Gerber + drill, zipped) and a data file for the pictures.
Usage: python board.py            needs: shapely matplotlib"""

import json, math, pathlib, zipfile
from shapely.geometry import box, Point, LineString, Polygon, MultiPolygon
from shapely import union_all, affinity
from parts import *

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "factory_files"
OUT.mkdir(exist_ok=True)
CLEAR, THIN, G = 0.2, 0.25, 0.2  # gap between lines, normal line width, routing grid
X0, X1, Z0, Z1 = BOARD
edge = box(X0, Z0, X1, Z1).buffer(-1.0).buffer(1.0)
pads = [(n, l, x, z, net, PAD.get(k, PADS), DRILL.get(k, 1.0)) for n, (k, v, L) in P.items() for l, x, z, net in L]
lines = {0: {}, 1: {}}  # layer (0 top, 1 bottom) -> net -> [(LineString, width)]
ORDER = [
    "5V",
    "B5V",
    "SPK-",
    "SPK+",
    "3V3",
    "BAT",
    "LIGHT+",
    "BASE",
    "BAT_HALF",
    "MOT",
    "MOT_D",
    "SPK_D",
    "DIN_D",
    "DIN",
    "SDA",
    "SCL",
    "BELLY",
    "HEAD",
    "MAG_R",
    "MAG_L",
    "GND",
]


def draw_lines():  # only needed after moving a part: python board.py route   (pip install ziglang)
    import subprocess, sys, tempfile

    d = pathlib.Path(tempfile.mkdtemp())
    exe = d / "route.exe"
    subprocess.run(
        [sys.executable, "-m", "ziglang", "c++", "-O3", "-std=c++17", "-o", exe, HERE / "route.cpp"], check=True
    )
    q = [f"{G} {X0} {Z0} {round((X1-X0)/G)+1} {round((Z1-Z0)/G)+1} .5 {X1-1.7} {CLEAR} {THIN} 40", str(len(pads))]
    q += [f"{p[2]} {p[3]} {p[5]/2} {ORDER.index(p[4]) if p[4] in ORDER else 99}" for p in pads] + [str(len(ORDER))]
    q += [f"{POWER.get(n, THIN)} {1 if n in ('SPK+', 'SPK-', '3V3', 'GND') else 0}" for n in ORDER]
    best = None
    import time

    t0 = time.time()
    (d / "in.txt").write_text("\n".join(q))
    run = {}
    seed = 0
    while (
        best is None and time.time() - t0 < 100
    ):  # four starting orders at a time, 25 seconds each, the first that works wins
        for k in [k for k, (r, t, f) in run.items() if r.poll() is not None or time.time() - t > 25]:
            r, t, f = run.pop(k)
            ok = r.poll() == 0
            r.kill()
            r.wait()
            f.close()
            if ok and best is None:
                best = (d / f"{k}.txt").read_text()
                print("starting order", k, f"worked after {time.time()-t0:.0f} s")
        while best is None and len(run) < 4:
            seed += 1
            f = open(d / f"{seed}.txt", "w")
            run[seed] = (
                subprocess.Popen([exe, str(seed)], stdin=open(d / "in.txt"), stdout=f, stderr=subprocess.DEVNULL),
                time.time(),
                f,
            )
        time.sleep(0.2)
    for r, t, f in run.values():
        r.kill()
    assert best, "no room for all lines: move a part"
    (HERE / "lines.txt").write_text(best, newline="\n")


if "route" in __import__("sys").argv:
    draw_lines()
for l in (HERE / "lines.txt").read_text().splitlines():
    if l[0] == "v":
        _, n, a, b = l.split()
        pads.append(("link", str(len(pads)), float(a), float(b), ORDER[int(n)], 0.9, 0.4))
        continue
    n, ly, a, b, c, d, w = l.split()
    lines[int(ly)].setdefault(ORDER[int(n)], []).append(
        (LineString([(float(a), float(b)), (float(c), float(d))]), float(w))
    )
for n in ORDER:  # from the grid to the exact middle of each hole
    ends = [(ly, q) for ly in (0, 1) for l, _ in lines[ly].get(n, []) for q in l.coords]
    for p in pads:
        if p[4] == n:
            for ly in (0, 1):
                near = [q for k, q in ends if k == ly and math.hypot(q[0] - p[2], q[1] - p[3]) < 0.2]
                if near:
                    q = min(near, key=lambda q: math.hypot(q[0] - p[2], q[1] - p[3]))
                    lines[ly][n].append(
                        (
                            (
                                LineString([q, (p[2], p[3])])
                                if q != (p[2], p[3])
                                else LineString([q, (q[0] + 0.001, q[1])])
                            ),
                            THIN,
                        )
                    )


# merge the little steps into longer lines and add the ground areas
def copper(ly):
    sig = {n: union_all([l.buffer(w / 2, quad_segs=6) for l, w in L]) for n, L in lines[ly].items()}
    for p in pads:
        c = Point(p[2], p[3]).buffer(p[5] / 2, quad_segs=12)
        k = p[4] or f"free {p[0]}.{p[1]}"
        sig[k] = union_all([sig[k], c]) if k in sig else c
    keep = union_all([g.buffer(CLEAR + 0.05) for n, g in sig.items() if n != "GND"])
    area = edge.buffer(-0.6).difference(keep)
    area = area.intersection(box(X0 + 1.6, Z0, X1 - 1.6, Z1))  # nothing under the rails
    gp = [p for p in pads if p[4] == "GND"]
    ring = union_all([Point(p[2], p[3]).buffer(p[5] / 2 + 0.35) for p in gp])
    spokes = union_all(
        [
            LineString(
                [
                    (p[2] - dx * (p[5] / 2 + 0.6), p[3] - dz * (p[5] / 2 + 0.6)),
                    (p[2] + dx * (p[5] / 2 + 0.6), p[3] + dz * (p[5] / 2 + 0.6)),
                ]
            ).buffer(0.3, cap_style="flat")
            for p in gp
            for dx, dz in ((1, 0), (0, 1))
        ]
    )
    area = area.buffer(-0.13).buffer(0.13).difference(ring)
    area = union_all([area, spokes.difference(keep).intersection(edge.buffer(-0.6)), sig["GND"]])
    parts_ = list(area.geoms) if area.geom_type != "Polygon" else [area]
    sig["GND"] = union_all([g for g in parts_ if g.area > 1.0 and any(g.contains(Point(p[2], p[3])) for p in gp)])
    return sig


cu = [copper(0), copper(1)]
# words and outlines printed on the board
from matplotlib.textpath import TextPath
from matplotlib.font_manager import FontProperties

FP = FontProperties(family="DejaVu Sans", weight="bold")


def text(s, x, z, h=1.25, rot=0, anchor="c"):
    P_ = [Polygon(q) for q in TextPath((0, 0), s, size=10, prop=FP).to_polygons() if len(q) > 3]
    g = Polygon()
    for q in sorted(P_, key=lambda q: -q.area):
        g = g.symmetric_difference(q.buffer(0))
    k = h / 7.29
    a0, b0, a1, b1 = g.bounds
    g = affinity.translate(g, -(a0 + a1) / 2 if anchor == "c" else -a0 if anchor == "l" else -a1, -3.645)
    g = affinity.scale(g, k, -k, origin=(0, 0))
    return affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), x, z)


def ring(g, w=0.18):
    return g.buffer(w / 2).difference(g.buffer(-w / 2))


S = []
W = []
T = lambda *a, **k: W.append(text(*a, **k))
for n in P:
    k = P[n][0]
    if k in ("r", "rbig", "do41", "do35", "cap", "can", "xh2", "xh3", "idc"):
        S.append(ring(body(n)))
for n in [f"R{i}" for i in range(1, 8)]:
    L = P[n][2]
    T(P[n][1], L[0][1], (RB + RF) / 2, 1.3, rot=-90)
T("47", 13.25, -13.3, 1.5)
T("5819", 13.85, -9.7, 1.05)
T("4148", 13.8, -6.8, 1.0)
T("4148", 13.8, -4.0, 1.0)
for n in ("D1", "D2", "D3"):  # the stripe
    a, b = P[n][2]
    s = 1 if b[1] > a[1] else -1
    bb = body(n).bounds
    xs = bb[2] - 0.6 if s > 0 else bb[0] + 0.6
    S.append(box(xs - 0.3, bb[1], xs + 0.3, bb[3]))
for n in ("C2", "C3", "C4", "C5", "C6"):
    a, b = P[n][2]
    T(P[n][1], (a[1] + b[1]) / 2, a[2], 1.15)
T("+", 13.2, -22.35, 1.5)
T("-", 20.75, -20.0, 2.0)
S.append(body("C1").buffer(-0.1).intersection(box(18.35, -30, 30, 0)))  # stripe side filled in
T("470uF", 15.15, -17.6, 1.05)
S.append(ring(Point(8.6, -19.96).buffer(2.4).intersection(box(6.9, -30, 30, 0))))
T("E", 11.3, -22.9, 1.1)
T("C", 11.3, -17.0, 1.1)  # flat side to the left
S.append(ring(box(BX[0] - 1.5, -24.34, BX[7] + 3.2, -6.34), 0.2))
T("USB", -18.75, -7.9, 1.1)
W.append(Polygon([(-21.5, -7.9), (-20.7, -8.5), (-20.7, -7.3)]))
for l, z in (("BAT", -2.6), ("GND", -0.1), ("5V", 2.4)):
    T(l, -12.15, z, 1.0)
T("POWER", -18.2, 5.7, 1.0)
T("MOT", -13.35, 5.45, 1.0)
T("+", -4.3, -2.6, 1.4)
T("-", -4.3, -0.1, 1.4)
T("SPK", -3.95, 1.95, 1.0)
for l, x in (("S", -10.6), ("5V", -8.06), ("G", -5.52)):
    T(l, x, 3.75, 1.0)
S.append(box(5.4, 6.75, 9.84, 7.15))
T("1 RED", -0.6, 3.87, 1.0)
T("5V", -18.75, -23.6, 1.2)  # wire 1 of the ribbon; the corner of the brain that says 5V
for x, z in ((-19.9, -0.1), (-11.3, -1.35)):
    S.append(box(x - 0.22, z - 0.6, x + 0.22, z + 0.6))  # the open side of the two white sockets
nopaint = union_all([Point(p[2], p[3]).buffer(p[5] / 2 + 0.18) for p in pads if p[0] != "link"])
silk = (
    union_all([union_all(S).difference(union_all(W).buffer(0.2)), *W])
    .difference(nopaint)
    .intersection(edge.buffer(-0.35))
)
silk = union_all([g for g in (silk.geoms if hasattr(silk, "geoms") else [silk]) if g.area > 0.04])
back = []
back.append(affinity.scale(text("QubitMen brain board  v1", 0, 4.9, 1.3), -1, 1, origin=(0, 0)))
bsilk = union_all(back).difference(nopaint)


# ---- factory files
def simple(g):  # cut shapes with holes into pieces without holes
    out = []
    todo = [q for q in (g.geoms if hasattr(g, "geoms") else [g]) if q.geom_type == "Polygon" and q.area > 1e-4]
    while todo:
        q = todo.pop()
        if not q.interiors:
            out.append(q)
            continue
        c = q.interiors[0].centroid.x
        a0, b0, a1, b1 = q.bounds
        for h in (box(a0 - 1, b0 - 1, c + 0.004, b1 + 1), box(c - 0.004, b0 - 1, a1 + 1, b1 + 1)):
            r = q.intersection(h)
            todo += [t for t in (r.geoms if hasattr(r, "geoms") else [r]) if t.geom_type == "Polygon" and t.area > 1e-4]
    return out


YF = lambda z: -z  # factory files have y up, seen from above


def gerber(name, func, geoms=(), flashes=(), strokes=()):
    f = ["G04 QubitMen brain board*", f"%TF.FileFunction,{func}*%", "%FSLAX46Y46*%", "%MOMM*%", "%LPD*%"]
    ap = {}
    co = lambda x, z: f"X{round(x*1e6)}Y{round(YF(z)*1e6)}"
    for d in sorted({d for *_, d in flashes} | {w for _, w in strokes}):
        ap[d] = 10 + len(ap)
        f.append(f"%ADD{ap[d]}C,{d:.4f}*%")
    f.append("G01*")
    for g in geoms:
        for q in simple(g):
            c = list(q.exterior.coords)
            f += ["G36*", co(*c[0]) + "D02*"] + [co(*p) + "D01*" for p in c[1:]] + ["G37*"]
    for x, z, d in flashes:
        f += [f"D{ap[d]}*", co(x, z) + "D03*"]
    for l, w in strokes:
        c = list(l.coords)
        f += [f"D{ap[w]}*", co(*c[0]) + "D02*"] + [co(*p) + "D01*" for p in c[1:]]
    (OUT / name).write_text("\n".join(f + ["M02*"]) + "\n", newline="\n")


fl = [(p[2], p[3], p[5]) for p in pads]
mask = [(p[2], p[3], round(p[5] + 0.1, 3)) for p in pads if p[0] != "link"]  # the tiny links stay under the paint
gerber("brain_board.GTL", "Copper,L1,Top", cu[0].values(), fl)
gerber("brain_board.GBL", "Copper,L2,Bot", cu[1].values(), fl)
gerber("brain_board.GTS", "Soldermask,Top", (), mask)
gerber("brain_board.GBS", "Soldermask,Bot", (), mask)
gerber("brain_board.GTO", "Legend,Top", [silk])
gerber("brain_board.GBO", "Legend,Bot", [bsilk])
gerber("brain_board.GKO", "Profile,NP", (), (), [(LineString(edge.exterior.coords), 0.1)])
tools = sorted({p[6] for p in pads})
d = ["M48", "METRIC,TZ"] + [f"T{i+1}C{t:.3f}" for i, t in enumerate(tools)] + ["%", "G90", "G05"]
for i, t in enumerate(tools):
    d += [f"T{i+1}"] + [f"X{p[2]:.3f}Y{YF(p[3]):.3f}" for p in pads if p[6] == t]
(OUT / "brain_board.XLN").write_text("\n".join(d + ["T0", "M30"]) + "\n", newline="\n")
with zipfile.ZipFile(OUT.parent / "brain_board_factory_files.zip", "w", zipfile.ZIP_DEFLATED) as zf:
    for f in sorted(OUT.glob("brain_board.*")):
        name = zipfile.ZipInfo(f.name, (2026, 1, 1, 0, 0, 0))  # always the same date: git sees only real changes
        zf.writestr(name, f.read_bytes(), zipfile.ZIP_DEFLATED)
R3 = lambda c: [(round(a, 3), round(b, 3)) for a, b in c]
json.dump(
    dict(
        silk=[
            [R3(q.exterior.coords)] + [R3(i.coords) for i in q.interiors]
            for q in (silk.geoms if hasattr(silk, "geoms") else [silk])
        ],
        copper=[
            [
                [R3(q.exterior.coords)] + [R3(i.coords) for i in q.interiors]
                for g in c.values()
                for q in (g.geoms if hasattr(g, "geoms") else [g])
            ]
            for c in cu
        ],
        pads=[(p[0], p[1], p[2], p[3], p[4], p[5], p[6]) for p in pads],
    ),
    open(OUT.parent / "board_drawing.json", "w"),
)
L = sum(l.length for ly in lines.values() for v in ly.values() for l, _ in v)
print(f"{len(ORDER)} nets, {L:.0f} mm of lines, {len(pads)} holes, board {X1-X0:.1f} x {Z1-Z0:.1f} mm")
