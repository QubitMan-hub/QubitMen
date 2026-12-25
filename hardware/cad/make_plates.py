"""Packs the printable parts onto one plate per colour and writes 3MF files that any slicer opens."""

import pathlib, trimesh, numpy as np

H = pathlib.Path(__file__).resolve().parent.parent
S = H / "stl"
out = H / "plates"
out.mkdir(exist_ok=True)
C = lambda k, n: [f"common/{k}.stl"] * n
PLATES = {
    "0_fit_test_any_colour": ["common/fit_test.stl", "eve/eve_lens.stl"],
    "1_ally_shell_white_SUPPORTS": ["ally/ally_shell.stl"],
    "2_ally_cover_and_lenses_white": [
        "ally/ally_cover.stl",
        "ally/ally_lens.stl",
        "bo/bo_lens.stl",
        "eve/eve_lens.stl",
    ],
    "3_bo_shell_blue_grey_SUPPORTS": ["bo/bo_shell.stl"],
    "4_bo_cover_blue_grey": ["bo/bo_cover.stl"],
    "5_eve_shell_orange_SUPPORTS": ["eve/eve_shell.stl"],
    "6_eve_cover_orange": ["eve/eve_cover.stl"],
    "7_small_parts_black": [f"{b}/{b}_{k}.stl" for k in ("door", "visor") for b in ("bo", "ally", "eve")]
    + C("hall_holder", 3)
    + C("screen_clip", 7)
    + [f"common/charger_lock_{L}.stl" for L in (25, 26, 27, 28, 29) for _ in range(3)],
    "8_feet_black_PRINT_LAST": [f"{b}/{b}_foot.stl" for b in ("bo", "ally", "eve")],
}
BED, GAP = 205, 7
for name, files in PLATES.items():
    ms = [(f, trimesh.load(S / f)) for f in files]
    x = y = row = 0
    sc = trimesh.Scene()
    wid = 0
    for i, (f, m) in enumerate(sorted(ms, key=lambda q: -q[1].extents[1])):
        w, d = m.extents[:2]
        if x + w > BED:
            x, y, row = 0, y + row + GAP, 0
        m.apply_translation([x - m.bounds[0][0], y - m.bounds[0][1], -m.bounds[0][2]])
        x += w + GAP
        row = max(row, d)
        wid = max(wid, x - GAP)
        sc.add_geometry(m, node_name=f"{pathlib.Path(f).stem}_{i}", geom_name=f"{pathlib.Path(f).stem}_{i}")
    assert wid <= BED and y + row <= BED, (name, wid, y + row)
    sc.apply_translation([(220 - wid) / 2, (220 - y - row) / 2, 0])
    sc.export(out / f"{name}.3mf")
    print(f"{name}: {len(ms)} parts, {wid:.0f} x {y+row:.0f} mm")
