"""QubitMen: parametric CAD for the three bots (build123d). All sizes in mm.

x = right, y = up from the table, z = toward the viewer (the face).
Each bot is a SHELL (open at the back) that a BACK COVER closes. The cover carries one rack
that is identical in all three bots, so there is only one assembly to learn. Every part has its own room:
  ground floor: motor in the middle, charger in rails beside it, power switch and speaker on the back wall
  first floor:  battery, lying flat in a closed drawer
  top floor:    brain board in rails, open above, all plugs reachable
  front:        one DOOR with two screws. It locks charger, battery and brain board in, and carries the booster.

Run:  python qubitmen.py          -> writes ../stl (print orientation), ../step and ../../build/asm
"""

import sys, math, pathlib
from build123d import *

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent.parent
sys.path.insert(0, str(HERE.parent / "brain_board"))
import parts as PCB  # where every part sits on the brain board

# ---------- the three bodies (outside width, height, depth) ----------
BOTS = {
    "ally": dict(
        W=70,
        H=108,
        D=60,
        r=19,
        f=14,
        visor=(78.5, 23.5, 18.4, 10.0),
        screens=[(0, 78.5, "1.3")],
        lens=(30.5, 9.4, 3.5),
        magnets=[1],
        halls=[1],
        foot=(48, 44, 13),
        low=70,
        up=(12, 92),
        stud=(22.0, 86),
        head=0,
        belly=("front", 0, 48.0),
    ),
    "bo": dict(
        W=104,
        H=74,
        D=60,
        r=19,
        f=14,
        visor=(49.5, 35.6, 16.5, 10.0),
        screens=[(-16, 49.5, "0.96"), (16, 49.5, "0.96")],
        lens=(20.0, 8.8, 3.0),
        magnets=[-1, 1],
        halls=[-1, 1],
        foot=(72, 46, 13),
        up=(-27, 61.6),
        stud=(34.1, 56),
        head=0,
        belly=("front", 19.0, 21.0),
    ),
    "eve": dict(
        W=62,
        H=65,
        D=60,
        r=16,
        f=12,
        visor=(42.6, 20.2, 13.2, 8.0),
        screens=[(0, 42.8, "0.96")],
        lens=(15.8, 7.0, 2.6),
        magnets=[-1, 1],
        halls=[],
        foot=(42, 40, 11),
        low=65,
        up=(10.5, 53),
        stud=(18.7, 47),
        head=-8.5,
        belly=("side", 8, 48.4),
    ),
}
# ---------- shared sizes ----------
Y0 = 5.0  # underside of the body above the table
T = 2.0  # wall
LID = 3.0  # back cover thickness
FIT = 0.3  # clearance per side for parts that slide together
PILOT = 1.8  # hole for an M2 self-tapping screw in PLA (check with the fit test)
MAGNET_R = 4.15  # radius of the magnet pockets
LENS_R = 5.15  # radius of the lens where it slides into the light tube
MAG_Y = 27.0  # all magnets sit at this height, so any two bots meet face to face
# screens: board w, h, thickness | glass w, h, thickness | lit area w, h | lit centre above board centre
OLED = {
    "1.3": (35.4, 33.5, 1.2, 34.5, 23.0, 1.5, 29.42, 14.70, 2.05),
    "0.96": (27.3, 27.8, 1.2, 26.7, 19.3, 1.5, 21.74, 10.86, 2.10),
}  # size drawing of the common 27.3 x 27.8 mm board
VT, LIP = 2.6, 1.25  # depth of the visor seat, and how far the glass sits behind the body's front
VIN = 0.3  # the visor face is flat and sits this much inside the body, so it prints face down
# rack (heights above the table)
YM = 11.0  # servo's main case face; the shaft points down
HORN = 9.3  # MEASURE on your servo: from that case face to the outer face of the pushed-on arm (8.3 to 9.3)
SERVO_X = (-19.2, 8.4)  # its two screws
BAY = (-17.1, 6.5)  # slot the servo slides into from the front
S1 = (YM + 6.9, YM + 11.4)  # servo shelf, sits on top of the servo's ears
S2 = (34.6, 36.2)  # floor of the battery drawer
S3 = (43.9, 45.5)  # its ceiling, and the floor under the brain board
LF, RF = (-21.7, -19.7), (8.9, 10.9)  # side walls of the motor room
ZR = 8.0  # the rack ends here; the door lies against it
DECK = 23.5  # half width of the battery drawer
CB = (11.4, 13.0)  # wall behind the charger board
CH_Y, PORT_X = 20.7, 16.3  # charger: height of its middle, and where its USB-C socket ends up
BRD = (22.0, 33.0, 47.9, 1.6)  # brain board: half width, depth, height of its underside, thickness
DOOR = 1.8  # thickness of the door
SCREWS = ((-19.9, 32.2), (18.4, 32.2))  # the two door screws
BOOST_X = -7.0  # middle of the booster on the door
SW_X, SW_Y, SPK_Y = -7.0, 12.8, 28.4  # switch and speaker on the back
NAME_Y, VENT_Y = 44.5, 57.5
SW_HOLE = (13.95, 9.35)  # hole for the rocker switch; the fit test has the same one

PINS = {
    False: 1.5,
    True: 2.0,
}  # screens: the row of four pins sits this far below the top edge of the board (0.96 and 1.3 inch)
CLIP = 2.4  # screen clip: an M2x6 screw then goes 3.6 mm into its 3.9 mm hole


# ---------- small helpers ----------
def box(x0, x1, y0, y1, z0, z1):
    return Pos((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2) * Box(x1 - x0, y1 - y0, z1 - z0)


def rr(w, h, r, cx, cy, z0, z1):
    return extrude(Plane.XY.offset(z0) * Pos(cx, cy) * RectangleRounded(w, h, r), z1 - z0)


def cz(x, y, r, z0, z1):
    return Pos(x, y, (z0 + z1) / 2) * Cylinder(r, z1 - z0)


def cx(x0, x1, y, z, r):
    return Pos((x0 + x1) / 2, y, z) * Rot(0, 90, 0) * Cylinder(r, abs(x1 - x0))


def cy(x, z, r, y0, y1):
    return Pos(x, (y0 + y1) / 2, z) * Rot(90, 0, 0) * Cylinder(r, y1 - y0)


def prism_yz(pts, x0, x1):  # polygon in (z, y), extruded along x
    return extrude(
        Plane(origin=(x0, 0, 0), x_dir=(0, 0, 1), z_dir=(-1, 0, 0)) * Polygon(*pts, align=None), x1 - x0, dir=(1, 0, 0)
    )


def front_edges(s):
    return s.faces().sort_by(Axis.Z)[-1].edges()


def back_edges(s):
    return s.faces().sort_by(Axis.Z)[0].edges()


def clean(s):
    s = s.clean() if hasattr(s, "clean") else s
    return s


class Bot:
    def __init__(b, name):
        b.name = name
        b.__dict__.update(BOTS[name])
        b.cy = Y0 + b.H / 2
        b.zf = b.D / 2
        b.zb = -b.D / 2
        b.zi = b.zb + LID
        b.top = Y0 + b.H
        # solid outside and hollow inside
        s = rr(b.W, b.H, b.r, 0, b.cy, b.zi, b.zf)
        b.outer = fillet(front_edges(s), b.f)
        c = rr(b.W - 2 * T, b.H - 2 * T, b.r - T, 0, b.cy, b.zb - 1, b.zf - T)
        b.inner = fillet(front_edges(c), b.f - T)
        k = b.r - T - 2.2
        a = math.radians(50)
        gx, gy = b.W / 2 - b.r, b.H / 2 - b.r
        an = {
            1: a,
            -1: math.radians(getattr(b, "low", 50)),
        }  # Ally's and Eve's lower posts sit deeper: the battery plug and the motor's screw pass above them
        b.posts = [
            (sx * (gx + k * math.cos(an[sy])), b.cy + sy * (gy + k * math.sin(an[sy])))
            for sx in (-1, 1)
            for sy in (-1, 1)
        ]
        # screens
        b.scr = []
        for x, eye, kind in b.screens:
            pw, ph, pt, gw, gh, gt, lw, lh, off = OLED[kind]
            b.scr.append(
                dict(
                    x=x,
                    eye=eye,
                    yc=eye - off,
                    pw=pw,
                    ph=ph,
                    pt=pt,
                    gw=gw,
                    gh=gh,
                    gt=gt,
                    lw=lw,
                    lh=lh,
                    zg=b.zf - LIP,
                    zp=b.zf - LIP - gt,
                )
            )
        vy, hw, hh, cr = b.visor
        if name == "bo":
            q = b.scr[1]
            e = q["x"] + q["pw"] / 2 + 3.95
            b.clips = [(-e, q["yc"], 0), (e, q["yc"], 180), (0, q["yc"] + q["ph"] / 2 + 4.0, -90)]
        else:
            e = b.scr[0]["pw"] / 2 + 4.0
            b.clips = [(-e, b.scr[0]["yc"], 0), (e, b.scr[0]["yc"], 180)]
        # belly light: seat plane, tube end
        ly, dia, skirt = b.lens

        def surf(y):  # depth of the front surface at height y on the centre line
            d = (Y0 + b.f) - y
            return b.zf - (b.f - math.sqrt(b.f**2 - d * d) if d > 0 else 0)

        b.zlow = surf(ly - dia / 2)
        b.zseat = min(b.zf - 1.5, surf(ly - 5.4) - 1.0)
        b.led_z = b.zseat - 0.8 - skirt  # front face of the LED board
        b.cup_end = b.led_z - 2.9

    # ------------------------------------------------ shell
    def shell(b):
        vy, hw, hh, cr = b.visor
        ly, dia, skirt = b.lens
        zf = b.zf
        s = b.outer - b.inner
        add = rr(
            2 * hw + 3, 2 * hh + 3, cr + 1.5, 0, vy, zf - VT - 1.5, zf - T + 0.2
        )  # ledge that the visor is glued to
        for x, y, _ in b.clips:
            add += cz(x, y, 3.0, zf - 7.0, zf - T + 0.2)  # screw posts for the screen clips
        add += cz(0, ly, 6.7, b.cup_end, max(b.zseat + 0.6, zf - T + 0.3))  # tube around the belly light
        for x, y in b.posts:
            add += cz(x, y, 2.8, b.zi, b.zi + 13)  # screw posts for the back cover
        for x, y in b.posts:  # tie each post to its corner
            sx, sy = math.copysign(1, x), math.copysign(1, y - b.cy)
            add += box(*sorted((x, x + sx * 6)), *sorted((y, y + sy * 6)), b.zi, b.zi + 13)
        for sg in b.magnets:  # magnet pads with a 45 degree skirt
            e = b.W / 2 - 4.2
            k = Pos(sg * (e + 1.3), MAG_Y, 0) * Rot(0, 90 * sg, 0)
            add += k * Cylinder(5.6, 2.6) + (k * Cone(5.6, 8.2, 2.6) & box(-60, 60, MAG_Y - 5.3, MAG_Y + 5.3, -9, 0))
        add &= b.outer
        s += add
        # openings
        s -= rr(2 * hw, 2 * hh, cr, 0, vy, zf - VT, zf + 1)  # visor seat
        for q in b.scr:
            s -= box(
                q["x"] - q["pw"] / 2 - 0.5,
                q["x"] + q["pw"] / 2 + 0.5,
                q["yc"] - q["ph"] / 2 - 0.5,
                q["yc"] + q["ph"] / 2 + (1.5 if b.name == "eve" else 0.5),
                zf - 12,
                zf - VT + 0.01,
            )
        s -= rr(2 * hw - 6, min(2 * hh - 6, 26), max(cr - 3, 2), 0, vy, zf - VT - 3, zf - VT + 0.1)
        for x, y, _ in b.clips:
            s -= cz(x, y, PILOT / 2, zf - 8, zf - VT - 0.5)
        s -= cz(
            *b.stud, 1.25, zf - VT - 2, zf - VT + 0.1
        )  # the visor's stud goes in here: it fits only the right way up
        s -= cz(0, ly, dia / 2, 0, zf + 1) & box(-9, 9, ly - 9, ly + 9, b.zseat - 0.1, zf + 1)  # light window
        s -= cz(0, ly, 5.3, b.cup_end - 1, b.zseat)
        s -= box(-9, 9, ly - 1.8, ly + 1.8, b.cup_end - 1, b.led_z - 0.6)  # the light's wires leave sideways here
        for x, y in b.posts:
            s -= cz(x, y, PILOT / 2, b.zi - 1, b.zi + 9.5)
        for sg in b.magnets:
            s -= cx(*sorted((sg * (b.W / 2 - 6), sg * (b.W / 2 - 0.9))), MAG_Y, 0, MAGNET_R) + (
                Pos(sg * (b.W / 2 - 3.45), MAG_Y, 0) * Rot(45, 0, 0) * Box(5.1, 8.3, 8.3)
                & box(-60, 60, MAG_Y - 5, MAG_Y + 5, 2.9, 4.5)
            )  # 45 degree roof again
        # floor: hole for the servo arm hub and a slot so the shaft can slide in from behind
        s -= cy(0, 0, 4.6, Y0 - 1, Y0 + T + 0.5)
        s -= box(-2.8, 2.8, Y0 - 1, Y0 + T + 0.5, b.zb - 1, 0)
        s -= Pos(0, Y0 + T / 2, 0) * Rot(0, 45, 0) * Box(9.2, T + 1.5, 9.2) & box(
            -9, 9, 0, Y0 + T + 1, 0, 5.1
        )  # 45 degree roof: prints without support
        s -= box(-9.5, 6.5, Y0 + T - 0.5, Y0 + T + 0.1, b.zb - 1, 6.5)  # room under the servo's gear boss
        # touch pads: thinner wall (1.2 mm) where the finger goes
        hx, hz = (6, 8) if b.name == "eve" else (8, 6)
        s -= box(
            b.head - hx, b.head + hx, b.top - T - 0.1, b.top - T + 0.8, -hz, hz
        )  # Eve: turned, to stay clear of the ribbon plug
        side, a, y = b.belly
        if side == "front":
            if b.name == "bo":
                pad = box(a - 9.2, a + 9.2, y - 7.2, y + 7.2, zf - T - 1.2, zf) & b.outer
                s += pad - box(a - 20, a + 20, y - 20, y + 20, zf - T + 0.05, zf + 1)
                s -= box(a - 8, a + 8, y - 6, y + 6, zf - T - 1.3, zf - T + 0.5)
            else:
                s -= box(a - 8, a + 8, y - 6, y + 6, zf - T - 0.1, zf - T + 0.8)
        else:
            s -= box(
                b.W / 2 - T - 0.1, b.W / 2 - T + 0.8, y - 8, y + 8, a - 6, a + 6
            )  # Eve: in front of the rack, so its wires are never in the way
        return clean(s)

    # ------------------------------------------------ back cover with the rack
    def cover(b):
        zi, zb = b.zi, b.zb
        c = chamfer(back_edges(rr(b.W, b.H, b.r, 0, b.cy, zb, zi)), 1.5)
        lip = rr(b.W - 2 * T - 2 * FIT, b.H - 2 * T - 2 * FIT, b.r - T - FIT, 0, b.cy, zi - 0.2, zi + 2.2) - rr(
            b.W - 2 * T - 2 * FIT - 2.8, b.H - 2 * T - 2 * FIT - 2.8, b.r - T - FIT - 1.4, 0, b.cy, zi - 1, zi + 3
        )
        for x, y in b.posts:
            lip -= cz(x, y, 3.3, zi - 1, zi + 3)
            lip -= box(
                *sorted((x, x + math.copysign(8, x))), *sorted((y, y + math.copysign(8, y - b.cy))), zi - 1, zi + 3
            )
        lip -= box(-3.4, 3.4, 0, Y0 + T + 3, zi - 1, zi + 3)
        for q in b.magnets:
            lip -= box(
                *sorted((q * (b.W / 2 - 6), q * b.W / 2)), MAG_Y - 9, MAG_Y + 9, zi - 1, zi + 3
            )  # let the magnet pads pass
        c += lip
        z0 = zi - 0.3
        R = DECK + 1.6
        # motor room: shelf with a slot that is open in front, two side walls
        rack = box(LF[0], CB[1], *S1, z0, ZR) - box(*BAY, S1[0] - 1, S1[1] + 1, -6.4, ZR + 1)
        rack += box(*LF, S1[0], S2[1], z0, ZR) + box(*RF, S1[0], S2[1], z0, ZR)
        # battery drawer: floor, ceiling, side walls (the right one stops early, the battery's wires leave there)
        rack += (
            box(-R, R, *S2, z0, ZR)
            + box(-R, R, *S3, z0, ZR)
            + box(-R, -DECK, S2[0], S3[1], z0, ZR)
            + box(DECK, R, S2[0], S3[1], z0, -6)
        )
        # charger: wall behind it and two rails with small lips
        rack += box(*CB, 10.4, S2[1], z0, ZR)
        for a, c1, l0, l1 in (
            (10.4, CH_Y - 8.9, CH_Y - 8.9, CH_Y - 8.1),
            (CH_Y + 8.9, CH_Y + 10.3, CH_Y + 8.1, CH_Y + 8.9),
        ):
            rack += box(CB[1] - 0.1, 16.6, a, c1, z0, ZR) + box(15.1, 16.6, l0 - 0.05, l1 + 0.05, z0, ZR)
        rack -= box(
            CB[0] - 0.1, CB[1] + 0.1, CH_Y - 8.2, CH_Y + 8.2, -6, ZR + 1
        )  # room for the solder joints behind the charger, open in front so they can slide in
        # brain board: two rails on the ceiling of the drawer, stops at the back
        hw, dp, yb, th = BRD
        for sg in (-1, 1):
            bx = lambda x0, x1, *q: box(*sorted((sg * x0, sg * x1)), *q)
            rack += (
                bx(hw - 1.2, hw + 2.1, S3[1] - 0.1, yb, z0, ZR)
                + bx(hw + 0.35, hw + 2.1, yb - 0.1, yb + 3.7, z0, ZR)
                + bx(hw - 1.2, hw + 0.4, yb + 2.1, yb + 3.7, z0, ZR)
                + bx(hw - 1.2, hw + 0.4, yb - 0.1, yb + 2.2, z0, ZR - 0.5 - dp)
            )
        # two blocks for the door screws, with a 45 degree underside
        for x, y in SCREWS:
            rack += prism_yz([(-2.5, S2[0] + 0.1), (ZR, S2[0] + 0.1), (ZR, y - 2.6), (2.6, y - 2.6)], x - 2.6, x + 2.6)
        for x, y in SCREWS:
            rack -= cz(x, y, PILOT / 2, 1.2, ZR + 1)
        rack -= box(LF[0] - 0.1, LF[1] + 0.1, 24.0, 33.6, -20, -7)  # wires of motor and speaker leave here
        for x in SERVO_X:
            rack -= cy(
                x, 0, PILOT / 2 - 0.05, S1[0] - 1, S1[1] + 3
            )  # after the walls, or they would fill the holes again
        rack &= box(-60, 60, 0, 90, z0, ZR)
        c += rack
        # key that fills the floor slot behind the shaft
        c += box(-2.4, 2.4, Y0 + 0.15, 7.85, z0, -6.9)
        # speaker ring and grille
        c += cz(0, SPK_Y, 6.4, z0, zi + 3.2) - cz(0, SPK_Y, 5.25, zi, zi + 4)
        for i in range(6):
            c -= cz(3 * math.cos(i * math.pi / 3), SPK_Y + 3 * math.sin(i * math.pi / 3), 0.75, zb - 1, zi + 0.1)
        c -= cz(0, SPK_Y, 0.75, zb - 1, zi + 0.1)
        # USB-C port: outside pocket so any plug seats fully, 1 mm web, slot
        c -= rr(7.8, 13.7, 3.89, PORT_X, CH_Y, zb - 1, zb + 2.0)
        c -= rr(4.0, 9.7, 1.99, PORT_X, CH_Y, zb - 1, zi + 0.5)
        c -= box(
            PORT_X - 2.0, PORT_X + 2.0, CH_Y - 6.85, CH_Y + 6.85, zb + 1.9, zb + 2.4
        )  # the first two layers over the pocket are straight bridges, not rings in mid-air
        # power switch: KCD11 rocker, snaps into a 1.5 mm thick panel (makers say 0.6 to 1.5 or 2 mm; hole 13.8 x 9.2 or 14 x 8.8)
        c -= rr(*SW_HOLE, 0.4, SW_X, SW_Y, zb - 1, zi + 0.5)
        c -= rr(17.5, 9.8, 0.6, SW_X, SW_Y, zb + 1.5, zi + 3)
        # vents behind the brain board
        for x in (-6, 0, 6):
            c -= rr(4.4, 1.5, 0.74, x, VENT_Y, zb - 1, zi + 3)
        # cover screws: sunk heads
        for x, y in b.posts:
            c -= cz(x, y, 1.2, zb - 1, zi + 3)
            c -= cz(x, y, 2.4, zb - 1, zb + 1.5)
        # name
        pl = Plane(origin=(0, NAME_Y, zb), x_dir=(-1, 0, 0), z_dir=(0, 0, -1))
        c -= extrude(pl * Text(b.name.upper(), font_size=8.0, font="Arial", font_style=FontStyle.BOLD), -0.5)
        return clean(c)

    # ------------------------------------------------ small parts
    def visorp(b):
        vy, hw, hh, cr = b.visor
        zf = b.zf
        v = chamfer(front_edges(rr(2 * hw - 0.4, 2 * hh - 0.4, cr - 0.2, 0, vy, zf - VT + 0.05, zf - VIN)), 0.35)
        for q in b.scr:
            v -= box(
                q["x"] - q["gw"] / 2 - 0.4,
                q["x"] + q["gw"] / 2 + 0.4,
                q["yc"] - q["gh"] / 2 - 0.4,
                q["yc"] + q["gh"] / 2 + 0.4,
                zf - VT - 1,
                zf - LIP,
            )
            w, h = q["lw"] + 1.0, q["lh"] + 1.0
            v -= box(q["x"] - w / 2, q["x"] + w / 2, q["eye"] - h / 2, q["eye"] + h / 2, zf - LIP - 1, zf + 1)
            v -= extrude(Plane.XY.offset(zf - VIN - 0.6) * Pos(q["x"], q["eye"]) * Rectangle(w, h), 1.2, taper=-45)
            y = q["yc"] + q["ph"] / 2 - PINS[q["pw"] > 30]
            v -= box(
                q["x"] - 6, q["x"] + 6, y - 1.5, y + 1.5, zf - VT - 1, zf - 1.05
            )  # room for the four solder points on the glass side
        v += cz(*b.stud, 0.9, zf - VT - 1.15, zf - VT + 0.2)
        x, y = b.up
        v -= extrude(
            Plane.XY.offset(zf - VT) * Pos(x, y) * Polygon((-1.6, -1.4), (1.6, -1.4), (0, 1.6), align=None), 0.45
        )  # arrow on the back: this side up
        return clean(v)

    def lensp(b):
        ly, dia, skirt = b.lens
        p = (
            cz(0, ly, dia / 2 - 0.15, b.zseat - 0.1, b.zlow - 0.05)
            + cz(0, ly, LENS_R, b.led_z + 0.4, b.zseat - 0.05)
            + cz(0, ly, 4.8, b.led_z, b.led_z + 0.41)
        )
        p -= cz(0, ly, 4.0, b.led_z - 1, b.zseat - 0.85)
        p -= cz(0, ly, dia / 2 - 1.0, b.led_z - 1, b.zlow - 0.95)
        p -= box(
            -0.6, 0.6, ly - 6, ly - 3.5, b.led_z - 1, b.led_z + 1.0
        )  # notch = bottom, so it goes in the right way up
        return clean(p)

    def doorp(b):  # locks everything in, carries the booster in a low frame
        z = ZR + 0.1
        d = rr(45, 38.6, 8, -2, 33.9, z, z + DOOR)
        x0, x1, y0, y1 = BOOST_X - 8.8, BOOST_X + 8.8, 33.9 - 18.8, 33.9 + 18.8
        for sx in (-1, 1):
            for sy in (-1, 1):
                x, y = (x0 if sx < 0 else x1), (y0 if sy < 0 else y1)
                d += box(*sorted((x, x + sx * 1.2)), *sorted((y - sy * 0.6, y - sy * 7)), z + 0.1, z + DOOR + 2.4)
        for x, y in SCREWS:
            d -= cz(x, y, 1.25, z - 1, z + 9)
        return clean(d)

    def footp(b):
        w, d, r = b.foot
        top = Y0 - 0.4
        bot = 0.8
        pl = Plane(origin=(0, bot, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
        f = extrude(pl * RectangleRounded(w, d, r), top - bot)
        f = chamfer(f.faces().sort_by(Axis.Y)[-1].edges(), 0.8)
        f = chamfer(f.faces().sort_by(Axis.Y)[0].edges(), 0.4)
        R = min(b.W / 2 - b.r, b.D / 2 - b.f) - 0.5
        f += cy(0, 0, R, top - 0.1, top + 0.2) - cy(0, 0, R - 2, top - 1, top + 1)  # low ring the body glides on
        arm = Polygon((-16.4, -2.3), (0, -3.15), (16.4, -2.3), (16.4, 2.3), (0, 3.15), (-16.4, 2.3), align=None)
        f -= extrude(Plane(origin=(0, YM - HORN, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0)) * arm, 5)
        f -= cy(0, 0, 3.8, YM - HORN, 9)
        f -= cy(0, 0, 3.25, 0, 9)  # reach the servo screw from below
        for x in (-w / 2 + 8, w / 2 - 8):
            for z in (-d / 2 + 8, d / 2 - 8):
                f -= cy(x, z, 5.2, bot - 1, bot + 0.7)  # 10 mm felt pads
        return clean(f)


def clip():  # holds a screen by the edge of its board; lies flat, toe up
    c = box(-3, 5.6, -4.5, 4.5, 0, CLIP) + box(4.2, 5.6, -4.5, 4.5, 0, CLIP + 2.8)
    return clean(c - cz(0, 0, 1.25, -1, 4))


def hall_holder():  # glued on a magnet pad; keeps the sensor 7.5 mm behind the magnet, on its axis. Built along +z, magnet side at 0
    h = Pos(0, 0, 4.5) * Cylinder(5.2, 9.0)
    h = chamfer(
        h.edges().filter_by(GeomType.CIRCLE).sort_by(Axis.Z)[-1], 0.8
    )  # slanted edge = the end away from the magnet
    return clean(h - box(-2.2, 2.2, -1.7, 6, 7.5 - 0.95, 7.5 + 0.95))


LOCKS = (25, 26, 27, 28, 29)


def charger_lock(
    L=28,
):  # slides into the charger's rails behind the board; the door holds it, so a plug cannot push the board inward. L: length of the charger board
    h = 34.6 - L
    return clean(
        box(-8.6, 8.6, 0, h, 0, 1.8)
        + box(-6.6, 6.6, 0, h, 0, 3.6)
        - extrude(
            Plane.XY.offset(3.2) * Pos(0, h / 2) * Text(f"{L}", font_size=4.2, font="Arial", font_style=FontStyle.BOLD),
            1,
        )
    )


def place_lock(b):
    return Plane(origin=(CB[1] + 0.1, CH_Y, ZR - 0.1), x_dir=(0, -1, 0), z_dir=(1, 0, 0)).location * charger_lock(29)


def fit_test():  # print this first, together with one lens
    p = rr(104, 56, 4, 10, -8, 0, 2.0)
    p -= rr(*SW_HOLE, 0.4, 51, -8, -1, 3)
    p -= rr(17.5, 9.8, 0.6, 51, -8, 1.5, 3)  # plate, and on the right the hole for the switch, 1.5 mm thick there
    for i, d in enumerate((1.6, 1.7, 1.8, 1.9, 2.0)):  # upright screw holes
        x = -34 + i * 9
        p += cz(x, 12, 2.8, 0, 9)
        p -= cz(x, 12, d / 2, 1, 10)
        p -= extrude(Plane.XY.offset(1.6) * Pos(x, 5.5) * Text(f"{d}", font_size=4, font="Arial"), 1)
    for i, d in enumerate((8.2, 8.3, 8.5)):  # upright magnet pockets
        x = -33 + i * 13
        p += cz(x, -10, 6, 0, 4.4)
        p -= cz(x, -10, d / 2, 1.1, 6)
    p -= rr(13.7, 7.8, 3.89, 16, -11, -1, 1.0)
    p -= rr(9.7, 4.0, 1.99, 16, -11, -1, 3)
    p -= box(16 - 6.85, 16 + 6.85, -13, -9, 0.9, 1.4)  # USB-C plug, printed like in the back: pocket on the bed
    for i, t in enumerate((0.6, 0.8, 1.0, 1.2)):
        x, y = 29.5 + (i % 2) * 7.5, -14 + (i // 2) * 7.5
        p -= box(x - 3, x + 3, y - 3, y + 3, t, 5)  # light window steps
    arm = Polygon((-16.4, -2.3), (0, -3.15), (16.4, -2.3), (16.4, 2.3), (0, 3.15), (-16.4, 2.3), align=None)
    p += rr(38, 12, 3, 21, 12, 0, 3.9)
    p -= extrude(Plane.XY.offset(1.8) * Pos(21, 12) * arm, 5)
    p -= cz(21, 12, 3.8, 1.8, 9)
    p -= cz(21, 12, 3.25, -1, 9)
    # the same holes lying on their side, as the real parts print them: one magnet pocket and four screw holes
    p += box(-40, 14, -31, -25, 0, 12.5)
    p -= cy(-33, 6.5, MAGNET_R, -31.1, -25.9) + (
        Pos(-33, -28.5, 6.5) * Rot(0, 45, 0) * Box(8.3, 5.2, 8.3) & box(-39, -27, -31.1, -25.9, 9.4, 11.0)
    )
    for i, d in enumerate((1.6, 1.7, 1.8, 1.9)):
        x = -21 + i * 10
        p -= cy(x, 6.5, d / 2, -32, -24)
        p -= extrude(Plane.XY.offset(12.0) * Pos(x, -28) * Text(f"{d}", font_size=4, font="Arial"), 1)
    p += cz(28.7, -27, 7.0, 0, 6)
    p -= cz(28.7, -27, 5.3, 1.0, 9)  # the light tube: the lens must drop in
    p += box(15.4, 22.0, -35.5, -21, 0, 9) - box(
        17.6, 19.7, -36, -20, 3, 10
    )  # slot of the brain board's rails: the brain board must slide
    return clean(p)


def place_clip(b, i):
    x, y, a = b.clips[i]
    return Pos(x, y, b.zf - 7.0) * Rot(0, 0, a) * Pos(0, 0, -CLIP) * clip()


def place_hall(b, sg):
    return (
        Pos(sg * (b.W / 2 - 4.2), MAG_Y, 0)
        * (Rot(0, -90, 0) * Rot(0, 0, -90) if sg > 0 else Rot(0, 90, 0) * Rot(0, 0, 90))
        * hall_holder()
    )  # its slot opens to the face: legs pointing up would hit the back


def bought(b):  # simple stand-ins for the bought parts: (name, solid, "shell" or "rack")
    zi = b.zi
    P = []
    add = lambda n, s, w: P.append((n, s, w))
    for i, q in enumerate(b.scr):
        add(
            f"screen{i}",
            box(
                q["x"] - q["pw"] / 2,
                q["x"] + q["pw"] / 2,
                q["yc"] - q["ph"] / 2,
                q["yc"] + q["ph"] / 2,
                q["zp"] - q["pt"],
                q["zp"],
            )
            + box(
                q["x"] - q["gw"] / 2,
                q["x"] + q["gw"] / 2,
                q["yc"] - q["gh"] / 2,
                q["yc"] + q["gh"] / 2,
                q["zp"],
                q["zg"],
            )
            + box(
                q["x"] - 4.9,
                q["x"] + 4.9,
                q["yc"] + q["ph"] / 2 - PINS[q["pw"] > 30] - 1,
                q["yc"] + q["ph"] / 2 - PINS[q["pw"] > 30] + 1,
                q["zp"],
                q["zp"] + 1.0,
            ),
            "shell",
        )
        add(
            f"screenparts{i}",
            box(
                q["x"] - q["pw"] / 2 + 3,
                q["x"] + q["pw"] / 2 - 3,
                q["yc"] - q["ph"] / 2 + 2,
                q["yc"] + q["ph"] / 2 - 1,
                q["zp"] - q["pt"] - 2.2,
                q["zp"] - q["pt"],
            ),
            "shell",
        )
    ly = b.lens[0]
    add(
        "light", cz(0, ly, 4.7, b.led_z - 2.8, b.led_z) + cz(0, ly, 3.4, b.led_z - 5.1, b.led_z - 2.8), "shell"
    )  # with solder and wires on its back
    add(
        "touch_head",
        (
            box(b.head - 5.5, b.head + 5.5, b.top - T - 2.2, b.top - T + 0.7, -7.5, 7.5)
            + box(b.head - 5.0, b.head - 3.3, b.top - T - 4.2, b.top - T - 2.2, -4, 4)
            if b.name == "eve"
            else box(b.head - 7.5, b.head + 7.5, b.top - T - 2.2, b.top - T + 0.7, -5.5, 5.5)
            + box(b.head - 4, b.head + 4, b.top - T - 4.2, b.top - T - 2.2, 2.5, 5.5)
        ),
        "shell",
    )
    side, a, y = b.belly
    add(
        "touch_belly",
        (
            box(a - 7.5, a + 7.5, y - 5.5, y + 5.5, b.zf - T - 2.4, b.zf - T + (0.45 if b.name == "bo" else 0.7))
            if side == "front"
            else box(b.W / 2 - T - 2.2, b.W / 2 - T + 0.7, y - 7.5, y + 7.5, a - 5.5, a + 5.5)
            + box(b.W / 2 - T - 4.2, b.W / 2 - T - 2.2, y - 4, y + 4, a + 2.5, a + 5.5)
        ),
        "shell",
    )
    for sg in b.magnets:
        add("magnet" + "LR"[sg > 0], cx(*sorted((sg * (b.W / 2 - 0.95), sg * (b.W / 2 - 3.95))), MAG_Y, 0, 4), "shell")
    for sg in b.halls:
        add(
            "hall" + "LR"[sg > 0],
            box(*sorted((sg * (b.W / 2 - 4.2 - 6.75), sg * (b.W / 2 - 4.2 - 8.25))), MAG_Y - 2, MAG_Y + 2, -1.5, 1.5)
            + box(*sorted((sg * (b.W / 2 - 10.9), sg * (b.W / 2 - 12.5))), MAG_Y - 2, MAG_Y + 2, 1.4, 13.5)
            + box(*sorted((sg * (b.W / 2 - 10.5), sg * (b.W / 2 - 12.9))), MAG_Y - 2.6, MAG_Y + 9, 13, 17),
            "shell",
        )  # body, legs, and the wires that turn up behind the front wall
    sv = (
        box(-16.6, 5.9, YM, YM + 22.7, -6.1, 6.1)
        + box(-21.5, 10.7, YM + 4.3, YM + 6.8, -6.1, 6.1)
        - cy(SERVO_X[0], 0, 1.1, YM + 4, YM + 7)
        - cy(SERVO_X[1], 0, 1.1, YM + 4, YM + 7)
        + cy(0, 0, 5.9, YM - 4, YM)
        + cy(-6.3, 0, 2.5, YM - 4, YM)
        + cy(0, 0, 2.4, YM - 7.2, YM - 4)
    )
    add("servo", sv, "rack")
    y = YM - HORN
    add(
        "arm",
        extrude(
            Plane(origin=(0, y, 0), x_dir=(1, 0, 0), z_dir=(0, 1, 0))
            * Polygon((-16, -2), (0, -2.9), (16, -2), (16, 2), (0, 2.9), (-16, 2), align=None),
            2.0,
        )
        + cy(0, 0, 3.4, y, YM - 4.3)
        - cy(0, 0, 2.5, y + 2.0, YM),
        "foot",
    )
    x = CB[1] + 0.2
    add(
        "charger",
        box(x, x + 1.6, CH_Y - 8.7, CH_Y + 8.7, zi + 0.05, zi + 28.5)
        + box(x + 1.6, x + 4.0, CH_Y - 8.0, CH_Y + 8.0, zi + 7, zi + 24)
        + rr(3.26, 8.94, 1.6, x + 3.1, CH_Y, zi - 1.2, zi + 6.2)
        + box(x - 1.6, x + 0.1, CH_Y - 8.0, CH_Y + 8.0, zi + 25.4, zi + 28),
        "rack",
    )  # last box: solder points on its back
    z = ZR + 0.1 + DOOR + 1
    add(
        "booster",
        box(BOOST_X - 8.5, BOOST_X + 8.5, 33.9 - 18.5, 33.9 + 18.5, z, z + 1.6)
        + box(BOOST_X - 8, BOOST_X + 8, 33.9 - 13, 33.9 + 13, z + 1.6, z + 7.3),
        "rack",
    )
    hw, dp, yb, th = BRD
    z1 = ZR - 0.5
    top = yb + th
    add(
        "board",
        box(-hw, hw, yb + 0.05, top, z1 - dp, z1)
        + box(-hw + 1.7, hw - 1.7, yb - 2.0, yb + 0.1, z1 - dp + 1.7, z1 - 1.0),
        "rack",
    )
    B, m = PCB, (PCB.BB + PCB.BF) / 2
    x0, x1 = B.BX[0], B.BX[-1]  # brain in its sockets, USB to the left
    add(
        "brain",
        box(x0 - 1.3, x1 + 1.3, top, top + 11, B.BB - 1.3, B.BB + 1.3)
        + box(x0 - 1.3, x1 + 1.3, top, top + 11, B.BF - 1.3, B.BF + 1.3)
        + box(x0 - 1.5, x0 + 21, top + 11, top + 12.2, m - 9, m + 9)
        + box(x0 - 3.5, x0 + 4, top + 12.2, top + 15.4, m - 4.5, m + 4.5),
        "rack",
    )
    TALL = dict(
        r=2.6, rbig=4.0, do41=3.0, do35=2.4, cap=9.0, can=13.0, to92=8.0, xh3=9.9, xh2=9.9, idc=17.3
    )  # height above the board, plugs included
    for n, (k, _, legs) in PCB.P.items():
        if k in TALL:
            q = PCB.body(n).bounds
            add("on_board_" + n, box(q[0], q[2], top + 0.02, top + TALL[k], q[1], q[3]), "rack")
    add(
        "on_board_wires",
        box(-19.3, -13.7, top + 9.95, top + 16, -6.1, 4) + box(-10.7, -5, top + 9.95, top + 15, -6.0, 3),
        "rack",
    )  # wires leave the two white plugs upward
    add("speaker", cz(0, SPK_Y, 5.0, zi + 0.05, zi + 3.5), "rack")
    add("cable_bundle", box(-15, 5, 23.0, 34.0, zi + 5, -7.5), "rack")  # the motor's spare cable, folded
    x = SW_X
    add(
        "switch",
        box(x - 7.5, x + 7.5, SW_Y - 5.25, SW_Y + 5.25, b.zb - 3.9, b.zb - 0.02)
        + box(x - 6.6, x + 6.6, SW_Y - 4.5, SW_Y + 4.5, b.zb - 0.02, b.zb + 8.7)
        + box(x - 7.25, x + 7.25, SW_Y - 2.0, SW_Y + 2.0, b.zb + 2.1, b.zb + 4.3)
        + box(x - 1, x + 6, SW_Y - 1.9, SW_Y + 1.9, b.zb + 8.6, b.zb + 17),
        "rack",
    )  # last box: its two tabs with wires
    z = ZR + 0.1 + DOOR
    add(
        "battery_plug", box(4.0, 13.4, 23.5, 46.5, z + 0.1, z + 9.1), "rack"
    )  # JST-SM pair with its latch, taped upright on the door beside the booster
    head = lambda x, y, z0, z1, r: cz(x, y, r, z0, z1)
    for k, (x, y) in enumerate(b.posts):
        add(
            f"screw_cover{k}",
            head(x, y, b.zb + 0.05, b.zb + 1.5, 2.0) + head(x, y, b.zb + 1.4, b.zb + 8.1, 0.8),
            "rack",
        )
    for k, (x, y) in enumerate(SCREWS):
        add(
            f"screw_door{k}",
            head(x, y, ZR + 0.12 + DOOR, ZR + 1.8 + DOOR, 2.0) + head(x, y, ZR + 1.9 - 7.9, ZR + 2 + DOOR - 0.1, 0.8),
            "rack",
        )
    for k, (x, y, _) in enumerate(b.clips):
        add(
            f"screw_clip{k}",
            head(x, y, b.zf - 7 - CLIP - 1.7, b.zf - 7 - CLIP - 0.02, 2.0)
            + head(x, y, b.zf - 7 - CLIP - 0.1, b.zf - 7 - CLIP + 5.9, 0.8),
            "shell",
        )
    for k, x in enumerate(SERVO_X):
        add(f"screw_servo{k}", cy(x, 0, 2.3, YM + 2.6, YM + 4.28) + cy(x, 0, 0.75, YM + 4.2, YM + 10), "rack")
    add("battery", box(-23.2, 19.8, S2[1] + 0.3, S2[1] + 6.3, zi + 1.0, zi + 31.5), "rack")
    return P


def printed(b):  # every printed part of one bot in its final place
    p = {
        "shell": (b.shell(), "shell"),
        "cover": (b.cover(), "rack"),
        "visor": (b.visorp(), "shell"),
        "lens": (b.lensp(), "shell"),
        "door": (b.doorp(), "rack"),
        "lock": (place_lock(b), "rack"),
        "foot": (b.footp(), "foot"),
    }
    for i in range(len(b.clips)):
        p[f"clip{i}"] = (place_clip(b, i), "shell")
    for sg in b.halls:
        p["hallholder" + "LR"[sg > 0]] = (place_hall(b, sg), "shell")
    return p


def flat(s):  # drop a part onto the print bed, centred
    bb = s.bounding_box()
    return Pos(-(bb.min.X + bb.max.X) / 2, -(bb.min.Y + bb.max.Y) / 2, -bb.min.Z) * s


def main():
    stl, step, asm = ROOT / "hardware/stl", ROOT / "hardware/step", ROOT / "build/asm"
    for d in (stl, step, asm):
        d.mkdir(parents=True, exist_ok=True)
    names = [a for a in sys.argv[1:] if a in BOTS] or list(BOTS)
    q = dict(tolerance=0.02, angular_tolerance=0.12)
    for n in names:
        for f in [*asm.glob(n + "__*"), *(stl / n).glob("*.stl")]:
            f.unlink()  # no leftovers from an older design
        b = Bot(n)
        parts = printed(b)
        (stl / n).mkdir(exist_ok=True)
        for k, (s, w) in parts.items():
            sol = s.solids()
            print(
                f"{n:5s} {k:12s} pieces {len(sol)}  volume {s.volume/1000:6.2f} cm3  size {[round(v,1) for v in tuple(s.bounding_box().size)]}  valid {s.is_valid}"
            )
            export_stl(s, str(asm / f"{n}__{w}__{k}.stl"), **q)
            if k.startswith(("clip", "hallholder", "lock")):
                continue
            export_stl(
                flat(
                    Rot(90, 0, 0) * s
                    if k == "foot"
                    else Rot(180, 0, 0) * s if k == "visor" else Rot(0, 0, 180) * s if k == "shell" else s
                ),
                str(stl / n / f"{n}_{k}.stl"),
                **q,
            )
        for k, s, w in bought(b):
            export_stl(s, str(asm / f"{n}__{w}__part_{k}.stl"), tolerance=0.05, angular_tolerance=0.3)
        kids = []
        for k, (s, w) in parts.items():
            s.label = k
            kids.append(s)
        export_step(Compound(label=f"QubitMen {n}", children=kids), str(step / f"{n}.step"), timestamp="2026-01-01")
    if len(names) == 3 or "common" in sys.argv:
        (stl / "common").mkdir(exist_ok=True)
        for k, s in (
            ("screen_clip", clip()),
            ("hall_holder", hall_holder()),
            *((f"charger_lock_{L}", charger_lock(L)) for L in LOCKS),
            ("fit_test", fit_test()),
        ):
            print("common", k, "pieces", len(s.solids()), f"{s.volume/1000:.2f} cm3", s.is_valid)
            export_stl(flat(s), str(stl / "common" / f"{k}.stl"), **q)


if __name__ == "__main__":
    main()
