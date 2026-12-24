"""Fit test on the exported meshes: (1) nothing overlaps when closed, (2) the loaded rack slides in from behind,
(3) the foot turns freely, (4) smallest free gap around each bought part.  Usage: python check_fit.py ally|bo|eve"""
import sys, glob, os, itertools, pathlib
import numpy as np, trimesh, manifold3d as m3
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent; n = sys.argv[1]
def man(m): return m3.Manifold(m3.Mesh(np.asarray(m.vertices, np.float32), np.asarray(m.faces, np.uint32)))
P = {}
for f in sorted(glob.glob(str(ROOT/f"build/asm/{n}__*.stl"))):
    _, w, k = os.path.basename(f)[:-4].split("__"); m = trimesh.load(f); m.merge_vertices(); P[k] = (w, man(m), m)
    if not m.is_watertight: print("  NOT WATERTIGHT", k)
bb = {k: v[2].bounds for k, v in P.items()}; bad = 0
def vol(a, b): return (a ^ b).volume()
def near(a, b, d=(0, 0, 0)): return np.all(bb[a][0] + d < bb[b][1] + .01) and np.all(bb[b][0] < bb[a][1] + d + .01)
SKIP = lambda a, b: {a[:9], b[:9]} == {"part_scre", "part_scre"[:9]} and a[-1] == b[-1]        # a screen and its own components
print(f"== {n}: {len(P)} parts, closed position")
for a, b in itertools.combinations(P, 2):
    if near(a, b) and not SKIP(a, b):
        v = vol(P[a][1], P[b][1])
        if v > .3: bad += 1; o = (P[a][1] ^ P[b][1]).bounding_box(); print(f"  OVERLAP {a} / {b}: {v:.1f} mm3 at {[round(float(x),1) for x in o]}")
print("== sliding the loaded rack in from behind"); S = [k for k in P if P[k][0] == "shell"]; R = [k for k in P if P[k][0] == "rack"]; worst = {}
for dz in np.arange(-60, 0, 2.5):
    for a in R:
        t = None
        for b in S:
            if near(a, b, (0, 0, dz)):
                t = t or P[a][1].translate((0, 0, float(dz))); v = vol(t, P[b][1])
                if v > .3: worst[a, b] = max(worst.get((a, b), (0, 0)), (round(v, 1), float(dz)))
for (a, b), (v, dz) in worst.items(): bad += 1; print(f"  HITS {a} against {b}: up to {v} mm3 at {dz} mm")
print("== putting the parts into the rack"); C = P["cover"][1]
def bar(x0, x1, y0, y1, z0, z1): return m3.Manifold.cube((x1-x0, y1-y0, z1-z0)).translate((x0, y0, z0))
# the servo goes up through its shelf with the cable folded against its end: 1.1 mm to the left first, then back
top = bb["part_servo"][1][1]; end = 5.9; sv = P["part_servo"][1] + bar(end, end+1.2, top-5.7, top, -1.8, 1.8)
for dx, t in [(-1.1, t) for t in np.arange(45, 5.9, -1.0)] + [(0, t) for t in np.arange(5.5, -.1, -.5)]:
    v = vol(sv.translate((float(dx), -float(t), 0)), C)
    if v > .3: bad += 1; print(f"  BLOCKED servo with its cable, {t} mm before the end: {v:.1f} mm3"); break
for k, d in (("part_servo", (0, -1, 0)), ("part_main_board", (0, 0, 1)), ("part_booster", (0, 0, 1)), ("part_capacitor", (0, 0, 0)), ("part_battery", (0, 0, 1))):
    for t in np.arange(0, 45, 1.5):
        v = vol(P[k][1].translate([float(t*c) for c in d]), C)
        if v > .3: bad += 1; print(f"  BLOCKED {k} at {t} mm: {v:.1f} mm3"); break
c0 = P["part_charger"][1]                                    # drops in 1.25 mm forward, then slides back into the port
for m in [(0, h, 6 + h/2) for h in np.arange(40, 2.9, -2)] + [(0, 2.6, q) for q in (5, 3, 1.25)] + [(0, 1, 1.25), (0, 0, 1.25)] + [(0, 0, q) for q in (1.0, .6, .3, 0)]:
    v = vol(c0.translate([float(x) for x in m]), C)
    if v > .3: bad += 1; print(f"  BLOCKED charger at {m}: {v:.1f} mm3"); break
print("== turning on the foot"); F = P["foot"][1]; low = [k for k in P if P[k][0] != "foot" and bb[k][0][1] < 6]
for ang in (-45, -30, -15, 15, 30, 45):
    for k in low:
        if k == "part_servo": continue
        v = vol(P[k][1].rotate((0, float(ang), 0)), F)
        if v > .3: bad += 1; print(f"  RUBS {k} at {ang} deg: {v:.1f} mm3")
# the servo's arm: servos differ, so try it at both ends of the known range (8.3 and 9.3 mm from the case)
for ang in (-45, -30, -15, 0, 15, 30, 45):
    for up in (0, 1.0):
        v = vol(P["part_arm"][1].translate((0, up, 0)).rotate((0, float(ang), 0)), P["shell"][1])
        if v > .3: bad += 1; print(f"  ARM {up} mm higher hits the body at {ang} deg: {v:.1f} mm3")
print("== smallest gap to any other part (mm)")
for a in P:
    if not a.startswith("part_"): continue
    g = min((P[a][1].min_gap(P[b][1], 3.0), b) for b in P if b != a and not SKIP(a, b)); print(f"  {a[5:]:14s}{g[0]:5.2f}  ({g[1]})")
print("RESULT", n, "clean" if not bad else f"{bad} problems")
