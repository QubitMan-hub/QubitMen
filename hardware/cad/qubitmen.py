"""QubitMen: parametric CAD for the three bots (build123d). All sizes in mm.

x = right, y = up from the table, z = toward the viewer (the face).
Each bot is a SHELL (open at the back) that a BACK COVER closes. The cover carries one rack
that is identical in all three bots, so there is only one assembly to learn.

Run:  python qubitmen.py          -> writes ../stl (print orientation), ../step and ../../build/asm
"""
import sys, math, pathlib
from build123d import *

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent

# ---------- the three bodies (outside width, height, depth) ----------
BOTS = {
    "ally": dict(W=64, H=102, D=54, r=18, f=13, visor=(74.0, 21.8, 17.5, 9.5), screens=[(0, 74.0, "1.3")],
                 lens=(29.0, 9.4, 3.5), magnets=[1], halls=[1], foot=(44, 40, 12), belly=("front", 0, 45.5)),
    "bo":   dict(W=98, H=68, D=58, r=18, f=13, visor=(45.5, 33.5, 15.5, 9.5), screens=[(-15, 45.5, "0.96"), (15, 45.5, "0.96")],
                 lens=(18.6, 8.8, 5.0), magnets=[-1, 1], halls=[-1, 1], foot=(68, 42, 12), belly=("front", 17.5, 19.6)),
    "eve":  dict(W=56, H=57, D=54, r=15, f=11, visor=(37.3, 18.2, 12.0, 7.4), screens=[(0, 37.5, "0.96")],
                 lens=(14.4, 7.0, 2.6), magnets=[-1, 1], halls=[], foot=(38, 36, 10), belly=("side", 1, 42.4)),
}
# ---------- shared sizes ----------
Y0 = 5.0            # underside of the body above the table
T = 2.0             # wall
LID = 3.0           # back cover thickness
FIT = 0.3           # clearance per side for parts that slide together
PILOT = 1.8         # hole for an M2 self-tapping screw in PLA (check with the fit test)
MAG_Y = 31.0        # all magnets sit at this height, so any two bots meet face to face
# screens: board w, h, thickness | glass w, h, thickness | lit area w, h | lit centre above board centre
OLED = {"1.3": (35.4, 33.5, 1.2, 34.5, 23.0, 1.5, 29.42, 14.70, 2.05),
        "0.96": (27.3, 27.8, 1.2, 26.4, 17.6, 1.5, 21.74, 10.86, 1.60)}
VT, LIP = 2.6, 1.25  # depth of the visor seat, and how far the glass sits behind the body's front
VIN = 0.3            # the visor face is flat and sits this much inside the body, so it prints face down
# rack (heights above the table)
YM = 11.0                       # servo's main case face; the shaft points down
HORN = 9.3                      # MEASURE on your servo: from that case face to the outer face of the pushed-on arm (8.3 to 9.3)
BAY = (-17.7, 6.4)              # servo opening: the case is 22.5 long, the rest lets its folded cable pass
S1 = (YM + 6.9, YM + 11.4)      # servo shelf, sits on top of the servo's ears
S2 = (35.2, 37.0)               # floor of the main-board bay
S3 = (45.4, 47.2)               # charger shelf
LF, RF = (-21.7, -19.7), (8.9, 10.9)   # left and right side plates
FRONT = (6.6, 8.0)              # front plate of the rack, behind the battery
PORT_Y = 50.5                   # centre of the USB-C charging port
SW_Y, SPK_Y = 13.2, 29.3        # switch and speaker, both on the centre line of the back

CLIP = 2.4                      # screen clip: an M2x6 screw then goes 3.6 mm into its 3.9 mm hole

# ---------- small helpers ----------
def box(x0, x1, y0, y1, z0, z1): return Pos((x0+x1)/2, (y0+y1)/2, (z0+z1)/2) * Box(x1-x0, y1-y0, z1-z0)
def rr(w, h, r, cx, cy, z0, z1): return extrude(Plane.XY.offset(z0) * Pos(cx, cy) * RectangleRounded(w, h, r), z1 - z0)
def cz(x, y, r, z0, z1): return Pos(x, y, (z0+z1)/2) * Cylinder(r, z1 - z0)
def cx(x0, x1, y, z, r): return Pos((x0+x1)/2, y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0))
def cy(x, z, r, y0, y1): return Pos(x, (y0+y1)/2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)
def prism_yz(pts, x0, x1):      # polygon in (z, y), extruded along x
    return extrude(Plane(origin=(x0, 0, 0), x_dir=(0, 0, 1), z_dir=(-1, 0, 0)) * Polygon(*pts, align=None), -(x1 - x0))
def front_edges(s): return s.faces().sort_by(Axis.Z)[-1].edges()
def back_edges(s): return s.faces().sort_by(Axis.Z)[0].edges()
def clean(s):
    s = s.clean() if hasattr(s, "clean") else s
    return s

class Bot:
    def __init__(b, name):
        b.name = name; b.__dict__.update(BOTS[name]); b.cy = Y0 + b.H/2; b.zf = b.D/2; b.zb = -b.D/2; b.zi = b.zb + LID
        b.top = Y0 + b.H
        # solid outside and hollow inside
        s = rr(b.W, b.H, b.r, 0, b.cy, b.zi, b.zf); b.outer = fillet(front_edges(s), b.f)
        c = rr(b.W-2*T, b.H-2*T, b.r-T, 0, b.cy, b.zb-1, b.zf-T); b.inner = fillet(front_edges(c), b.f-T)
        k = b.r - T - 2.2; a = math.radians(50); gx, gy = b.W/2 - b.r, b.H/2 - b.r
        b.posts = [(sx*(gx + k*math.cos(a)), b.cy + sy*(gy + k*math.sin(a))) for sx in (-1, 1) for sy in (-1, 1)]
        # screens
        b.scr = []
        for x, eye, kind in b.screens:
            pw, ph, pt, gw, gh, gt, lw, lh, off = OLED[kind]
            b.scr.append(dict(x=x, eye=eye, yc=eye-off, pw=pw, ph=ph, pt=pt, gw=gw, gh=gh, gt=gt, lw=lw, lh=lh,
                              zg=b.zf-LIP, zp=b.zf-LIP-gt))
        vy, hw, hh, cr = b.visor
        if name == "bo": b.clips = [(-32.6, 43.9, 0), (32.6, 43.9, 180), (0, 61.8, -90)]
        else:
            e = b.scr[0]["pw"]/2 + 4.0; b.clips = [(-e, b.scr[0]["yc"], 0), (e, b.scr[0]["yc"], 180)]
        # belly light: seat plane, tube end
        ly, dia, skirt = b.lens
        def surf(y):            # depth of the front surface at height y on the centre line
            d = (Y0 + b.f) - y; return b.zf - (b.f - math.sqrt(b.f**2 - d*d) if d > 0 else 0)
        b.zlow = surf(ly - dia/2); b.zseat = min(b.zf - 1.5, surf(ly - 5.4) - 1.0)
        b.led_z = b.zseat - 0.8 - skirt                     # front face of the LED board
        b.cup_end = b.led_z - 2.9

    # ------------------------------------------------ shell
    def shell(b):
        vy, hw, hh, cr = b.visor; ly, dia, skirt = b.lens; zf = b.zf
        s = b.outer - b.inner
        add = rr(2*hw+3, 2*hh+3, cr+1.5, 0, vy, zf-VT-1.5, zf-T+.2)                     # ledge that the visor is glued to
        for x, y, _ in b.clips: add += cz(x, y, 3.0, zf-7.0, zf-T+.2)                   # screw posts for the screen clips
        add += cz(0, ly, 6.7, b.cup_end, max(b.zseat+.6, zf-T+.3))                                    # tube around the belly light
        for x, y in b.posts: add += cz(x, y, 2.8, b.zi, b.zi+13)                        # screw posts for the back cover
        for x, y in b.posts:                                                            # tie each post to its corner
            sx, sy = math.copysign(1, x), math.copysign(1, y-b.cy); add += box(*sorted((x, x+sx*6)), *sorted((y, y+sy*6)), b.zi, b.zi+13)
        for sg in b.magnets:                                                            # magnet pads with a 45 degree skirt
            e = b.W/2 - 4.2; k = Pos(sg*(e + 1.3), MAG_Y, 0) * Rot(0, 90*sg, 0)
            add += k * Cylinder(5.6, 2.6) + (k * Cone(5.6, 8.2, 2.6) & box(-60, 60, MAG_Y-5.3, MAG_Y+5.3, -9, 0))
        add &= b.outer
        s += add
        # openings
        s -= rr(2*hw, 2*hh, cr, 0, vy, zf-VT, zf+1)                                      # visor seat
        for q in b.scr: s -= box(q["x"]-q["pw"]/2-.5, q["x"]+q["pw"]/2+.5, q["yc"]-q["ph"]/2-.5, q["yc"]+q["ph"]/2+(1.5 if b.name == "eve" else .5), zf-12, zf-VT+.01)
        s -= rr(2*hw-6, min(2*hh-6, 26), max(cr-3, 2), 0, vy, zf-VT-3, zf-VT+.1)
        for x, y, _ in b.clips: s -= cz(x, y, PILOT/2, zf-8, zf-VT-.5)
        s -= cz(0, ly, dia/2, 0, zf+1) & box(-9, 9, ly-9, ly+9, b.zseat-.1, zf+1)       # light window
        s -= cz(0, ly, 5.3, b.cup_end-1, b.zseat)
        s -= box(-9, 9, ly-1.8, ly+1.8, b.cup_end-1, b.led_z-.6)                        # the light's wires leave sideways here
        for x, y in b.posts: s -= cz(x, y, PILOT/2, b.zi-1, b.zi+9.5)
        for sg in b.magnets: s -= cx(*sorted((sg*(b.W/2-6), sg*(b.W/2-.9))), MAG_Y, 0, 4.15) + (Pos(sg*(b.W/2-3.45), MAG_Y, 0) * Rot(45, 0, 0) * Box(5.1, 8.3, 8.3) & box(-60, 60, MAG_Y-5, MAG_Y+5, 0, 4.5))   # 45 degree roof again
        # floor: hole for the servo arm hub and a slot so the shaft can slide in from behind
        s -= cy(0, 0, 4.6, Y0-1, Y0+T+.5); s -= box(-2.8, 2.8, Y0-1, Y0+T+.5, b.zb-1, 0)
        s -= Pos(0, Y0+T/2, 0) * Rot(0, 45, 0) * Box(9.2, T+1.5, 9.2) & box(-9, 9, 0, Y0+T+1, 0, 5.1)   # 45 degree roof: prints without support
        s -= box(-9.5, 6.5, Y0+T-.5, Y0+T+.1, b.zb-1, 6.5)                              # room under the servo's gear boss
        # touch pads: thinner wall (1.2 mm) where the finger goes
        s -= box(-8, 8, b.top-T-.1, b.top-T+.8, -6, 6)
        side, a, y = b.belly
        if side == "front":
            if b.name == "bo":
                pad = box(a-9.2, a+9.2, y-7.2, y+7.2, zf-T-1.2, zf) & b.outer; s += pad - box(a-20, a+20, y-20, y+20, zf-T+.05, zf+1)
                s -= box(a-8, a+8, y-6, y+6, zf-T-1.3, zf-T+.05)
            else: s -= box(a-8, a+8, y-6, y+6, zf-T-.1, zf-T+.8)
        else: s -= box(b.W/2-T-.1, b.W/2-T+.8, y-6, y+6, -8, 8)
        return clean(s)

    # ------------------------------------------------ back cover with the rack
    def cover(b):
        zi, zb = b.zi, b.zb
        c = chamfer(back_edges(rr(b.W, b.H, b.r, 0, b.cy, zb, zi)), 1.5)
        lip = rr(b.W-2*T-2*FIT, b.H-2*T-2*FIT, b.r-T-FIT, 0, b.cy, zi-.2, zi+2.2) - rr(b.W-2*T-2*FIT-2.8, b.H-2*T-2*FIT-2.8, b.r-T-FIT-1.4, 0, b.cy, zi-1, zi+3)
        for x, y in b.posts: lip -= cz(x, y, 3.3, zi-1, zi+3) ; lip -= box(*sorted((x, x+math.copysign(8, x))), *sorted((y, y+math.copysign(8, y-b.cy))), zi-1, zi+3)
        lip -= box(-3.4, 3.4, 0, Y0+T+3, zi-1, zi+3)
        for q in b.magnets: lip -= box(*sorted((q*(b.W/2-6), q*b.W/2)), MAG_Y-9, MAG_Y+9, zi-1, zi+3)   # let the magnet pads pass
        c += lip
        z0 = zi - .3
        # shelves and side plates
        s1 = box(LF[0], RF[1], *S1, z0, FRONT[1]) - box(*BAY, S1[0]-1, S1[1]+1, -6.4, FRONT[0])
        for x in (-5.4-13.8, -5.4+13.8): s1 -= cy(x, 0, PILOT/2-.05, S1[0]-1, S1[1]+1)
        s2 = box(LF[0], RF[1], *S2, z0, FRONT[1]); s3 = box(LF[0], RF[1], *S3, z0, FRONT[1])
        lf = box(*LF, S1[0], S3[1], z0, FRONT[1]); rf = box(*RF, S1[0], S3[1]+2.6, z0, FRONT[1])
        fr = box(LF[0], RF[1], S1[0], S2[1], *FRONT)
        rack = s1 + s2 + s3 + lf + rf + fr
        # battery tray screws, on the left side plate, with a 45 degree start
        for y in (26.3, 32.3): rack += cz(-19.9, y, 2.6, 1.5, FRONT[1]) + Pos(-19.9, y, .2) * Cone(.6, 2.6, 2.6)
        rack -= box(*BAY, S1[1]-.1, S2[0]+.01, -6.4, FRONT[0])                         # keep the servo's space clear
        for y in (26.3, 32.3): rack -= cz(-19.9, y, PILOT/2, 1.0, 9)
        # charger guides and stop
        rack += box(-10.9, -8.9, S3[1]-.1, S3[1]+2.6, z0, FRONT[1])
        stop = zi + 29.8; rack += box(-10.9, RF[1], S3[1]-.1, S3[1]+2.2, stop, min(stop+1.8, FRONT[1]))
        # windows for wires
        rack -= box(RF[0]-.1, RF[1]+.1, 25.2, 34.6, -4.5, 5.0)                          # servo cable leaves here
        rack -= box(LF[0]-.1, LF[1]+.1, 25.5, 34.0, zi+5, zi+13)
        for s in (S1, S2, S3): rack -= box(-19.6, -11.0, s[0]-.1, s[1]+.1, zi, zi+6)
        rack -= box(LF[0]-.1, LF[1]+.1, 38.5, 44.5, zi+5, zi+14)
        c += rack
        # key that fills the floor slot behind the shaft
        c += box(-2.4, 2.4, Y0+.15, 9.4, z0, -6.9)
        # speaker ring and grille
        c += cz(0, SPK_Y, 6.4, z0, zi+3.2) - cz(0, SPK_Y, 5.25, zi, zi+4)
        for i in range(6): c -= cz(3*math.cos(i*math.pi/3), SPK_Y + 3*math.sin(i*math.pi/3), .75, zb-1, zi+.1)
        c -= cz(0, SPK_Y, .75, zb-1, zi+.1)
        # USB-C port: outside pocket so any plug seats fully, 1 mm web, slot
        c -= rr(13.7, 7.8, 3.89, 0, PORT_Y, zb-1, zb+2.0); c -= rr(9.7, 4.0, 1.99, 0, PORT_Y, zb-1, zi+.5)
        # power switch (SS-12F15): same pill shape, knob slot, two screws
        c -= rr(23, 7.8, 3.89, 0, SW_Y, zb-1, zb+1.5); c -= rr(7.2, 3.8, .6, 0, SW_Y, zb-1, zi+.5)
        for x in (-7.5, 7.5): c -= cz(x, SW_Y, 1.15, zb-1, zi+.5)
        # vents above the charger
        for x in (-6, 0, 6): c -= rr(4.4, 1.5, .74, x, 56.2, zb-1, zi+3)
        # cover screws: sunk heads
        for x, y in b.posts: c -= cz(x, y, 1.2, zb-1, zi+3); c -= cz(x, y, 2.4, zb-1, zb+1.5)
        # name
        pl = Plane(origin=(0, 40.6, zb), x_dir=(-1, 0, 0), z_dir=(0, 0, -1))
        c -= extrude(pl * Text(b.name.upper(), font_size=8.0, font="Arial", font_style=FontStyle.BOLD), -.5)
        return clean(c)

    # ------------------------------------------------ small parts
    def visorp(b):
        vy, hw, hh, cr = b.visor; zf = b.zf
        v = chamfer(front_edges(rr(2*hw-.4, 2*hh-.4, cr-.2, 0, vy, zf-VT+.05, zf-VIN)), .35)
        for q in b.scr:
            v -= box(q["x"]-q["gw"]/2-.4, q["x"]+q["gw"]/2+.4, q["yc"]-q["gh"]/2-.4, q["yc"]+q["gh"]/2+.4, zf-VT-1, zf-LIP)
            w, h = q["lw"]+1.0, q["lh"]+1.0
            v -= box(q["x"]-w/2, q["x"]+w/2, q["eye"]-h/2, q["eye"]+h/2, zf-LIP-1, zf+1)
            v -= extrude(Plane.XY.offset(zf-VIN-.6) * Pos(q["x"], q["eye"]) * Rectangle(w, h), 1.2, taper=-45)
        return clean(v)
    def lensp(b):
        ly, dia, skirt = b.lens
        p = cz(0, ly, dia/2-.15, b.zseat-.1, b.zlow-.05) + cz(0, ly, 5.15, b.led_z, b.zseat-.05)
        p -= cz(0, ly, 4.0, b.led_z-1, b.zseat-.85); p -= cz(0, ly, dia/2-1.0, b.led_z-1, b.zlow-.95)
        p -= box(-.6, .6, ly-6, ly-3.5, b.led_z-1, b.led_z+1.0)                         # notch = bottom, so it goes in the right way up
        return clean(p)
    def tray(b):
        z = FRONT[1] + .1; w = 16.6; y0, y1 = 7.9, 53.9
        t = box(-w, w, y0, y1, z, z+1.2) + (box(-w, w, y0, y1, z, z+7.6) - box(-w+1.2, w-1.2, y0+1.2, y1+1, z-1, z+9))
        for sx in (-1, 1): t += box(*sorted((sx*w, sx*(w-5))), y1-1.2, y1, z, z+7.6)     # corners at the top, gap for the leads
        t += box(-22.4, -w+.1, 23.3, 35.3, z, z+3.0)
        for y in (26.3, 32.3): t -= cz(-19.9, y, 1.25, z-1, z+4)
        return clean(t)
    def footp(b):
        w, d, r = b.foot; top = Y0 - .4; bot = .8
        pl = Plane(origin=(0, bot, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)); f = extrude(pl * RectangleRounded(w, d, r), top - bot)
        f = chamfer(f.faces().sort_by(Axis.Y)[-1].edges(), .8); f = chamfer(f.faces().sort_by(Axis.Y)[0].edges(), .4)
        R = min(b.W/2 - b.r, b.D/2 - b.f) - .5
        f += cy(0, 0, R, top-.1, top+.2) - cy(0, 0, R-2, top-1, top+1)                   # low ring the body glides on
        arm = Polygon((-16.4, -2.3), (0, -3.15), (16.4, -2.3), (16.4, 2.3), (0, 3.15), (-16.4, 2.3), align=None)
        f -= extrude(Plane(origin=(0, YM-HORN, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * arm, 5); f -= cy(0, 0, 3.8, YM-HORN, 9)
        f -= cy(0, 0, 3.25, 0, 9)                                                       # reach the servo screw from below
        for x in (-w/2+8, w/2-8):
            for z in (-d/2+8, d/2-8): f -= cy(x, z, 5.2, bot-1, bot+.7)                 # 10 mm felt pads
        return clean(f)

def clip():       # holds a screen by the edge of its board; lies flat, toe up
    c = box(-3, 5.6, -4.5, 4.5, 0, CLIP) + box(4.2, 5.6, -4.5, 4.5, 0, CLIP + 2.8)
    return clean(c - cz(0, 0, 1.25, -1, 4))
def hall_holder():  # glued on a magnet pad; keeps the sensor 7.5 mm behind the magnet, on its axis. Built along +z, magnet side at 0
    h = Pos(0, 0, 4.5) * Cylinder(5.2, 9.0)
    return clean(h - box(-2.2, 2.2, -1.7, 6, 7.5-.95, 7.5+.95))
def charger_wedge():  # pushed between the charger board and its stop, so a plug cannot push the board inward
    return extrude(Polygon((0, 0), (9, 0), (9, 1.9), (0, .7), align=None), 7)
def fit_test():   # print this first, together with one lens
    p = rr(84, 56, 4, 0, -8, 0, 2.0)
    for i, d in enumerate((1.6, 1.7, 1.8, 1.9, 2.0)):                                   # upright screw holes
        x = -34 + i*9; p += cz(x, 12, 2.8, 0, 9); p -= cz(x, 12, d/2, 1, 10); p -= extrude(Plane.XY.offset(1.6) * Pos(x, 5.5) * Text(f"{d}", font_size=4, font="Arial"), 1)
    for i, d in enumerate((8.2, 8.3, 8.5)):                                             # upright magnet pockets
        x = -33 + i*13; p += cz(x, -10, 6, 0, 4.4); p -= cz(x, -10, d/2, 1.1, 6)
    p -= rr(13.7, 7.8, 3.89, 16, -11, 1.0, 3); p -= rr(9.7, 4.0, 1.99, 16, -11, -1, 3)   # USB-C plug
    for i, t in enumerate((.6, .8, 1.0, 1.2)): x, y = 29.5+(i % 2)*7.5, -14+(i//2)*7.5; p -= box(x-3, x+3, y-3, y+3, t, 5)   # light window steps
    arm = Polygon((-16.4, -2.3), (0, -3.15), (16.4, -2.3), (16.4, 2.3), (0, 3.15), (-16.4, 2.3), align=None)
    p += rr(38, 12, 3, 21, 12, 0, 3.9); p -= extrude(Plane.XY.offset(1.8) * Pos(21, 12) * arm, 5); p -= cz(21, 12, 3.8, 1.8, 9); p -= cz(21, 12, 3.25, -1, 9)
    # the same holes lying on their side, as the real parts print them: one magnet pocket and four screw holes
    p += box(-40, 14, -31, -25, 0, 12.5)
    p -= cy(-33, 6.5, 4.15, -31.1, -25.9) + (Pos(-33, -28.5, 6.5) * Rot(0, 45, 0) * Box(8.3, 5.2, 8.3) & box(-39, -27, -31.1, -25.9, 6.5, 11.0))
    for i, d in enumerate((1.6, 1.7, 1.8, 1.9)):
        x = -21 + i*10; p -= cy(x, 6.5, d/2, -32, -24); p -= extrude(Plane.XY.offset(12.0) * Pos(x, -28) * Text(f"{d}", font_size=4, font="Arial"), 1)
    p += cz(29, -27, 7.0, 0, 6); p -= cz(29, -27, 5.3, 1.0, 9)                          # the light tube: the lens must drop in
    return clean(p)

def place_clip(b, i):
    x, y, a = b.clips[i]; return Pos(x, y, b.zf-7.0) * Rot(0, 0, a) * Pos(0, 0, -CLIP) * clip()
def place_hall(b, sg): return Pos(sg*(b.W/2-4.2), MAG_Y, 0) * (Rot(0, -90, 0) if sg > 0 else Rot(0, 90, 0)) * hall_holder()

def bought(b):    # simple stand-ins for the bought parts: (name, solid, "shell" or "rack")
    zi = b.zi; P = []; add = lambda n, s, w: P.append((n, s, w))
    for i, q in enumerate(b.scr):
        add(f"screen{i}", box(q["x"]-q["pw"]/2, q["x"]+q["pw"]/2, q["yc"]-q["ph"]/2, q["yc"]+q["ph"]/2, q["zp"]-q["pt"], q["zp"]) + box(q["x"]-q["gw"]/2, q["x"]+q["gw"]/2, q["yc"]-q["gh"]/2, q["yc"]+q["gh"]/2, q["zp"], q["zg"]), "shell")
        add(f"screenparts{i}", box(q["x"]-q["pw"]/2+3, q["x"]+q["pw"]/2-3, q["yc"]-q["ph"]/2+2, q["yc"]+q["ph"]/2-1, q["zp"]-q["pt"]-2.2, q["zp"]-q["pt"]), "shell")
    ly = b.lens[0]; add("light", cz(0, ly, 4.7, b.led_z-2.75, b.led_z), "shell")
    add("touch_head", box(-7.5, 7.5, b.top-T-2.2, b.top-T+.7, -5.5, 5.5), "shell")
    side, a, y = b.belly
    add("touch_belly", box(a-7.5, a+7.5, y-5.5, y+5.5, b.zf-T-2.4, b.zf-T+(0 if b.name == "bo" else .7)) if side == "front" else box(b.W/2-T-2.2, b.W/2-T+.7, y-5.5, y+5.5, -7.5, 7.5), "shell")
    for sg in b.magnets: add("magnet"+"LR"[sg > 0], cx(*sorted((sg*(b.W/2-.95), sg*(b.W/2-3.95))), MAG_Y, 0, 4), "shell")
    for sg in b.halls: add("hall"+"LR"[sg > 0], box(*sorted((sg*(b.W/2-4.2-6.75), sg*(b.W/2-4.2-8.25))), MAG_Y-1.5, MAG_Y+1.5, -2, 2), "shell")
    sv = box(-16.6, 5.9, YM, YM+22.7, -6.1, 6.1) + box(-21.5, 10.7, YM+4.3, YM+6.8, -6.1, 6.1) + cy(0, 0, 5.9, YM-4, YM) + cy(-6.3, 0, 2.5, YM-4, YM) + cy(0, 0, 2.4, YM-7.2, YM-4)
    add("servo", sv, "rack")
    y = YM - HORN; add("arm", extrude(Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * Polygon((-16, -2), (0, -2.9), (16, -2), (16, 2), (0, 2.9), (-16, 2), align=None), 2.0) + cy(0, 0, 3.4, y, YM-4.3) - cy(0, 0, 2.5, y+2.0, YM), "foot")
    add("charger", box(-8.7, 8.7, S3[1]+.2, S3[1]+1.8, zi+.05, zi+28.5) + box(-8.2, 8.2, S3[1]+1.8, S3[1]+4.0, zi+7, zi+27) + rr(8.94, 3.26, 1.6, 0, S3[1]+3.3, zi-1.2, zi+6.2), "rack")
    add("booster", box(RF[1]+.5, RF[1]+1.7, 14.6, 51.6, zi+1, zi+18) + box(RF[1]+1.7, RF[1]+7.4, 18, 48, zi+2, zi+17), "rack")
    add("main_board", box(-19.0, 8.0, S2[1]+.8, S2[1]+7.6, zi+.8, zi+28.8), "rack")
    add("capacitor", Pos(-6, 28.3, zi+9.5) * Rot(0, 90, 0) * Cylinder(4.1, 12), "rack")
    add("speaker", cz(0, SPK_Y, 5.0, zi+.05, zi+3.5), "rack")
    add("switch", box(-9.85, 9.85, SW_Y-2.25, SW_Y+2.25, zi+.02, zi+.4) + box(-5.25, 5.25, SW_Y-2.8, SW_Y+2.8, zi+.4, zi+5.1) + box(-3.5, 3.5, SW_Y-1, SW_Y+1, zi+5, zi+8) + box(-1.5+1.6, 1.5+1.6, SW_Y-1.5, SW_Y+1.5, zi-4, zi), "rack")
    add("battery", box(-15.2, 15.2, 9.3, 52.3, FRONT[1]+1.5, FRONT[1]+7.5), "rack")
    return P

def printed(b):   # every printed part of one bot in its final place
    p = {"shell": (b.shell(), "shell"), "cover": (b.cover(), "rack"), "visor": (b.visorp(), "shell"), "lens": (b.lensp(), "shell"), "tray": (b.tray(), "rack"), "foot": (b.footp(), "foot")}
    for i in range(len(b.clips)): p[f"clip{i}"] = (place_clip(b, i), "shell")
    for sg in b.halls: p["hallholder"+"LR"[sg > 0]] = (place_hall(b, sg), "shell")
    return p

def flat(s):      # drop a part onto the print bed, centred
    bb = s.bounding_box(); return Pos(-(bb.min.X+bb.max.X)/2, -(bb.min.Y+bb.max.Y)/2, -bb.min.Z) * s

def main():
    stl, step, asm = ROOT/"hardware/stl", ROOT/"hardware/step", ROOT/"build/asm"
    for d in (stl, step, asm): d.mkdir(parents=True, exist_ok=True)
    names = [a for a in sys.argv[1:] if a in BOTS] or list(BOTS); q = dict(tolerance=.02, angular_tolerance=.12)
    for n in names:
        b = Bot(n); parts = printed(b); (stl/n).mkdir(exist_ok=True)
        for k, (s, w) in parts.items():
            sol = s.solids(); print(f"{n:5s} {k:12s} pieces {len(sol)}  volume {s.volume/1000:6.2f} cm3  size {[round(v,1) for v in tuple(s.bounding_box().size)]}  valid {s.is_valid}")
            export_stl(s, str(asm/f"{n}__{w}__{k}.stl"), **q)
            if k.startswith(("clip", "hallholder")): continue
            export_stl(flat(Rot(90, 0, 0)*s if k == "foot" else Rot(180, 0, 0)*s if k == "visor" else Rot(0, 0, 180)*s if k == "shell" else s), str(stl/n/f"{n}_{k}.stl"), **q)
        for k, s, w in bought(b): export_stl(s, str(asm/f"{n}__{w}__part_{k}.stl"), tolerance=.05, angular_tolerance=.3)
        kids = []
        for k, (s, w) in parts.items(): s.label = k; kids.append(s)
        export_step(Compound(label=f"QubitMen {n}", children=kids), str(step/f"{n}.step"))
    if len(names) == 3 or "common" in sys.argv:
        (stl/"common").mkdir(exist_ok=True)
        for k, s in (("screen_clip", clip()), ("hall_holder", hall_holder()), ("charger_wedge", Rot(90, 0, 0)*charger_wedge()), ("fit_test", fit_test())):
            print("common", k, "pieces", len(s.solids()), f"{s.volume/1000:.2f} cm3", s.is_valid); export_stl(flat(s), str(stl/"common"/f"{k}.stl"), **q)
if __name__ == "__main__": main()
