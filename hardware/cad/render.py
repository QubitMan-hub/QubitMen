"""Studio pictures of the real CAD.  blender -b -P render.py -- <scene> <out.png> [samples]   scenes: group, lineup, back, inside, exploded, fit_test"""
import bpy, sys, glob, os, math, pathlib
from mathutils import Vector, Matrix
a = sys.argv[sys.argv.index("--")+1:]; scene, out, spp = a[0], a[1], int(a[2]) if len(a) > 2 else 96
ROOT = pathlib.Path(__file__).resolve().parent.parent.parent
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(n, col, rough=.55, metal=0, emit=0, coat=0):
    m = bpy.data.materials.new(n); m.use_nodes = True; p = m.node_tree.nodes["Principled BSDF"]; p.inputs["Base Color"].default_value = (*col, 1); p.inputs["Roughness"].default_value = rough; p.inputs["Metallic"].default_value = metal
    if emit: p.inputs["Emission Color"].default_value = (*col, 1); p.inputs["Emission Strength"].default_value = emit
    if coat: p.inputs["Coat Weight"].default_value = coat
    if rough > .5 and not emit:     # very fine texture of matte plastic
        t = m.node_tree; n1 = t.nodes.new("ShaderNodeTexNoise"); n1.inputs["Scale"].default_value = 900; b = t.nodes.new("ShaderNodeBump"); b.inputs["Strength"].default_value = .05; b.inputs["Distance"].default_value = .02
        t.links.new(n1.outputs[0], b.inputs["Height"]); t.links.new(b.outputs[0], p.inputs["Normal"])
    return m
BODY = dict(ally=mat("white", (.80, .79, .76)), bo=mat("slate", (.095, .125, .175)), eve=mat("orange", (.86, .23, .045)))
INNER = mat("inner", (.42, .44, .47)); BLACK = mat("black", (.012, .012, .014), .38); GLASS = mat("glass", (.004, .004, .005), .32); FOOT = mat("foot", (.02, .02, .022), .6); EYE = mat("eye", (1, 1, 1), emit=3.2); CYAN = mat("cyan", (.10, .72, .92), emit=1.7); TRAY = mat("tray", (.05, .05, .055), .6)
PART = dict(servo=mat("servo", (.03, .13, .62), .35), battery=mat("battery", (.62, .63, .66), .35, .3), charger=mat("charger", (.55, .05, .04), .45), booster=mat("booster", (.02, .24, .36), .45), main_board=mat("board", (.03, .26, .09), .5), capacitor=mat("cap", (.03, .03, .04), .35), speaker=mat("spk", (.05, .05, .05), .4), switch=mat("sw", (.07, .07, .08), .4), screenparts=mat("sp", (.03, .08, .3), .5), screen=GLASS, light=mat("led", (.85, .85, .8), .5), touch=mat("touch", (.6, .05, .06), .45), magnet=mat("mag", (.75, .75, .78), .2, 1), hall=mat("hall", (.02, .02, .02), .4), arm=mat("arm", (.8, .8, .78), .5))
def load(f, m, M, shift=(0, 0, 0)):
    bpy.ops.wm.stl_import(filepath=f); o = bpy.context.object; me = o.data
    for v in me.vertices: x, y, z = v.co; v.co = (x+shift[0], -(z+shift[2]), y+shift[1])
    import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=.002); b.to_mesh(me); b.free()
    me.shade_smooth(); me.set_sharp_from_angle(angle=.5); me.materials.clear(); me.materials.append(m); o.matrix_world = M; return o
def shape(pts, y, m, M):
    me = bpy.data.meshes.new("e"); me.from_pydata([(p[0], y, p[1]) for p in pts], [], [tuple(range(len(pts)))]); me.materials.append(m); o = bpy.data.objects.new("e", me); sc.collection.objects.link(o); o.matrix_world = M
def rrect(cx, cy, w, h, r, flat=False):
    P = []
    for qx, qy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)):
        rr = .4 if flat and qy > 0 else r
        P += [(cx+qx*(w/2-rr)+rr*math.cos(math.radians(a0+t)), cy+qy*(h/2-rr)+rr*math.sin(math.radians(a0+t))) for t in range(0, 91, 10)]
    return P
EYES = dict(ally=[(-7.6, 74, 5.2, 9.2, 2.5, False), (7.6, 74, 5.2, 9.2, 2.5, False)], bo=[(-15, 45.0, 11, 6.2, 5.2, True), (15, 45.0, 11, 6.2, 5.2, True)], eve=[(-5.6, 37.5, 4.2, 7.4, 2.0, False), (5.6, 37.5, 4.2, 7.4, 2.0, False)])
ZF = dict(ally=27, bo=29, eve=27)
def bot(n, x=0, y=0, turn=0, mode="closed", eyes=None):
    M = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(turn), 4, "Z")
    for f in sorted(glob.glob(str(ROOT/f"build/asm/{n}__*.stl"))):
        _, w, k = os.path.basename(f)[:-4].split("__"); part = k.startswith("part_"); q = k[5:] if part else k; s = (0, 0, 0)
        if mode == "closed" and (part and not q.startswith(("screen", "switch", "charger")) or q.startswith(("tray", "clip", "hall", "screenparts"))): continue
        if mode == "rack" and w != "rack": continue
        if mode == "exploded":
            s = (0, 0, dict(shell=0, rack=-92, foot=0)[w]); s = (0, 0, 34) if k == "visor" else (0, 0, 17) if part and q.startswith("screen") else (0, 0, 30) if k in ("lens",) else (0, 0, 14) if q == "light" else s
            if k == "foot": s = (0, -26, 0)
            if q == "arm": s = (0, -14, 0)
            if k == "cover": s = (0, 0, -92)
            if k == "tray": s = (0, 0, -66)
            if q == "battery": s = (0, 0, -50)
            if q.startswith(("clip", "touch", "magnet", "hall")): continue
            s = (s[0], s[1]+34, s[2])      # lift everything, so the foot is not under the table
        if q.startswith("charger") and mode == "closed": load(f, PART["magnet"], M, s); continue   # only its metal socket shows
        m = (next(v for kk, v in PART.items() if q.startswith(kk)) if part else CYAN if k == "lens" else BLACK if k == "visor" else FOOT if k == "foot" else TRAY if q.startswith(("tray", "clip", "hall")) else BODY[n])
        load(f, m, M, s)
    if mode in ("closed", "exploded"):
        for e in (eyes or EYES[n]): shape(rrect(e[0], e[1] + (34 if mode == "exploded" else 0), *e[2:]), -(ZF[n]-1.25+.03 + (17 if mode == "exploded" else 0)), EYE, M)
def area(loc, tgt, size, power, col=(1, 1, 1)):
    l = bpy.data.lights.new("a", "AREA"); l.size = size; l.energy = power; l.color = col; o = bpy.data.objects.new("a", l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
def cam(loc, tgt, lens):
    c = bpy.data.cameras.new("c"); c.lens = lens; c.clip_end = 5000; o = bpy.data.objects.new("c", c); sc.collection.objects.link(o); sc.camera = o; o.location = loc; o.rotation_euler = (Vector(tgt)-Vector(loc)).to_track_quat("-Z", "Y").to_euler()
# paper sweep
N = 24; prof = [(-1500, 0), (260, 0)] + [(260+260*math.sin(t*math.pi/2/N), 260-260*math.cos(t*math.pi/2/N)) for t in range(1, N+1)] + [(520, 1800)]
if scene in ("exploded", "inside", "back"): prof = [(p[0]+(160 if p[0] >= 260 else 0), p[1]) for p in prof]
me = bpy.data.meshes.new("s"); V = [(x, y, z) for y, z in prof for x in (-2200, 2200)]; me.from_pydata(V, [], [(2*i, 2*i+1, 2*i+3, 2*i+2) for i in range(len(prof)-1)]); me.shade_smooth(); me.materials.append(mat("paper", (.53, .55, .57), .9)); o = bpy.data.objects.new("s", me); sc.collection.objects.link(o)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (.75, .8, .86, 1); w.node_tree.nodes["Background"].inputs[1].default_value = .38
sc.render.resolution_x, sc.render.resolution_y = 1200, 641
area((-330, -330, 420), (0, 0, 40), 260, 5.2e6, (1, .97, .93)); area((420, -240, 260), (0, 0, 40), 300, 1.7e6, (.9, .95, 1)); area((60, 240, 420), (0, 0, 50), 220, 2.4e6)
if scene == "group":
    bot("ally", -58, 18, 7); bot("bo", 56, 26, -9); bot("eve", 2, -50, 3); cam((14, -560, 128), (4, 0, 44), 78)
elif scene == "lineup":
    bot("ally", -98, 0, 2); bot("bo", 8, 0, 0); bot("eve", 106, 0, -4, eyes=[(-5.6, 37.5, 7.2, 2.6, 1.2, False), (5.6, 37.5, 7.2, 2.6, 1.2, False)]); cam((4, -640, 92), (4, 0, 50), 80)
elif scene == "back":
    bot("ally", 96, 0, 172); bot("bo", -6, 0, 180); bot("eve", -102, 0, 188); cam((-4, -640, 120), (-3, 0, 48), 82)
elif scene == "inside":
    bot("eve", -62, 0, -38, "rack"); bot("eve", 52, 0, 142, "rack"); cam((0, -520, 190), (-4, 0, 34), 92)
elif scene == "exploded":
    bot("ally", 0, 0, 52, "exploded"); cam((-76, -760, 215), (-27, 0, 66), 80)
elif scene == "fit_test":
    bpy.ops.wm.stl_import(filepath=str(ROOT/"hardware/stl/common/fit_test.stl")); o = bpy.context.object; o.data.shade_smooth(); o.data.set_sharp_from_angle(angle=.5); o.data.materials.append(BODY["ally"]); cam((-24, -205, 200), (0, -9, 0), 70)
r = sc.render; r.engine = "CYCLES"; c = sc.cycles; c.samples = spp; c.use_denoising = True; c.device = "CPU"; c.max_bounces = 6; r.threads_mode = "FIXED"; r.threads = int(os.environ.get("THREADS", "5")); sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"; sc.view_settings.exposure = float(os.environ.get("EXPO", "0")); r.filepath = os.path.abspath(out); r.image_settings.file_format = "PNG"
if len(a) > 3: r.resolution_percentage = int(a[3])
bpy.ops.render.render(write_still=True)
