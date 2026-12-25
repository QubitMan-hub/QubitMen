"""The loaded rack and the face shell, part by part, in their final places, with every wire."""

from models_small import *
import qubitmen as CAD

WIN = (-20.7, 28.8, -13.0)  # middle of the left window where motor and speaker wires leave


def Rz(p, t):
    return p.move((0, 0, 0), t)


AX2Z = M3((0, 0, 1), (1, 0, 0), (0, 1, 0))  # a part drawn along x now lies along z
AX2Y = M3((0, 1, 0), (-1, 0, 0), (0, 0, 1))


class Rack:
    def __init__(s, bot):
        s.b = CAD.Bot(bot)
        s.bot = bot
        s.xl = -(s.b.W / 2 - 3.2)
        s.xr = s.b.W / 2 - 3.2  # inner walls

    def cover(s):
        return stl(s.bot, "cover", s.bot)

    def door(s):
        return stl(s.bot, "door", "print")

    def lock(s):
        return stl(s.bot, "lock", "print")

    def servo(s, out=False):
        c = [
            (5.9, 26.5, 0),
            (9.6, 26.5, -1),
            (8, 27, -9),
            (0, 27.5, -11),
            (-9, 28, -12),
            (-15, 28.4, -13),
            WIN,
            (-24.2, 26, -16),
            (-24.8, 20.5, -19),
            (-25, 19, -17),
        ]
        return servo(c)

    def motor_plug(s):
        return dupont("holes", ("orange", "red", "brown")).move((-25, 18.8, -1), AX2Z)

    def charger(s):
        return put(charger(), CH_R, CH_D)

    def booster(s):
        return merge([put(booster(35), BO_R, BO_D), put(foam(), BO_R, BO_D)], "booster")

    def battery(s, apart=False):
        if apart:
            return battery(
                [
                    (
                        [(19.7, 40.6, 1.0), (24, 41, 2.5), (30, 47, 9), (36, 55.5, 19), (40, 55.5, 22), (40, 51, 22)],
                        "red",
                    ),
                    (
                        [(19.7, 38.6, 1.0), (24.6, 38.8, 1.5), (31, 45, 7), (37, 53.8, 15), (40, 54, 18), (40, 51, 18)],
                        "black",
                    ),
                ]
            )
        return battery(
            [
                (
                    [
                        (19.7, 40.6, 1.0),
                        (23.5, 40.6, 1.6),
                        (26.0, 41, 5),
                        (25.4, 44, 10.5),
                        (21, 49.5, 14.5),
                        (13, 52.5, 16.5),
                        (8.9, 51, 16.6),
                        (8.7, 47.6, 16.6),
                    ],
                    "red",
                ),
                (
                    [
                        (19.7, 38.6, 1.0),
                        (23.0, 38.4, 1.4),
                        (26.0, 39, 5),
                        (25.8, 42, 11),
                        (21.6, 47.5, 13.5),
                        (13, 50.8, 13.6),
                        (8.9, 50, 12.8),
                        (8.7, 47.6, 12.6),
                    ],
                    "black",
                ),
            ]
        )

    def plug_a(s, apart=False):
        return sm("a").move(
            (40, 33, 20) if apart else (8.7, 30, 14.6), AX2Y
        )  # both halves stand on the door, beside the booster

    def bundle(s):  # the motor's spare cable, folded flat and taped, in the room behind the motor
        q = []
        for o, c in ((-1.35, "brown"), (0, "red"), (1.35, "orange")):
            for k in range(3):
                q.append(
                    lead(
                        [
                            (-13.5 + k, 24.6 + 3.1 * k, -17 + o),
                            (-4, 24.2 + 3.1 * k, -17 + o),
                            (3.4 - k, 24.6 + 3.1 * k, -17 + o),
                            (4.2 - k, 26.1 + 3.1 * k, -17 + o),
                            (3.4 - k, 27.4 + 3.1 * k, -17 + o),
                            (-4, 27.2 + 3.1 * k, -17 + o),
                            (-13.5 + k, 27.4 + 3.1 * k, -17 + o),
                        ],
                        c,
                        0.62,
                    )
                )
        return Part(q + [(bx(-7.5, -2.5, 23.2, 33.8, -19.3, -14.7), K["yellow"])], "bundle")

    def plug_b(s):
        return sm("b").move((8.7, 29, 14.6), AX2Y)

    def w_battery(s):
        B, b = ch_at("B+"), ch_at("B-")
        return Part(
            [
                dot(B),
                dot(b),
                lead(
                    [
                        B,
                        B + (2, 0, 0),
                        (20.6, 15.2, 4),
                        (22.6, 13.6, 9),
                        (20, 13.4, 14),
                        (12.5, 14.5, 16.6),
                        (8.9, 17.5, 16.6),
                        (8.7, 21, 16.6),
                    ],
                    "red",
                ),
                lead(
                    [
                        b,
                        b + (2, 0.3, 0),
                        (21.4, 20.5, 4),
                        (23.4, 16, 9.5),
                        (20, 15.6, 12.6),
                        (12.5, 16.2, 12.8),
                        (8.9, 18.5, 12.6),
                        (8.7, 21, 12.6),
                    ],
                    "black",
                ),
            ],
            "w_battery",
        )

    def w_switch(s):
        a, t = ch_at("OUT+"), np.array(TAB[1])
        return Part(
            [
                dot(a),
                dot(t + (0, 0, 0.3), 1.2),
                lead(
                    [a, a + (2.2, -1, 0), (16.6, 9.0, -3), (12, 8.7, -8), (4, 9.6, -11.5), t + (0.2, -1, 2.6), t], "red"
                ),
            ],
            "w_switch",
        )

    def w_switched(s):
        a, t = bo_at("VIN+"), np.array(TAB[0])
        return Part(
            [
                dot(a, 1.1),
                dot(t + (0, 0, 0.3), 1.2),
                lead(
                    [
                        t,
                        t + (0.5, -1.6, 3),
                        (-1, 8.9, -9.5),
                        (7.6, 8.8, -5),
                        (9.4, 9.2, 4),
                        (6.5, 11.5, 13.5),
                        (1.4, 15.2, 15.5),
                        a,
                    ],
                    "orange",
                ),
            ],
            "w_switched",
        )

    def w_ground(s):
        a, t = ch_at("OUT-"), bo_at("VIN-")
        return Part(
            [
                dot(a),
                dot(t, 1.1),
                lead(
                    [
                        a,
                        a + (2.6, 0, 1),
                        (21.2, 25, 6),
                        (21.6, 17, 11),
                        (15, 12.4, 15),
                        (0, 11.8, 16.5),
                        (-10, 13.5, 16),
                        t,
                    ],
                    "black",
                ),
            ],
            "w_ground",
        )

    def power(s, plug=True):  # the three-wire plug: 5V, GND, BAT
        z = [l[2] for l in PCB.P["POWER"][2]]
        x = PCB.P["POWER"][2][0][1] + 0.4
        y = Y + 13
        V, G, B = bo_at("VOUT+"), bo_at("VOUT-"), bo_at("VIN+")
        T = [
            [
                (x, y + 1, z[0]),
                (x - 3, y + 2.6, z[0] + 4),
                (x - 4, y - 4, 13),
                (-18, 36, 16.5),
                (-14, 24, 16.8),
                (-4, 19, 16.5),
                tuple(B),
            ],
            [(x, y + 1, z[1]), (x + 0.5, y + 2, z[1] + 6), (-15, 55, 15), tuple(G)],
            [(x, y + 1, z[2]), (x + 2, y + 2.2, z[2] + 5), (-6, 56, 15.5), tuple(V)],
        ]
        p = xhplug("POWER", ["yellow", "black", "red"], 0, T)
        return merge([p, Part([dot(q, 1.1) for q in (V, G, B)])], "w_power")

    def speaker(s):
        return speaker()

    def w_speaker(s):
        z = [l[2] for l in PCB.P["SPEAKER"][2]]
        x = PCB.P["SPEAKER"][2][0][1] + 0.4
        y = Y + 13
        a, b = map(np.array, SPKP)
        L = max(s.xl, -29)
        T = [
            [
                (x, y + 0.8, z[0]),
                (x - 5, y + 3.2, z[0] - 1),
                (L + 4.5, 58, -5),
                (L + 1.6, 46, -8),
                (L + 2.4, 34, -12),
                (WIN[0], 31.6, -12),
                (-12, 31.8, -17),
                (-6, 30, -21.5),
                tuple(a),
            ],
            [
                (x, y + 0.8, z[1]),
                (x - 5, y + 3.6, z[1] + 0.6),
                (L + 4.5, 58.6, -3),
                (L + 1.6, 46, -6),
                (L + 2.4, 33, -10),
                (WIN[0], 30.2, -11),
                (-10, 32.6, -15),
                (0, 31, -20.5),
                tuple(b),
            ],
        ]
        return merge([xhplug("SPEAKER", ["red", "black"], 0, T), Part([dot(a), dot(b)])], "w_speaker")

    def w_speaker_out(s):  # the same wires while the plug still hangs outside, over the left wall
        a, b = map(np.array, SPKP)
        O = np.array((-31.5, 15, -5))
        R = M3((0, 1, 0), (0, 0, 1), (1, 0, 0))
        p = Part(
            [(bx(-7.6, 0, -3.44, 3.44, -2, 2), K["white"]), (bx(-6.6, -0.3, -1, 1, 2, 2.9), K["white"])], "x"
        ).move(O, R)
        T = [
            lead(
                [
                    O + (0, 0, z),
                    O + (0, 4, z),
                    (-30.5, 26, -9 + z * 0.6),
                    (WIN[0] - 3, WIN[1] + 1.6, -12 + z * 0.5),
                    (WIN[0], WIN[1] + 1.8, -12 + z * 0.5),
                    (-12, 31.8, -17),
                    e + (-4, 1.6, 1),
                    e,
                ],
                c,
                0.62,
            )
            for z, c, e in ((-1.27, "red", a), (1.27, "black", b))
        ]
        return merge([p, Part(T + [dot(a), dot(b)])], "w_speaker")

    def w_free(
        s,
    ):  # the two wires of the switch, not joined to anything yet: under the motor, right of its shaft, out at the front
        q, t = map(np.array, TAB)
        return Part(
            [
                dot(q + (0, 0, 0.3), 1.2),
                dot(t + (0, 0, 0.3), 1.2),
                lead(
                    [t, t + (0.6, -1, 3), (4, 9.4, -11), (11, 8.7, -7), (13, 8.9, 3), (12.4, 6, 15), (10, 1, 29)], "red"
                ),
                lead(
                    [q, q + (0.5, -1.6, 3), (-1, 8.9, -9.5), (7.6, 8.8, -5), (9.4, 9.0, 4), (7, 5, 17), (3, -2, 31)],
                    "orange",
                ),
            ],
            "w_free",
        )

    def tape(s):  # holds the joined battery plug upright on the door
        return Part(
            [
                (bx(3.2, 14.2, 30, 37, 19.3, 19.7), K["yellow"]),
                (bx(13.8, 14.2, 30, 37, 10.2, 19.7), K["yellow"]),
                (bx(13.8, 20.4, 30, 37, 9.95, 10.35), K["yellow"]),
                (bx(3.2, 3.6, 30, 37, 10.2, 19.7), K["yellow"]),
            ],
            "platape",
        )

    def tail(s):  # half of the extension cable, soldered to the board, pins at its end
        P = []
        for (l, x, z, _), c, o in zip(PCB.P["MOTOR"][2], ("orange", "red", "brown"), (-1, 0, 1)):
            e = np.array((x, Y, z))
            P += [
                blob(x, z),
                lead(
                    [
                        e - (0, 2.2, 0),
                        e + (0, 3, 0),
                        e + (-1, 5, 2),
                        (-18 + o * 0.6, 53.5 + o * 0.4, 12),
                        (-25.4, 48 + o, 15 + o * 0.6),
                        (-26.2, 36, 18 + o * 0.9),
                        (-25.4, 23 + o * 1.2, 20),
                        (-25, 18.8 - o * 2.54, 17),
                        (-25, 18.8 - o * 2.54, 14),
                    ],
                    c,
                    0.6,
                ),
            ]
        return merge(
            [
                Part(P),
                dupont("pins", ("orange", "red", "brown")).move(
                    (-25, 18.8, -0.9), M3((0, 0, -1), (-1, 0, 0), (0, 1, 0))
                ),
            ],
            "tail",
        )

    def board(s):
        return merge([pcb()] + [small(n) for n in PCB.P if PCB.P[n][0] != "wires"], "brainboard")

    def brain(s):
        return brain()

    def ribbon(s):
        return idcplug(0, [(0, Y + 10.6, 1.6), (0, Y + 10.6, 8), (0, Y + 9, 15), (0, Y + 4, 22), (0, Y + 6, 27)])

    def all(s, apart=False):
        return [
            s.cover(),
            s.speaker(),
            switch(),
            s.servo(),
            s.motor_plug(),
            s.charger(),
            s.lock(),
            s.battery(apart),
            s.plug_a(apart),
            s.plug_b(),
            s.w_battery(),
            s.w_switch(),
            s.w_switched(),
            s.w_ground(),
            s.w_speaker(),
            s.board(),
            s.brain(),
            s.tail(),
            s.door(),
            s.booster(),
            s.power(),
        ]


# ================= the face
class Face:
    def __init__(s, bot):
        s.b = CAD.Bot(bot)
        s.bot = bot

    def shell(s):
        return stl(s.bot, "shell", s.bot)

    def visor(s):
        return stl(s.bot, "visor", "print")

    def lens(s):
        return stl(s.bot, "lens", "white")

    def clip(s, i):
        return stl(s.bot, f"clip{i}", "print")

    def clipscrew(s, i):
        x, y, _ = s.b.clips[i]
        return screw(6).move((x, y, s.b.zf - 7 - CAD.CLIP), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)))

    def screen(s, i):
        q = s.b.scr[i]
        return screen(s.b.screens[i][2]).move((q["x"], q["yc"], q["zp"]))

    def lighttape(s):  # electrical tape over the back of the light, both ends down on the tube
        y, z = s.b.lens[0], s.b.led_z - 5.3
        c = (44, 46, 54)
        return Part(
            [(bx(-4, 4, y - 7.5, y + 7.5, z - 0.4, z), c)]
            + [(bx(-4, 4, *sorted((y + k * 7.1, y + k * 7.5)), z, z + 7), c) for k in (-1, 1)],
            "lighttape",
        )  # top to bottom: the gaps at the sides stay open for the wires

    def light(s):
        return ledboard().move((0, s.b.lens[0], s.b.led_z - 1.65))

    def head(s):
        return touchpad().move(
            (s.b.head, s.b.top - CAD.T + 0.7, 0),
            M3((0, 0, -1), (1, 0, 0), (0, -1, 0)) if s.bot == "eve" else M3((-1, 0, 0), (0, 0, -1), (0, -1, 0)),
        )

    def belly(s):
        side, a, y = s.b.belly
        if side == "front":
            return touchpad().move(
                (a, y, s.b.zf - CAD.T + (0.45 if s.bot == "bo" else 0.7)), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1))
            )
        return touchpad().move((s.b.W / 2 - CAD.T + 0.7, y, a), M3((0, 1, 0), (0, 0, -1), (-1, 0, 0)))

    def magnet(s, sg):
        out = {("ally", 1): 1, ("bo", -1): 0, ("bo", 1): 1, ("eve", -1): 1, ("eve", 1): 0}[s.bot, sg]
        return magnet(1 if out else -1).move(
            (sg * (s.b.W / 2 - 2.45), CAD.MAG_Y, 0), M3((0, 0, -sg), (0, 1, 0), (sg, 0, 0))
        )

    def dot_out(s, sg):
        return {("ally", 1): 1, ("bo", -1): 0, ("bo", 1): 1, ("eve", -1): 1, ("eve", 1): 0}[s.bot, sg]

    def holder(s, sg):
        return stl(s.bot, "hallholder" + "LR"[sg > 0], "print")

    def hall(s, sg):
        return hall(12).move(
            (sg * (s.b.W / 2 - 4.2 - 7.5), CAD.MAG_Y, 1.5), M3((0, -sg, 0), (0, 0, -1), (sg, 0, 0))
        )  # legs toward the face

    def legwires(s, sg):  # what is soldered to its legs
        x, y = sg * (s.b.W / 2 - 11.7), CAD.MAG_Y
        return Part(
            [dot((x, y - sg * u, 13.5), 0.6) for u in (-1.27, 1.27)]
            + [
                lead(
                    [
                        (x, y - sg * u, 13.5),
                        (x, y - sg * u * 1.5 + 0.6, 16),
                        (x, y - sg * u * 0.6 + 7, 18.4),
                        (x, y - sg * u * 0.6 + 13, 18.4),
                    ],
                    c,
                    0.52,
                )
                for u, c in ((-1.27, "red"), (0, "black"), (1.27, "grey"))
            ]
            + [(tube([(x, y, 14.5), (x, y, 4.7)], 0.66, 14), (30, 30, 34))],
            "legwires",
        )


# ================= the wire set, flat on the table, joints toward the viewer (so left and right are swapped, as seen from behind)
FLIP = M3((-1, 0, 0), (0, 1, 0), (0, 0, -1))


class Harness:
    """Modules lie in x, y. wire(name) gives one wire; joint(name) gives the places it is soldered to."""

    def __init__(s, bot):
        s.bot = bot
        b = s.b = CAD.Bot(bot)
        kinds = [q[2] for q in b.screens]
        s.M = {}
        if bot == "bo":
            s.at = dict(
                screen1=(17, 30),
                screen0=(-19, 30),
                head=(0, 66),
                belly=(-20, -8),
                light=(8, -10),
                hallR=(-46, 6),
                hallL=(42, 4),
            )
        elif bot == "ally":
            s.at = dict(screen0=(0, 30), head=(0, 68), belly=(0, -6), light=(0, -26), hallR=(-34, 4))
        else:
            s.at = dict(screen0=(0, 30), head=(0, 63), belly=(-32, 30), light=(0, 0))
        for n, (x, y) in s.at.items():
            if n.startswith("screen"):
                k = kinds[int(n[-1])]
                p = screen(k).move((x, y, 0), FLIP)
                s.M[n] = (
                    p,
                    {
                        m: np.array((x - scr_pin(k, i)[0], y + scr_pin(k, i)[1], 1.5))
                        for i, m in enumerate(("GND", "VCC", "SCL", "SDA"))
                    },
                )
            elif n in ("head", "belly"):
                s.M[n] = (touchpad().move((x, y, 0)), {m: np.array((x + u, y + v, 1.4)) for m, (u, v) in TP.items()})
            elif n == "light":
                s.M[n] = (
                    ledboard().move((x, y, 0), FLIP),
                    {m: np.array((x - u, y + v, 1.4)) for m, (u, v) in LEDP.items()},
                )
            else:
                s.M[n] = (
                    hall(9).move((x, y, 0)),
                    {m: np.array((x + u, y - 8.6, 0.4)) for m, u in (("VCC", -1.27), ("GND", 0), ("OUT", 1.27))},
                )
        s.mods = list(s.at)
        s.rx, s.ry = (74, 12) if bot == "bo" else (52, 12)  # where the ten wires leave the ribbon
        first = "screen1" if bot == "bo" else "screen0"
        s.first = first
        chain = [first] + (["screen0"] if bot == "bo" else []) + ["head", "belly"]
        hs = [n for n in s.mods if n.startswith("hall")]
        s.red = list(zip(chain + hs, (chain + hs)[1:]))
        blk = chain + ["light"] + hs
        s.black = list(zip(blk, blk[1:]))
        s.num = {
            1: (first, "VCC"),
            2: (first, "SCL"),
            3: (first, "SDA"),
            4: ("head", "I/O"),
            5: ("belly", "I/O"),
            6: ("light", "5V"),
            7: ("light", "DIN"),
            10: (first, "GND"),
        }
        if "hallR" in s.mods:
            s.num[8] = ("hallR", "OUT")
        if "hallL" in s.mods:
            s.num[9] = ("hallL", "OUT")

    def modules(s, only=None):
        return [merge([s.M[n][0]], n) for n in s.mods if only is None or n in only]

    def pin(s, m, n):
        return s.M[m][1][n]

    def end(s, k):
        return np.array((s.rx, s.ry + (5.5 - k) * 3.6, 0.6))  # wire k where it is split off (1 is on top)

    def ribbon(s):
        q = []
        x = s.rx + 34
        y = lambda k: s.ry + (5.5 - k) * 1.27
        for k in range(1, 11):
            e = s.end(k)
            q.append(
                (
                    tube([e, e + (5, 0, 0), (s.rx + 15, y(k), 0.6), (s.rx + 19, y(k), 0.6), (x, y(k), 0.6)], 0.62, 8),
                    K["red"] if k == 1 else K["grey"],
                )
            )
        q += [(bx(x - 1, x + 5, y(10) - 2.4, y(1) + 2.4, -1.5, 4.5), K["dark"])]
        return Part(q, "ribbon")

    def loose(s, k):
        e = s.end(k)
        return Part(
            [lead([e, e + (-4, (5.5 - k) * 0.5, 0), e + (-9, (5.5 - k) * 1.6, 0.5)], "red" if k == 1 else "grey", 0.6)],
            f"loose{k}",
        )

    def off(s, m, n):  # the first bit of a wire: out of pad n of part m, away from the part and its neighbours
        p = s.pin(m, n)
        if m.startswith("screen"):
            return [p, p + (0, 2.2, 1.6), p + (0, 6, 3.4)]
        if m.startswith("hall"):
            u = {"VCC": -1, "GND": 0, "OUT": 1}[n]
            return [p, p + (u * 0.7, -2.2, 0.4), p + (u * 2.6, -6, 2.4)]
        return [p, p + (0, -2.2, 1.6), p + (0, -6, 3.4)]

    def via(s, a, b, k):  # the way between two parts, around everything else; k = 0 red, 1 black
        e = {a, b}
        if e == {"screen0", "screen1"}:
            return [(-1, 51.5 + 2.4 * k, 5)]
        if e == {"head", "belly"}:
            return {
                "ally": [(-23 - 3 * k, 52, 5), (-26 - 3 * k, 24, 5), (-18 - 3 * k, -12, 5)],
                "bo": [(-34 - 2.6 * k, 54, 5), (-37 - 2.6 * k, 24, 5), (-34 - 2.6 * k, -10, 5)],
                "eve": [(-16.6 - 2.6 * k, 48, 5), (-17.6 - 2.6 * k, 28, 5), (-24 - 2 * k, 18.6 - 1.2 * k, 5)],
            }[s.bot]
        if e == {"belly", "light"}:
            return {"ally": [(-11, -22, 5)], "bo": [(-8, -21, 5)], "eve": [(-26, 2, 5), (-12, -9, 5)]}[s.bot]
        if e == {"light", "hallR"}:
            return {"ally": [(-22, -30, 5)], "bo": [(-12, -27, 5), (-36, -22, 5)]}[s.bot]
        if e == {"belly", "hallR"}:
            return {"ally": [(-18, -18, 5)], "bo": [(-32, -19, 5)]}[s.bot]
        if e == {"hallR", "hallL"}:
            return [(-34, -32 - 3 * (1 - k), 5), (4, -36 - 3 * (1 - k), 5), (32, -26 - 3 * (1 - k), 5)]
        return []

    def jump(s, a, n, b, col, k):
        P, Q = s.off(a, n), s.off(b, n)
        return [dot(P[0], 0.8), dot(Q[0], 0.8), lead(P + s.via(a, b, k) + Q[::-1], col, 0.6)]

    def redwire(s, i):
        a, b = s.red[i]
        return Part(s.jump(a, "VCC", b, "red", 0), f"red{i}")

    def blackwire(s, i):
        a, b = s.black[i]
        sl = [
            (tube([s.pin(m, "GND") + (0, 8.3, 0), s.pin(m, "GND") + (0, -2.2, 0.3)], 0.66, 14), (30, 30, 34))
            for m in (a, b)
            if m.startswith("hall")
        ]  # sleeve over the middle leg
        return Part(s.jump(a, "GND", b, "black", 1) + sl, f"black{i}")

    def numwire(s, k):
        m, n = s.num[k]
        e = s.end(k)
        P = [e]
        Q = s.off(m, n)[::-1]
        x = s.rx
        if m.startswith("screen"):
            P += [
                (x - 13, 50 + 2 * {"GND": 0, "VCC": 1, "SCL": 2, "SDA": 3}[n], 4),
                (Q[0][0] + 5, s.pin(m, n)[1] + 7.2 + 1.8 * {"GND": 0, "VCC": 1, "SCL": 2, "SDA": 3}[n], 5),
            ]
        elif m == "head":
            P += [(x - 17, 50, 5), (14, 56, 5)]
        elif m == "belly":
            P += {
                "ally": [(x - 20, -8, 4), (14, -18, 4)],
                "bo": [(x - 26, -20, 4), (20, -25, 4), (-8, -23.4, 4)],
                "eve": [(x - 20, -3, 4), (8, -15, 4), (-20, -4, 4), (-30, 12, 4)],
            }[s.bot]
        elif m == "light":
            P += [(x - 18, s.at["light"][1] - 7 - 1.6 * (n == "DIN"), 4)]
        elif m == "hallR":
            P += {
                "ally": [(x - 18, -30, 4), (4, -42, 4), (-22, -22, 4)],
                "bo": [(x - 24, -34, 4), (10, -43, 4), (-30, -28, 4)],
            }[s.bot]
        return Part([dot(s.pin(m, n), 0.8), lead(P + Q, "red" if k == 1 else "grey", 0.6)], f"w{k}")

    def wires(s):
        return (
            [s.redwire(i) for i in range(len(s.red))]
            + [s.blackwire(i) for i in range(len(s.black))]
            + [s.numwire(k) for k in s.num]
        )


def _extra(s):  # Bo's second screen gets the same picture wires
    if s.bot != "bo":
        return []
    out = []
    for i, n in enumerate(("SCL", "SDA")):
        P, Q = s.off("screen1", n), s.off("screen0", n)
        out.append(
            Part(
                [dot(P[0], 0.8), dot(Q[0], 0.8), lead(P + [(-1, 56.5 + 2.4 * i, 5)] + Q[::-1], "yellow", 0.6)],
                n + "_link",
            )
        )
    return out


Harness.extra = _extra


def fade(p, a=0.62):
    q = p.move()
    q.c = p.c * (1 - a) + a * np.array((214, 226, 235)) / 255
    return q  # already done: pale, so the new wires stand out


# ================= the wires inside the face, exactly the ones of chapter 2: a chain of red and black from part to part, and the ten wires of the ribbon
class Loom:
    """out: name -> how far that part still stands off; loose: parts that wait just behind their place. parts() gives wires, ribbon and the loose parts.
    The flat end of the ribbon is taped to the back of the screen at S. From there every wire needs less than the 7 cm that are split.
    """

    def __init__(s, bot, out=None, loose=()):
        s.f = f = Face(bot)
        s.b = b = f.b
        s.bot = bot
        s.loose = {
            m: (0, -16, -18) if m == "head" else (-12, 0, -22) if m == "belly" and bot == "eve" else (0, 0, -28)
            for m in loose
        }
        s.out = {**s.loose, **(out or {})}
        s.d = np.array(s.out.get("screen", (0, 0, 0)), float)
        s.S = np.array({"ally": (0, 66, 20.5), "bo": (0, 45, 19.6), "eve": (0, 38, 20.5)}[bot]) + s.d
        side, a, y = b.belly
        s.home = {
            "screen": s.S - s.d,
            "light": np.array((0, b.lens[0], b.led_z)),
            "head": np.array((b.head, b.top - 2, 0)),
            "belly": np.array((a, y, b.zf - 3) if side == "front" else (b.W / 2 - 3, y, a)),
        }

    def at(s, m, own):  # a point given in a part's own axes, where the part is now
        b = s.b
        o = np.array(own, float)
        e = np.array(s.out.get(m, (0, 0, 0)), float)
        if m == "light":
            return o + (0, b.lens[0], b.led_z - 1.65) + e
        if m == "head":
            R, t = (
                M3((0, 0, -1), (1, 0, 0), (0, -1, 0)) if s.bot == "eve" else M3((-1, 0, 0), (0, 0, -1), (0, -1, 0))
            ), (b.head, b.top - CAD.T + 0.7, 0)
            return R @ o + t + e
        side, a, y = b.belly
        if side == "front":
            return (
                M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)) @ o + (a, y, b.zf - CAD.T + (0.45 if s.bot == "bo" else 0.7)) + e
            )
        return M3((0, 1, 0), (0, 0, -1), (-1, 0, 0)) @ o + (b.W / 2 - CAD.T + 0.7, y, a) + e

    def end(s, m, n):  # joint n of part m, and the next one or two points of a wire that is soldered there
        b = s.b
        if m == "S":
            k = int(n)
            q = s.S + (-5.72 + 1.27 * (k - 1), 0, 0)
            return [q]
        if m in ("A", "B"):  # Bo: A is the screen on the left of the face
            sc = b.scr[0 if m == "A" else 1]
            q = (
                np.array(
                    (
                        sc["x"] - 3.81 + 2.54 * ("GND", "VCC", "SCL", "SDA").index(n),
                        sc["yc"] + sc["ph"] / 2 - 1.6,
                        sc["zp"] - 1.4,
                    )
                )
                + s.d
            )
            return [q, q + (0, 0.3, -2.6)]
        if m in ("R", "L"):
            sg = 1 if m == "R" else -1
            u = {"VCC": -1.27, "GND": 0, "OUT": 1.27}[n]
            x, y = sg * (b.W / 2 - 11.7), CAD.MAG_Y - sg * u
            return [np.array((x, y, 13.5)), np.array((x, y, 16.2))]
        if m == "light":
            x, y = LEDP[n]
            k = 1 if n == "GND" else -1
            return [
                s.at(m, (x, y, -1.4)),
                s.at(m, (k * 4.2, -1.5 + 0.5 * (n == "DIN"), -1.9)),
                s.at(m, (k * 7.6, -0.6 + 1.1 * (n == "DIN"), -1.2)),
            ]  # out through the gap in the side of the tube
        x, y = TP[n]
        return [s.at(m, (x, y, 1.4)), s.at(m, (x, y - 3.5, 3.6))]

    def ways(s):  # (from, joint, to, joint, colour, the points between them)
        B = s.bot
        if B == "ally":
            W = [
                ("S", 1, "A", "VCC", "red", [(-3, 80, 20.5)]),
                ("S", 2, "A", "SCL", "grey", [(-1, 80, 20)]),
                ("S", 3, "A", "SDA", "grey", [(1.5, 80, 20)]),
                ("S", 10, "A", "GND", "grey", [(6, 73, 19.5), (2, 84, 19)]),
                ("A", "VCC", "head", "VCC", "red", [(-2.6, 98, 13)]),
                ("A", "GND", "head", "GND", "black", [(-4.4, 98, 13)]),
                ("S", 4, "head", "I/O", "grey", [(-8, 74, 19.5), (-9, 90, 17), (-4, 99, 10)]),
                (
                    "head",
                    "VCC",
                    "belly",
                    "VCC",
                    "red",
                    [(9, 98, 12), (25.6, 86, 17.5), (26.4, 64, 17.5), (12, 41.6, 22), (3, 38.4, 23)],
                ),
                (
                    "head",
                    "GND",
                    "belly",
                    "GND",
                    "black",
                    [(10, 99.4, 11), (27, 87, 16.8), (27.8, 64, 16.8), (15, 42, 21.4), (6, 39, 23)],
                ),
                ("S", 5, "belly", "I/O", "grey", [(-0.6, 58, 21.5), (0, 50, 21.6)]),
                ("S", 6, "light", "5V", "grey", [(-3, 58, 21), (-11.6, 47, 21.5), (-12, 35, 21.5)]),
                ("S", 7, "light", "DIN", "grey", [(-1.4, 58, 20), (-10.2, 47.6, 20.6), (-10.6, 35.4, 21)]),
                ("belly", "GND", "light", "GND", "black", [(7.4, 38, 23.6), (10.6, 34, 22.6)]),
                ("belly", "VCC", "R", "VCC", "red", [(3, 36.6, 24.4), (14, 35.4, 22.5), (20.6, 31, 18.8)]),
                ("light", "GND", "R", "GND", "black", [(13, 28.6, 21), (19, 26.8, 18.6)]),
                ("S", 8, "R", "OUT", "grey", [(5, 58, 21), (14, 47, 20.4), (25.4, 37, 17.4), (26, 28, 18.4)]),
            ]
        elif B == "bo":
            W = [
                ("S", 1, "A", "VCC", "red", [(-9, 51, 19)]),
                ("S", 2, "A", "SCL", "grey", [(-8, 52, 18.6)]),
                ("S", 3, "A", "SDA", "grey", [(-7, 53, 18.2)]),
                ("S", 10, "A", "GND", "grey", [(1, 52, 17.6), (-12, 54, 18)]),
                ("A", "GND", "B", "GND", "black", [(-8, 62.6, 18.4), (6, 62.6, 18.4)]),
                ("A", "VCC", "B", "VCC", "red", [(-8, 61.2, 18.2), (6, 61.2, 18.2)]),
                ("A", "SCL", "B", "SCL", "yellow", [(-6, 59.8, 18), (8, 59.8, 18)]),
                ("A", "SDA", "B", "SDA", "yellow", [(-5, 58.4, 17.8), (10, 58.4, 17.8)]),
                ("B", "VCC", "head", "VCC", "red", [(9, 64, 14)]),
                ("B", "GND", "head", "GND", "black", [(8, 65.4, 13)]),
                ("S", 4, "head", "I/O", "grey", [(-1, 54, 16), (0, 64, 12)]),
                (
                    "head",
                    "VCC",
                    "belly",
                    "VCC",
                    "red",
                    [(3, 62, 11), (7.4, 52, 16), (9, 34, 20.5), (9.8, 20, 22.6), (13, 12.6, 23.4)],
                ),
                (
                    "head",
                    "GND",
                    "belly",
                    "GND",
                    "black",
                    [(4.4, 63, 10), (8.7, 52, 15), (10.3, 34, 19.8), (11, 19, 21.6), (15, 11.2, 23)],
                ),
                ("S", 5, "belly", "I/O", "grey", [(4, 37, 20.5), (11.6, 28.5, 20.6), (19, 22.5, 21.6)]),
                ("S", 6, "light", "5V", "grey", [(-3, 36, 20.6), (-11.4, 27, 21)]),
                ("S", 7, "light", "DIN", "grey", [(-1.4, 36, 19.8), (-10, 27.6, 20.2)]),
                ("belly", "GND", "light", "GND", "black", [(17, 9.8, 23.4), (10.6, 13, 22.6)]),
                ("belly", "VCC", "R", "VCC", "red", [(20, 9.6, 23), (29, 14, 21.6), (35, 23, 18.8)]),
                ("light", "GND", "R", "GND", "black", [(10.4, 26, 22), (17, 28.6, 21.8), (32, 28.2, 19)]),
                (
                    "R",
                    "VCC",
                    "L",
                    "VCC",
                    "red",
                    [(33, 30.6, 18.6), (12, 30.8, 20.4), (-12, 30.8, 20.4), (-33, 29.4, 18.6)],
                ),
                (
                    "R",
                    "GND",
                    "L",
                    "GND",
                    "black",
                    [(33, 29.3, 17.8), (12, 29.5, 19.6), (-12, 29.5, 19.6), (-33, 28, 17.8)],
                ),
                ("S", 8, "R", "OUT", "grey", [(12, 38, 19.6), (30, 33.4, 17.4), (37.5, 25.5, 17.6)]),
                ("S", 9, "L", "OUT", "grey", [(-6, 40, 19), (-16, 36, 19), (-32, 32.6, 17.4)]),
            ]
        else:
            W = [
                ("S", 1, "A", "VCC", "red", [(-3, 46, 20)]),
                ("S", 2, "A", "SCL", "grey", [(-1, 46, 19.6)]),
                ("S", 3, "A", "SDA", "grey", [(1.5, 46, 19.4)]),
                ("S", 10, "A", "GND", "grey", [(6.6, 43, 19), (1, 49, 18)]),
                ("A", "VCC", "head", "VCC", "red", [(-8, 55, 13), (-17, 55, 6)]),
                ("A", "GND", "head", "GND", "black", [(-9, 54, 12), (-18.4, 54, 6)]),
                ("S", 4, "head", "I/O", "grey", [(-8, 44, 19), (-13, 51, 15), (-19.6, 54.4, 5)]),
                ("head", "VCC", "belly", "VCC", "red", [(-16, 57, 8), (-2, 57.4, 13), (14, 57, 15.4), (23, 55, 17)]),
                (
                    "head",
                    "GND",
                    "belly",
                    "GND",
                    "black",
                    [(-17, 55.6, 9), (-2, 56, 14), (14, 55.6, 16.4), (22, 50, 18.4)],
                ),
                ("S", 5, "belly", "I/O", "grey", [(9, 44, 19), (18, 48.6, 18.6)]),
                ("S", 6, "light", "5V", "grey", [(-3, 29, 20.8), (-11.6, 23, 21)]),
                ("S", 7, "light", "DIN", "grey", [(-1.4, 29, 20), (-10.2, 23.8, 20.2)]),
                (
                    "belly",
                    "GND",
                    "light",
                    "GND",
                    "black",
                    [(24, 41, 18.6), (24.4, 33, 18), (21, 21, 20), (12, 16.4, 21.8)],
                ),
            ]
        return W

    def path(s, m, n, m2, n2, V):
        P, Q = s.end(m, n), s.end(m2, n2)
        R = []
        for v in V:  # where a part still stands off, the wire near it goes along
            v = np.array(v, float)
            near = [x for x in ("light", "head", "belly") if x in s.out and x in (m, m2)]
            for name in near + ["screen"] * ("screen" in s.out):  # always in this order, so every run draws the same
                v = v + np.array(s.out[name], float) * max(
                    0, 1 - np.linalg.norm(v - s.home[name]) / (26 if name != "screen" else 60)
                )
            R.append(v)
        return P + R + Q[::-1]

    def parts(s, ribbon=True, up=False):
        b, S = s.b, s.S
        q = []
        for m, n, m2, n2, c, V in s.ways():
            P = s.path(m, n, m2, n2, V)
            q.append(lead(P, c, 0.52))
            q += [dot(e, 0.75) for e, w in ((P[0], m), (P[-1], m2)) if w != "S"]
        for sg in b.halls:
            x, y = sg * (b.W / 2 - 11.7), CAD.MAG_Y
            q.append((tube([(x, y, 14.5), (x, y, 2.6)], 0.66, 14), (30, 30, 34)))
        out = [Part(q, "loom")] + [getattr(s.f, m)().move(v) for m, v in s.loose.items()]
        for p in out[1:]:
            p.name = "loose"
        if ribbon:
            # 8 cm of flat cable: over the top edge of the body, or (for a look from below) hanging out of the back.
            # Red edge: on the right as seen from behind.
            r = []
            X = -7 if isinstance(up, bool) else up
            t = b.top + 2.2
            e = np.array((-7, S[1] - 16, -36.0))
            for i in range(10):
                o = -5.72 + 1.27 * i
                q0 = S + (o, 0, 0)
                r.append(
                    (
                        tube(
                            (
                                [
                                    q0,
                                    q0 + (-0.6, 6, -3.4),
                                    (o + X, t - 11, -27),
                                    (o + X, t - 0.6, -31.5),
                                    (o + X, t, -24),
                                ]
                                if up
                                else [q0, q0 + (-0.6, 5, -5), q0 + (-3, 2, -18), e + (o, 6, 6), e + (o, 0, 0)]
                            ),
                            0.62,
                            8,
                        ),
                        K["red"] if i == 0 else K["grey"],
                    )
                )
            r += [
                (
                    (bx(X - 8.6, X + 8.6, t - 1.6, t + 4.4, -24, -15), K["dark"])
                    if up
                    else (bx(e[0] - 8.6, e[0] + 8.6, e[1] - 9, e[1], e[2] - 3, e[2] + 3), K["dark"])
                )
            ]
            out.append(Part(r, "ribbon"))
        return out
