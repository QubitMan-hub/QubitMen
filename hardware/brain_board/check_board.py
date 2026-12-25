"""Checks the finished factory files, not the program that drew them: reads the zip, finds which holes are joined by copper,
and compares that with netlist.txt (written by hand). Also the hole sizes, the openings in the paint and the print.
It trusts parts.py for where the legs of the real parts are. needs: gerbonara shapely"""

import sys, math, pathlib, zipfile, tempfile, warnings

warnings.filterwarnings("ignore")
from gerbonara import GerberFile, ExcellonFile
from gerbonara.utils import MM
from shapely.geometry import Polygon, Point, LineString
from shapely import union_all, STRtree
import parts

HERE = pathlib.Path(__file__).resolve().parent
tmp = pathlib.Path(tempfile.mkdtemp())
bad = 0
zipfile.ZipFile(sys.argv[1] if len(sys.argv) > 1 else HERE / "brain_board_factory_files.zip").extractall(tmp)


def fail(*a):
    global bad
    bad += 1
    print("  WRONG:", *a)


def shapes(f):
    out = []
    for o in GerberFile.open(tmp / f).objects:
        k = type(o).__name__
        if k == "Region":
            g = Polygon([(MM(x, o.unit), MM(y, o.unit)) for x, y in o.outline]).buffer(0)
        elif k == "Flash":
            g = Point(MM(o.x, o.unit), MM(o.y, o.unit)).buffer(
                MM(o.aperture.diameter, o.aperture.unit) / 2, quad_segs=24
            )
        else:
            g = LineString([(MM(o.x1, o.unit), MM(o.y1, o.unit)), (MM(o.x2, o.unit), MM(o.y2, o.unit))]).buffer(
                MM(o.aperture.diameter, o.aperture.unit) / 2
            )
        out.append(g)
    return out


islands = []
for ly, f in enumerate(("brain_board.GTL", "brain_board.GBL")):
    u = union_all([g.buffer(0.0005) for g in shapes(f)])
    islands += [(ly, g) for g in (u.geoms if hasattr(u, "geoms") else [u])]
holes = [
    (MM(o.x, o.unit), MM(o.y, o.unit), MM(o.tool.diameter, o.tool.unit))
    for o in ExcellonFile.open(tmp / "brain_board.XLN").objects
]
print(f"{len(holes)} holes, {len(islands)} pieces of copper")
# join pieces through the plated holes
up = list(range(len(islands)))


def root(i):
    while up[i] != i:
        i = up[i]
    return i


at = {}
for x, y, d in holes:
    on = [i for i, (ly, g) in enumerate(islands) if g.contains(Point(x, y))]
    if {islands[i][0] for i in on} != {0, 1}:
        fail("hole without copper on both sides at", round(x, 2), round(y, 2))
        continue
    for i in on[1:]:
        up[root(i)] = root(on[0])
    at[(round(x, 2), round(y, 2))] = on[0]
    ring = (
        min(
            (
                islands[i][1].exterior.distance(Point(x, y))
                if not islands[i][1].interiors
                else min(r.distance(Point(x, y)) for r in [islands[i][1].exterior, *islands[i][1].interiors])
            )
            for i in on
        )
        - d / 2
    )
    if ring < 0.25:
        fail(f"only {ring:.2f} mm copper around the hole at", round(x, 2), round(y, 2))
want = {}
for l in (HERE / "netlist.txt").read_text(encoding="utf-8").splitlines():
    if l.strip() and l[0] != "#":
        n, r = l.split(":", 1)
        want.update({k: n for k in r.split()})
got = {}
used = set()
size = {(round(x, 2), round(y, 2)): d for x, y, d in holes}
paint = {f: union_all(shapes(f)) for f in ("brain_board.GTS", "brain_board.GBS")}
for n, (kind, _, legs) in parts.P.items():
    for l, x, z, _ in legs:
        k = (round(x, 2), round(-z, 2))
        key = f"{n}.{l}"
        if k not in at:
            fail("no hole for", key)
            continue
        used.add(k)
        if abs(size[k] - parts.DRILL.get(kind, 1.0)) > 0.01:
            fail(f"the hole for {key} is {size[k]:.2f} mm wide")
        for f, open_ in paint.items():
            if not open_.contains(Point(k).buffer(size[k] / 2 + 0.2)):
                fail("paint over the solder ring of", key, "in", f)
        got.setdefault(root(at[k]), set()).add(key)
links = {(round(x, 2), round(y, 2)) for x, y, d in holes if d < 0.5}
print(f"  {len(links)} tiny links between the two sides")
if set(at) - used - links:
    fail("holes nobody uses:", set(at) - used - links)
for g in got.values():
    names = {want.get(k) for k in g}
    if len(names) > 1:
        fail("joined but should not be:", sorted(g))
    if names == {None} and len(g) > 1:
        fail("free legs joined:", sorted(g))
for n in set(want.values()):
    pieces = [g for g in got.values() if any(want.get(k) == n for k in g)]
    if len(pieces) != 1:
        fail(n, "is in", len(pieces), "pieces:", [sorted(p) for p in pieces])
missing = set(want) - {k for g in got.values() for k in g}
if missing:
    fail("in the list but not on the board:", missing)
lost = [i for i in range(len(islands)) if root(i) not in got]
if lost:
    fail(len(lost), "pieces of copper joined to nothing")
for ly in (0, 1):
    G = [(i, g) for i, (l, g) in enumerate(islands) if l == ly]
    m = min((a.distance(b) for k, (i, a) in enumerate(G) for j, b in G[k + 1 :] if root(i) != root(j)), default=9)
    print(f"  smallest gap between two lines, {'top' if ly == 0 else 'bottom'}: {m:.3f} mm")
    if m < 0.19:
        fail("gap too small")
E = union_all(shapes("brain_board.GKO"))
x0, y0, x1, y1 = E.bounds
print(f"  board {x1-x0-.1:.2f} x {y1-y0-.1:.2f} mm")
edge = Polygon(E.interiors[0]) if hasattr(E, "interiors") and E.interiors else None
m = min(edge.exterior.distance(g) for _, g in islands)
print(f"  smallest distance from copper to the edge: {m:.2f} mm")
if m < 0.4 or not all(edge.contains(g) for _, g in islands):
    fail("copper too close to the edge")
rail = [g for _, g in islands if g.bounds[0] < parts.BOARD[0] + 1.2 or g.bounds[2] > parts.BOARD[1] - 1.2]
if rail:
    fail("copper under the rails")
m = min(math.dist(a[:2], b[:2]) - a[2] / 2 - b[2] / 2 for i, a in enumerate(holes) for b in holes[i + 1 :])
print(f"  smallest wall between two holes: {m:.2f} mm")
silk = union_all(shapes("brain_board.GTO"))
m = min(silk.distance(Point(x, y)) - d / 2 for x, y, d in holes if d > 0.5)  # the tiny links lie under the paint
print(f"  smallest distance from the print to a hole: {m:.2f} mm")
if m < 0:
    fail("print over a hole")
print("all good" if not bad else f"{bad} problems")
sys.exit(bad > 0)
