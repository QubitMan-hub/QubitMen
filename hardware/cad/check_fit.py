"""Fit test on the exported meshes: (1) nothing overlaps when closed, (2) the loaded rack slides in from behind,
(3) the foot turns freely, (4) smallest free gap around each bought part.  Usage: python check_fit.py ally|bo|eve"""

import sys, glob, os, itertools, pathlib
import numpy as np, trimesh, manifold3d as m3

ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
n = sys.argv[1]


def man(m):
    return m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))


P = {}
for f in sorted(glob.glob(str(ROOT / f"build/asm/{n}__*.stl"))):
    _, w, k = os.path.basename(f)[:-4].split("__")
    m = trimesh.load(f)
    m.merge_vertices()
    P[k] = (w, man(m), m)
    if not m.is_watertight:
        print("  NOT WATERTIGHT", k)
bb = {k: v[2].bounds for k, v in P.items()}
bad = 0


def vol(a, b):
    return (a ^ b).volume()


def near(a, b, d=(0, 0, 0)):
    return np.all(bb[a][0] + d < bb[b][1] + 0.01) and np.all(bb[b][0] < bb[a][1] + d + 0.01)


SKIP = (
    lambda a, b: {a[:9], b[:9]} == {"part_scre", "part_scre"[:9]} and a[-1] == b[-1]
)  # a screen and its own components
print(f"== {n}: {len(P)} parts, closed position")
for a, b in itertools.combinations(P, 2):
    if near(a, b) and not SKIP(a, b):
        v = vol(P[a][1], P[b][1])
        if v > 0.3:
            bad += 1
            o = (P[a][1] ^ P[b][1]).bounding_box()
            print(f"  OVERLAP {a} / {b}: {v:.1f} mm3 at {[round(float(x),1) for x in o]}")
print("== sliding the loaded rack in from behind")
S = [k for k in P if P[k][0] == "shell"]
R = [k for k in P if P[k][0] == "rack"]
worst = {}
for dz in np.arange(-60, 0, 2.5):
    for a in R:
        t = None
        for b in S:
            if near(a, b, (0, 0, dz)):
                t = t or P[a][1].translate((0, 0, float(dz)))
                v = vol(t, P[b][1])
                if v > 0.3:
                    worst[a, b] = max(worst.get((a, b), (0, 0)), (round(v, 1), float(dz)))
for (a, b), (v, dz) in worst.items():
    bad += 1
    print(f"  HITS {a} against {b}: up to {v} mm3 at {dz} mm")
print("== the visor goes in only the right way up")
V = P["visor"][1]
c = (bb["visor"][0] + bb["visor"][1]) / 2
T = V.translate((float(-c[0]), float(-c[1]), 0)).rotate((0, 0, 180)).translate((float(c[0]), float(c[1]), 0))
v = vol(T, P["shell"][1])
print(f"  turned round it hits the body: {v:.1f} mm3")
if v < 1:
    bad += 1
    print("  TURNED VISOR FITS")
print("== putting the parts into the rack, in the order of the manual")
C = P["cover"][1]
inside = {}


def bar(x0, x1, y0, y1, z0, z1):
    return m3.Manifold.cube((x1 - x0, y1 - y0, z1 - z0)).translate((x0, y0, z0))


top = bb["part_servo"][1][1]
extra = {
    "part_servo": bar(5.8, 8.6, top - 6.2, top - 1.4, -2.2, 2.2)
}  # the motor's cable leaves here and needs room to bend
BOARD = tuple(k for k in P if k in ("part_board", "part_brain") or k.startswith("part_on_board"))
ORDER = [
    "part_speaker",
    "part_cable_bundle",
    "part_servo",
    "part_charger",
    "lock",
    "part_battery",
    BOARD,
    ("door", "part_booster"),
    ("part_screw_door0", "part_screw_door1"),
    "part_battery_plug",
]
for step in ORDER:  # everything slides in from the front
    ks = step if isinstance(step, tuple) else (step,)
    body = m3.Manifold()
    for k in ks:
        body += P[k][1] + extra.get(k, m3.Manifold())
    for t in list(np.arange(66, 0, -2.0)) + [1, 0.5, 0]:
        hit = [
            (o, round(v, 1))
            for o, m in [("cover", C), *inside.items()]
            if (v := vol(body.translate((0, 0, float(t))), m)) > 0.3
        ]
        if hit:
            bad += 1
            print(f"  BLOCKED {ks[0]} {t} mm before the end by {hit}")
            break
    inside[ks[0]] = body


def way(name, body, move, against):  # one more part on its own path
    global bad
    for t in list(np.arange(30, 0, -1.5)) + [0.5, 0]:
        hit = [
            (o, round(v, 1))
            for o, m in against
            if (v := vol(body.translate(tuple(float(t) * q for q in move)), m)) > 0.3
        ]
        if hit:
            bad += 1
            print(f"  BLOCKED {name} {t} mm before the end by {hit}")
            return


b = bb["part_switch"]
way(
    "switch, from outside", P["part_switch"][1] - bar(-30, 30, 0, 30, -27.95, -25.6), (0, 0, -1), [("cover", C)]
)  # without its two springy hooks
for k in ("part_screw_servo0", "part_screw_servo1"):
    way(k + ", from below", P[k][1], (0, -1, 0), [("cover", C), ("servo", P["part_servo"][1])])
for k in P:  # a 4 mm screwdriver must reach every screw head in a straight line
    if k.startswith("part_screw_door"):
        x, y = (bb[k][0][:2] + bb[k][1][:2]) / 2
        way(
            k + ", screwdriver",
            m3.Manifold.cylinder(60, 2.0).translate((float(x), float(y), float(bb[k][1][2]) + 0.1)),
            (0, 0, 0),
            [(o, P[o][1]) for o in ("cover", "door", "part_booster", "part_servo", *BOARD)],
        )
print("== turning on the foot")
F = P["foot"][1]
low = [k for k in P if P[k][0] != "foot" and bb[k][0][1] < 6]
for ang in (-45, -30, -15, 15, 30, 45):
    for k in low:
        if k == "part_servo":
            continue
        v = vol(P[k][1].rotate((0, float(ang), 0)), F)
        if v > 0.3:
            bad += 1
            print(f"  RUBS {k} at {ang} deg: {v:.1f} mm3")
# the servo's arm: servos differ, so try it at both ends of the known range (8.3 and 9.3 mm from the case)
for ang in (-45, -30, -15, 0, 15, 30, 45):
    for up in (0, 1.0):
        v = vol(P["part_arm"][1].translate((0, up, 0)).rotate((0, float(ang), 0)), P["shell"][1])
        if v > 0.3:
            bad += 1
            print(f"  ARM {up} mm higher hits the body at {ang} deg: {v:.1f} mm3")
print("== smallest gap to any other part (mm)")
for a in P:
    if not a.startswith("part_"):
        continue
    g = min((P[a][1].min_gap(P[b][1], 3.0), b) for b in P if b != a and not SKIP(a, b))
    print(f"  {a[5:]:14s}{g[0]:5.2f}  ({g[1]})")
# how much of the inside is free
sh = P["shell"][1]
lo, hi = bb["shell"]
shut = (
    m3.Manifold.cube(tuple(float(v) for v in hi - lo - 0.02)).translate(tuple(float(v) + 0.01 for v in lo)) - sh
).decompose()
b0 = P["part_battery"][1]
room = [m for m in shut if (m ^ b0).volume() > 100]
hull = sh.hull()
allv = (hull - sh).volume()
used = sum(
    (P[k][1] ^ (hull - sh)).volume()
    for k in P
    if k not in ("shell", "foot", "part_arm", "visor", "part_cable_bundle", "part_on_board_wires")
)
print(
    f"== inside: {allv/1000:.0f} cm3, parts and rack fill {used/1000:.0f} cm3, so {100*(1-used/allv):.0f}% is free for wires and air"
)
print("RESULT", n, "clean" if not bad else f"{bad} problems")
