"""Studio pictures of the real CAD.  blender -b -P render.py -- <scene> <out.png> [samples]   scenes: group, back, inside, fit_test"""

import bpy, sys, glob, os, math, pathlib
from mathutils import Vector, Matrix

a = sys.argv[sys.argv.index("--") + 1 :]
scene, out, spp = a[0], a[1], int(a[2]) if len(a) > 2 else 96
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene


def mat(n, col, rough=0.55, metal=0, emit=0, coat=0):
    m = bpy.data.materials.new(n)
    m.use_nodes = True
    p = m.node_tree.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*col, 1)
    p.inputs["Roughness"].default_value = rough
    p.inputs["Metallic"].default_value = metal
    if emit:
        p.inputs["Emission Color"].default_value = (*col, 1)
        p.inputs["Emission Strength"].default_value = emit
    if coat:
        p.inputs["Coat Weight"].default_value = coat
    if rough > 0.5 and not emit:  # very fine texture of matte plastic
        t = m.node_tree
        n1 = t.nodes.new("ShaderNodeTexNoise")
        n1.inputs["Scale"].default_value = 900
        b = t.nodes.new("ShaderNodeBump")
        b.inputs["Strength"].default_value = 0.05
        b.inputs["Distance"].default_value = 0.02
        t.links.new(n1.outputs[0], b.inputs["Height"])
        t.links.new(b.outputs[0], p.inputs["Normal"])
    return m


BODY = dict(
    ally=mat("white", (0.80, 0.79, 0.76)),
    bo=mat("slate", (0.095, 0.125, 0.175)),
    eve=mat("orange", (0.86, 0.23, 0.045)),
)
INNER = mat("inner", (0.42, 0.44, 0.47))
BLACK = mat("black", (0.012, 0.012, 0.014), 0.38)
GLASS = mat("glass", (0.004, 0.004, 0.005), 0.32)
FOOT = mat("foot", (0.02, 0.02, 0.022), 0.6)
EYE = mat("eye", (1, 1, 1), emit=3.2)
CYAN = mat("cyan", (0.10, 0.72, 0.92), emit=1.7)
TRAY = mat("tray", (0.05, 0.05, 0.055), 0.6)
SILVER, WHITE = mat("silver", (0.75, 0.75, 0.78), 0.2, 1), mat("plug", (0.8, 0.8, 0.78), 0.5)
PART = dict(
    servo=mat("servo", (0.03, 0.13, 0.62), 0.35),
    battery_plug=WHITE,
    battery=mat("battery", (0.62, 0.63, 0.66), 0.35, 0.3),
    charger=mat("charger", (0.02, 0.10, 0.42), 0.45),
    booster=mat("booster", (0.02, 0.07, 0.25), 0.45),
    on_board_R=mat("res", (0.72, 0.55, 0.33), 0.5),
    on_board_POWER=WHITE,
    on_board_SPEAKER=WHITE,
    on_board_C1=mat("can", (0.02, 0.04, 0.16), 0.35),
    on_board_C=mat("disc", (0.80, 0.33, 0.04), 0.4),
    on_board=BLACK,
    board=mat("board", (0.03, 0.26, 0.09), 0.5),
    brain=mat("brain", (0.02, 0.02, 0.025), 0.4),
    speaker=mat("spk", (0.05, 0.05, 0.05), 0.4),
    switch=mat("sw", (0.03, 0.03, 0.035), 0.4),
    screw=SILVER,
    screenparts=mat("sp", (0.03, 0.08, 0.3), 0.5),
    screen=GLASS,
    light=mat("led", (0.85, 0.85, 0.8), 0.5),
    touch=mat("touch", (0.6, 0.05, 0.06), 0.45),
    magnet=SILVER,
    hall=mat("hall", (0.02, 0.02, 0.02), 0.4),
    arm=WHITE,
)


def load(f, m, M, shift=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=f)
    o = bpy.context.object
    me = o.data
    for v in me.vertices:
        x, y, z = v.co
        v.co = (x + shift[0], -(z + shift[2]), y + shift[1])
    import bmesh

    b = bmesh.new()
    b.from_mesh(me)
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=0.002)
    b.to_mesh(me)
    b.free()
    me.shade_smooth()
    me.set_sharp_from_angle(angle=0.5)
    me.materials.clear()
    me.materials.append(m)
    o.matrix_world = M
    return o


def shape(pts, y, m, M):
    me = bpy.data.meshes.new("e")
    me.from_pydata([(p[0], y, p[1]) for p in pts], [], [tuple(range(len(pts)))])
    me.materials.append(m)
    o = bpy.data.objects.new("e", me)
    sc.collection.objects.link(o)
    o.matrix_world = M


def rrect(cx, cy, w, h, r, flat=False):
    P = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        rr = 0.4 if flat and qy > 0 else r
        P += [
            (
                cx + qx * (w / 2 - rr) + rr * math.cos(math.radians(a0 + t)),
                cy + qy * (h / 2 - rr) + rr * math.sin(math.radians(a0 + t)),
            )
            for t in range(0, 91, 10)
        ]
    return P


EYES = dict(
    ally=[(-7.6, 78.5, 5.2, 9.2, 2.5, False), (7.6, 78.5, 5.2, 9.2, 2.5, False)],
    bo=[(-16, 49.5, 11.5, 6.4, 5.4, True), (16, 49.5, 11.5, 6.4, 5.4, True)],
    eve=[(-5.6, 42.8, 4.4, 7.6, 2.1, False), (5.6, 42.8, 4.4, 7.6, 2.1, False)],
)
ZF = dict(ally=30, bo=30, eve=30)


def bot(n, x=0, y=0, turn=0, mode="closed", eyes=None):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    for f in sorted(glob.glob(str(ROOT / f"build/asm/{n}__*.stl"))):
        _, w, k = os.path.basename(f)[:-4].split("__")
        part = k.startswith("part_")
        q = k[5:] if part else k
        s = (0, 0, 0)
        if (
            mode == "closed"
            and (
                part
                and not q.startswith(("screen", "switch", "charger", "speaker"))
                or q.startswith(("clip", "hall", "screenparts", "door", "lock"))
            )
            and not (part and q.startswith("screw_cover"))
        ):
            continue
        if mode == "rack" and (w != "rack" or q.startswith(("cable", "screw_cover"))):
            continue
        if q.startswith("charger") and mode == "closed":
            load(f, PART["magnet"], M, s)
            continue  # only its metal socket shows
        m = (
            next(v for kk, v in PART.items() if q.startswith(kk))
            if part
            else (
                CYAN
                if k == "lens"
                else (
                    BLACK
                    if k == "visor"
                    else FOOT if k == "foot" else TRAY if q.startswith(("clip", "hall", "door", "lock")) else BODY[n]
                )
            )
        )
        load(f, m, M, s)
    if mode == "closed":
        for e in eyes or EYES[n]:
            shape(rrect(e[0], e[1], *e[2:]), -(ZF[n] - 1.25 + 0.03), EYE, M)


def area(loc, tgt, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA")
    l.size = size
    l.energy = power
    l.color = col
    o = bpy.data.objects.new("a", l)
    sc.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


def cam(loc, tgt, lens):
    c = bpy.data.cameras.new("c")
    c.lens = lens
    c.clip_end = 5000
    o = bpy.data.objects.new("c", c)
    sc.collection.objects.link(o)
    sc.camera = o
    o.location = loc
    o.rotation_euler = (Vector(tgt) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()


# paper sweep
N = 24
prof = (
    [(-1500, 0), (260, 0)]
    + [(260 + 260 * math.sin(t * math.pi / 2 / N), 260 - 260 * math.cos(t * math.pi / 2 / N)) for t in range(1, N + 1)]
    + [(520, 1800)]
)
if scene in ("inside", "back"):
    prof = [(p[0] + (160 if p[0] >= 260 else 0), p[1]) for p in prof]
me = bpy.data.meshes.new("s")
V = [(x, y, z) for y, z in prof for x in (-2200, 2200)]
me.from_pydata(V, [], [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(len(prof) - 1)])
me.shade_smooth()
me.materials.append(mat("paper", (0.53, 0.55, 0.57), 0.9))
o = bpy.data.objects.new("s", me)
sc.collection.objects.link(o)
w = bpy.data.worlds.new("w")
sc.world = w
w.use_nodes = True
w.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.8, 0.86, 1)
w.node_tree.nodes["Background"].inputs[1].default_value = 0.38
sc.render.resolution_x, sc.render.resolution_y = 1200, 641
area((-330, -330, 420), (0, 0, 40), 260, 5.2e6, (1, 0.97, 0.93))
area((420, -240, 260), (0, 0, 40), 300, 1.7e6, (0.9, 0.95, 1))
area((60, 240, 420), (0, 0, 50), 220, 2.4e6)
if scene == "group":
    bot("ally", -80, 12, 6)
    bot("bo", 80, 14, -7)
    bot("eve", -7, -44, 2)
    cam((14, -690, 140), (6, 0, 52), 80)
elif scene == "back":
    bot("ally", 104, 0, 172)
    bot("bo", -6, 0, 180)
    bot("eve", -110, 0, 188)
    cam((-4, -700, 130), (-3, 0, 52), 80)
elif scene == "inside":
    bot("eve", -62, 0, -38, "rack")
    bot("eve", 52, 0, 142, "rack")
    cam((0, -560, 200), (-4, 0, 38), 90)
elif scene == "fit_test":
    bpy.ops.wm.stl_import(filepath=str(ROOT / "hardware/stl/common/fit_test.stl"))
    o = bpy.context.object
    o.data.shade_smooth()
    o.data.set_sharp_from_angle(angle=0.5)
    o.data.materials.append(BODY["ally"])
    cam((-24, -205, 200), (0, -9, 0), 70)
r = sc.render
r.engine = "CYCLES"
c = sc.cycles
c.samples = spp
c.use_denoising = True
c.device = "CPU"
c.max_bounces = 6
r.threads_mode = "FIXED"
r.threads = int(os.environ.get("THREADS", "5"))
sc.view_settings.view_transform = "AgX"
sc.view_settings.look = "AgX - Medium High Contrast"
sc.view_settings.exposure = float(os.environ.get("EXPO", "-0.9"))
r.filepath = os.path.abspath(out)
r.image_settings.file_format = "PNG"
if len(a) > 3:
    r.resolution_percentage = int(a[3])
bpy.ops.render.render(write_still=True)
