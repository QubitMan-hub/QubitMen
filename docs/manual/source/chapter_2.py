"""Chapters 2 and 3: the wires of the face (flat on the table, then a first wake-up), and the power parts."""

from chapter_1 import *

ident = np.eye(3)


def icons2(bot):
    f = Face(bot)
    kinds = {q[2] for q in f.b.screens}
    icon("screen", [screen("1.3" if "1.3" in kinds else "0.96")], yaw=-25, pitch=8, w=17, h=15)
    icon("touch", [touchpad()], yaw=20, pitch=-20, w=18, h=13)
    icon("light", [ledboard()], yaw=-28, pitch=14, w=13, h=13)
    icon("hall", [hall(9)], yaw=-22, pitch=12, w=9, h=14)
    icon(
        "ribbon",
        [
            Part(
                [
                    (tube([(0, 1.27 * i, 0), (46, 1.27 * i, 0)], 0.62, 8), K["red"] if i == 9 else K["grey"])
                    for i in range(10)
                ]
                + [(bx(-6, 0, -2.4, 14, -2, 5), K["dark"]), (bx(46, 52, -2.4, 14, -2, 5), K["dark"])],
                "ribbon",
            )
        ],
        yaw=-15,
        pitch=35,
        w=30,
        h=12,
    )
    icon("charger", [charger(False)], yaw=-20, pitch=-32, w=13, h=15)
    icon("charger3k", [charger()], yaw=-20, pitch=-32, w=13, h=15)
    icon("booster", [booster()], yaw=-14, pitch=-35, w=25, h=13)
    icon("switch", [switch()], yaw=205, pitch=18, w=15, h=13)
    icon("speaker", [speaker()], yaw=-28, pitch=18, w=12, h=12)
    icon(
        "battery",
        [
            battery(
                [
                    ([(19.7, 40.6, 1), (25, 40, 1), (31, 40, 4)], "red"),
                    ([(19.7, 38.6, 1), (25, 38, 0), (31, 38, 2)], "black"),
                ]
            )
        ],
        yaw=-28,
        pitch=42,
        w=23,
        h=14,
    )
    icon("sma", [sm("a")], yaw=-35, pitch=30, w=17, h=11)
    icon("smb", [sm("b")], yaw=35, pitch=30, w=17, h=11)
    icon("xh3lead", [plug_flat(3, 24)], yaw=-20, pitch=40, w=24, h=12)
    icon("xh2lead", [plug_flat(2, 24)], yaw=-20, pitch=40, w=24, h=11)
    for c in ("red", "black", "orange", "yellow"):
        icon(
            "wire_" + c,
            [
                Part(
                    [
                        (tube([(-12, 0, 0), (-5, 3, 0), (5, -3, 0), (12, 0, 0)], 0.8), K[c]),
                        (tube([(-15, -0.6, 0), (-12, 0, 0)], 0.45, 8, False), K["copper"]),
                        (tube([(12, 0, 0), (15, 0.6, 0)], 0.45, 8, False), K["copper"]),
                    ],
                    c,
                )
            ],
            yaw=0,
            pitch=0,
            w=19,
            h=8,
        )


def plug_flat(n, L, cols=None):  # white plug lying down, wires to the right
    cols = cols or ({3: ["yellow", "black", "red"], 2: ["red", "black"]}[n])
    H = n * 1.25 + 0.9
    q = [(bx(-7.6, 0, -H, H, -2, 2), K["white"]), (bx(-6.6, -0.3, -1, 1, 2, 2.9), K["white"])]
    for i, c in enumerate(cols):
        y = (n - 1) * 1.27 - 2.54 * i
        q.append(lead([(0, y, 0), (L * 0.5, y * 1.3, 0), (L, y * 1.8, 0)], c, 0.7))
    return Part(q, f"xh{n}lead")


def lengths(bot):  # how long each wire of the face must be, from the real places in the body
    f = Face(bot)
    b = f.b
    top = lambda i: np.array((b.scr[i]["x"], b.scr[i]["yc"] + b.scr[i]["ph"] / 2, b.scr[i]["zp"] - 3))
    at = {
        "head": np.array((b.head, b.top - 4, -4)),
        "light": np.array((0, b.lens[0], b.cup_end)),
        "hallR": np.array((b.W / 2 - 12, 27, 15)),
        "hallL": np.array((-b.W / 2 + 12, 27, 15)),
    }
    for i in range(len(b.scr)):
        at[f"screen{i}"] = top(i)
    side, a, y = b.belly
    at["belly"] = np.array((a, y - 4, b.zf - 6)) if side == "front" else np.array((b.W / 2 - 6, y - 4, 0))
    h = Harness(bot)
    L = lambda p, q: int(
        math.ceil((np.abs(at[p] - at[q]).sum() * 1.05 + (65 if {p, q} == {"hallR", "hallL"} else 25)) / 10) * 10
    )
    return [(a, b_, L(a, b_)) for a, b_ in h.red], [(a, b_, L(a, b_)) for a, b_ in h.black]


NAME = dict(
    screen0="screen",
    screen1="screen",
    head="head pad",
    belly="belly pad",
    light="light",
    hallR="sensor R",
    hallL="sensor L",
)


def nm(bot, m):
    return (
        {"screen0": "screen B", "screen1": "screen A"}.get(m, NAME[m])
        if bot == "bo"
        else "side pad" if bot == "eve" and m == "belly" else NAME[m]
    )


def ruler(rows, w, x0=46):  # wires in real size: lay yours on the paper
    s = ""
    y = 5
    for col, L, t in rows:
        s += f'<text x="0" y="{y+1.4}" font-size="3.7" font-weight="700">{t}</text><line x1="{x0}" y1="{y}" x2="{x0+L}" y2="{y}" stroke="{col}" stroke-width="1.7" stroke-linecap="round"/><text x="{x0+L+2.5}" y="{y+1.4}" font-size="3.7" font-weight="800">{L} mm</text>'
        y += 7.6
    return f'<svg width="{w}mm" height="{y}mm" viewBox="0 0 {w} {y}">{s}</svg>'


def chapter2(B, bot):
    B.restart("2  Face wires")
    h = Harness(bot)
    mods = h.modules()
    rib = h.ribbon()
    cam = dict(yaw=0, pitch=6, pad=0.02)
    red, blk = lengths(bot)
    allp = mods + [rib] + h.wires() + h.extra()
    fullm = boxp(
        *[
            tuple(q)
            for q in (
                np.min(
                    [
                        p.box[0]
                        for p in mods
                        + h.wires()[:0]
                        + [h.blackwire(i) for i in range(len(h.black))]
                        + [h.redwire(i) for i in range(len(h.red))]
                    ],
                    0,
                ),
                np.max(
                    [
                        p.box[1]
                        for p in mods
                        + [h.blackwire(i) for i in range(len(h.black))]
                        + [h.redwire(i) for i in range(len(h.red))]
                    ],
                    0,
                ),
            )
        ]
    )
    full = boxp(*[tuple(q) for q in (np.min([p.box[0] for p in allp], 0), np.max([p.box[1] for p in allp], 0))])
    lab = lambda only=None: [
        ((*h.at[m], 3), nm(bot, m), *D.get(m, (0, 0))) for m in h.mods if only is None or m in only
    ]
    D = dict(
        screen0=(0, 0), screen1=(0, 0), head=(0, -11), belly=(0, -11), light=(17, -5), hallR=(-3, -13), hallL=(3, -13)
    )

    # 1 ribbon
    def rib2(w, H_):
        s = ""
        y0 = H_ * 0.25
        cx_ = w / 2
        for side in (-1, 1):
            for i in range(10):
                y = y0 + i * 1.5
                s += f'<line x1="{cx_+side*1.5}" y1="{y}" x2="{cx_+side*(w/2-12)}" y2="{y}" stroke="{"#d62828" if i == 0 else "#969aa0"}" stroke-width="1.35"/>'
            s += f'<rect x="{cx_+side*(w/2-8)-5}" y="{y0-3}" width="10" height="19.5" rx="1" fill="#42444a" stroke="#111" stroke-width=".4"/>'
        return (
            s
            + f'<path d="M{cx_} {y0-9} V{y0+22}" stroke="#111" stroke-width=".7" stroke-dasharray="2 1.4"/><text x="{cx_}" y="{y0-11}" font-size="4.6" font-weight="800" text-anchor="middle">cut here: 15 cm + 15 cm</text><text x="{cx_}" y="{y0+31}" font-size="3.9" font-weight="700" text-anchor="middle">Keep the other half for the next bot.</text>'
        )

    def fan(w, H_):
        s = ""
        y0 = H_ / 2
        s += f'<rect x="4" y="{y0-10}" width="9" height="20" rx="1" fill="#42444a" stroke="#111" stroke-width=".4"/><path d="M8.5 {y0-13.4} l-1.8 -3.2 h3.6 Z" fill="#111"/>'
        for i in range(10):
            y = y0 - 6.75 + 1.5 * i
            Y_ = y0 - 27 + 6 * i
            s += f'<path d="M13 {y} H{w*.42} C{w*.6} {y} {w*.6} {Y_} {w*.76} {Y_} H{w-17}" fill="none" stroke="{"#d62828" if i == 0 else "#969aa0"}" stroke-width="1.35"/><path d="M{w-17} {Y_} h4" stroke="#ce8042" stroke-width=".9"/><circle cx="{w-8}" cy="{Y_}" r="2.5" fill="#ffd400" stroke="#111" stroke-width=".4"/><text x="{w-8}" y="{Y_+1.2}" font-size="3.4" font-weight="800" text-anchor="middle">{i+1}</text>'
        return (
            s
            + f'<text x="{w*.59}" y="{y0+38}" font-size="3.9" font-weight="700" text-anchor="middle">split 7 cm, bare 3 mm</text>'
        )

    B.page(
        Step(
            Flat(rib2),
            [("ribbon", 1, "10 wires, 2.54 mm")],
            "Cut the cable in the middle. One half is for this bot.",
            inset=[
                Flat(
                    lambda w, H_: f'<g transform="translate({w/2},{H_/2})"><rect x="-22" y="-7" width="44" height="14" rx="1" fill="#42444a" stroke="#111" stroke-width=".4"/>'
                    + "".join(
                        f'<rect x="{-10.7+4.6*i}" y="{-4+4.6*j}" width="2.6" height="2.6" fill="#111"/>'
                        for i in range(5)
                        for j in range(2)
                    )
                    + '<path d="M-17 4.6 l-2 3.6 h4 Z" transform="translate(0,-6)" fill="#fff"/><text x="-17" y="13" font-size="4" font-weight="800" text-anchor="middle">&#9650; hole 1</text><path d="M-9.4 1.9 C-9.4 -14 -30 -12 -33 -12" fill="none" stroke="#d62828" stroke-width="1.4"/></g>',
                    cap="Hole 1 is next to the small triangle",
                )
            ],
        ),
        Step(
            Flat(fan),
            [],
            "Split the ends and bare them. Put tape with a number on each wire. The red wire is number 1.",
        ),
    )
    R0 = Rack(bot)
    bd0 = R0.board()
    B.page(
        Step(
            Pic(
                [bd0, R0.ribbon().move((0, 9, 0))],
                new=["ribbon"],
                arrows=[((7.6, 78, 2), (7.6, 68, 2))],
                tags=[
                    ((0, Y + 19, 6), "red edge left", -26, 6),
                    (P("BRAIN", 1, 9), "hole 2", -24, -2),
                    (P("BRAIN", 2, 9), "hole 3", -14, -14),
                ],
                yaw=-24,
                pitch=40,
            ),
            [],
            "The brain is **out**. Plug the ribbon in. Beep test in the back socket, counted from the USB side. Use a cut-off resistor leg to reach into the holes.",
            check="**Hole 3** beeps with the **red** wire. **Hole 2** beeps with the **last** wire.",
            stop="The other way round? Then your cable is numbered from the other edge: turn all your number tapes round, 1 is the wire that beeps with hole 3.",
        ),
        Step(
            Flat(orders),
            [],
            "Both kinds of screen are sold. **Read the letters** on yours, never count the pins.",
            inset=[Flat(jumpers, cap="Touch pads: the spots A and B stay empty")],
            stop="A screen with + and - swapped dies in a second.",
        ),
    )
    if h.b.halls:
        n_ = len(h.b.halls)
        B.page(
            Step(
                Pic(
                    [hall(12)],
                    yaw=0,
                    pitch=2,
                    tags=[
                        ((-1.27, -11, 0), "3V3", -15, 8),
                        ((0, -11, 0), "GND", 0, 13),
                        ((1.27, -11, 0), "signal", 15, 8),
                    ],
                ),
                [("hall", n_)],
                "The magnet sensor. The print looks at you, legs down.",
                check="The print must contain **49E**.",
                stop="3144, 44E or A3144 look the same but only know yes and no. Do not use them.",
            ),
            Step(
                Flat(halltest),
                [],
                f"Test {'it' if n_ == 1 else 'both'} with two **fresh** AA cells, not rechargeable. Spread the legs a little and hold the wires on with small clips. Do not solder yet.",
                inset=[
                    Pic(
                        [hall(12), magnet().move((0, 1.5, 11))],
                        new=["magnet"],
                        arrows=[((0, 1.5, 8.6), (0, 1.5, 1.6))],
                        yaw=-52,
                        pitch=16,
                        box=boxp((-4, -6, 0), (4, 6, 12)),
                        cap="Magnet flat in front of the print",
                    )
                ],
                check="About half of what the two cells give (1.3 to 1.7 V). The magnet moves it by more than 0.2 V.",
                split=0.66,
            ),
        )
    # 2 the lengths of the jumpers, real size
    K_ = lambda rows, c: [(c, L, f"{nm(bot, a)} - {nm(bot, b_)}") for a, b_, L in rows]
    ex = [("#e0b000", 60, "SCL: A - B"), ("#e0b000", 60, "SDA: A - B")] if bot == "bo" else []
    B.n += 1
    B.raw(
        f'<div class="bagtag">{B.bag}</div><div class="top" style="height:16mm"><div class="num">{B.n}</div><h2 style="padding-top:2mm">Cut these wires. Real size: lay yours on the paper.</h2></div><div class="card">{ruler(K_(blk, "#222") + K_(red, "#d62828") + ex, 272, 52)}</div><p class="say" style="margin-top:4mm">Thin soft wire (28 or 30 AWG). Bare 3 mm at both ends. Print this booklet at 100 %, or use the numbers.</p>'
    )
    # 3 to 5 wires
    f1_ = "screen1" if bot == "bo" else "screen0"

    def near(m):
        c = np.array((*h.at[m][:2], 0), float)
        d = {"light": (9, 8), "head": (11, 8)}.get(m, (12, 8.5) if m.startswith("hall") else (13, 9))
        c = c + ((0, 14, 0) if m.startswith("screen") else (0, -5.5, 0) if m.startswith("hall") else (0, -4, 0))
        return boxp((c[0] - d[0], c[1] - d[1], 0), (c[0] + d[0], c[1] + d[1], 0))

    H2 = {
        "screen0": (0, 12),
        "screen1": (0, 12),
        "head": (0, 9),
        "belly": (0, 12),
        "light": (12, 9),
        "hallR": (0, 9),
        "hallL": (0, 9),
    }
    bl = [h.blackwire(i) for i in range(len(h.black))]
    rd = [h.redwire(i) for i in range(len(h.red))]
    xt = h.extra()
    need = [("screen", 2 if bot == "bo" else 1), ("touch", 2), ("light", 1)] + (
        [("hall", len(h.b.halls))] if h.b.halls else []
    )
    B.page(
        Step(
            Pic(mods + bl, new=[p.name for p in bl], tags=lab(), box=fullm, **cam),
            need + [("wire_black", len(bl))],
            "Boards: back side **up**."
            + (" Sensors: **print up**." if h.b.halls else "")
            + " Black wires join every **GND**. Two wires in one hole: push both in first, then solder once."
            + (
                " On a sensor: slide a sleeve on first, solder to the **middle** leg, then pull the sleeve over all its bare metal."
                if h.b.halls
                else ""
            ),
            stop="Read the names printed on YOUR parts. On some screens GND and VCC are swapped.",
            inset=[
                Pic(
                    mods + bl,
                    new=[p.name for p in bl],
                    box=near(m),
                    cap=nm(bot, m) + (": middle leg, with sleeve" if m.startswith("hall") else ""),
                    **cam,
                )
                for m in [f1_, "light"] + (["hallR"] if h.b.halls else [])
            ],
        )
    )
    fb = [fade(q, 0.30) for q in bl]
    B.page(
        Step(
            Pic(mods + fb + rd + xt, new=[p.name for p in rd + xt], tags=lab(), box=fullm, **cam),
            [("wire_red", len(rd))] + ([("wire_yellow", 2, "60 mm")] if bot == "bo" else []),
            "Red wires join every **VCC** (3.3 V). Two wires in one hole: push both in first, then solder once."
            + (" On a sensor that is the **left** leg." if h.b.halls else "")
            + (" The two yellow ones join SCL to SCL and SDA to SDA." if bot == "bo" else "")
            + " The light gets **no** red wire here.",
            inset=[
                Pic(
                    mods + fb + rd + xt,
                    new=[p.name for p in rd + xt],
                    box=near(m),
                    cap=nm(bot, m) + (": left leg" if m.startswith("hall") else ""),
                    **cam,
                )
                for m in [f1_, "head"] + (["hallR"] if h.b.halls else [])
            ],
        )
    )
    num = lambda ks: [h.numwire(k) for k in ks]
    g1 = [1, 2, 3, 10]
    g2 = [k for k in h.num if k not in g1]
    base = mods + [fade(q, 0.30) for q in bl + rd + xt] + [rib]

    def dots(ks):
        return [(h.end(k) + (2.5, 0, 1), str(k)) for k in ks] + [
            (h.pin(*h.num[k]), str(k), *SH.get((h.num[k][0], h.num[k][1]), (0, 7))) for k in ks
        ]

    f1 = "screen1" if bot == "bo" else "screen0"
    SH = {
        (f1, "VCC"): (2, 9),
        (f1, "GND"): (8, 8),
        (f1, "SCL"): (-4, 9),
        (f1, "SDA"): (-10, 8),
        ("head", "I/O"): (0, 8),
        ("belly", "I/O"): (0, 8),
        ("light", "5V"): (9, 3),
        ("light", "DIN"): (0, 9),
        ("hallR", "OUT"): (6, 6),
        ("hallL", "OUT"): (6, 6),
    }
    w1 = num(g1)
    w2 = num(g2)
    off = [k for k in (8, 9) if k not in h.num]
    B.page(
        Step(
            Pic(base + w1, new=[p.name for p in w1], dots=dots(g1), box=full, **cam),
            [("ribbon", 1, "your half")],
            "**1** to VCC, **2** to SCL, **3** to SDA, **10** to GND, all on "
            + ("screen A." if bot == "bo" else "the screen."),
            stop=("These four" if bot == "bo" else "VCC and GND")
            + " already have a wire. Melt that solder and push the new wire in beside it.",
            inset=[Pic(base + w1, new=[p.name for p in w1], box=near(f1), cap=nm(bot, f1), **cam)],
            split=0.68,
        )
    )
    T = {
        4: "**4** head I/O",
        5: f"**5** {'side' if bot == 'eve' else 'belly'} I/O",
        6: "**6** light 5V",
        7: "**7** light **DIN** (never DO)",
        8: "**8** right sensor OUT",
        9: "**9** left sensor OUT",
    }
    B.page(
        Step(
            Pic(base + [fade(q) for q in w1] + w2, new=[p.name for p in w2], dots=dots(g2), box=full, **cam),
            [],
            ", ".join(T[k] for k in g2)
            + "."
            + (f" Not used here: **{' and '.join(map(str, off))}**. Cut short and tape." if off else ""),
            inset=[
                Pic(base + [fade(q, 0.30) for q in w1] + w2, new=[p.name for p in w2], box=near(m), cap=c, **cam)
                for m, c in [("light", "light: 6 and 7"), ("head", "head pad: 4")]
                + ([("hallR", "sensor R: 8, right leg")] if h.b.halls else [])
            ],
        )
    )
    kd = "1.3" if bot == "ally" else "0.96"
    sc0 = screen(kd)
    tips = lambda pts, z0, z1, n: Part([(cyl("z", x, y, 0.5, z0, z1, 14), K["silver"]) for x, y in pts], n)
    glass = merge([sc0, tips([scr_pin(kd, i)[:2] for i in range(4)], 0, 2.6, "t")], "glass")
    smooth = merge([touchpad(), tips(TP.values(), -2.6, 0, "t")], "smooth").move((0, 0, 0), FLIP)
    gx = 28 if bot == "ally" else 24
    B.page(
        Step(
            Pic(
                [glass.move((-gx / 2, 0, 0)), smooth.move((gx / 2, 6, 0)), smooth.move((gx / 2, -9, 0))],
                yaw=-20,
                pitch=34,
                tags=[
                    ((-gx / 2 + scr_pin(kd, 3)[0], scr_pin(kd, 3)[1], 2.4), "cut", 12, -9),
                    ((gx / 2 + 2.54, 1.8, 2.4), "cut", 13, 7),
                ],
            ),
            [],
            "Turn the "
            + ("screens" if bot == "bo" else "screen")
            + " and both pads over. Cut the wire tips that stick out.",
            inset=[Flat(tipcut(1), cap="Screen: under 1 mm"), Flat(tipcut(0), cap="Pads: flat with the board")],
        ),
        Step(
            Pic(
                [bd0, R0.ribbon()],
                new=["ribbon"],
                tags=[(P("BRAIN", 1, 9), "hole 2", -24, -2), (P("BRAIN", 2, 9), "hole 3", -14, -14)],
                yaw=-24,
                pitch=40,
            ),
            [],
            "Ribbon in the brain board, brain **out**. Beep test in the back socket.",
            inset=[Pic(base + w1 + w2, box=near("light"), cap="On the light: 5V and GND must not beep", **cam)],
            check="Hole 3 beeps with every **VCC**, hole 2 with every **GND**.",
            stop="Holes 1, 2 and 3 must not beep with each other. On the light, 5V and GND must not beep either. If they do: no USB, find the touching wires.",
            split=0.60,
        ),
    )
    wake(B, bot)


def code(rows):
    return (
        "<table>" + "".join(f'<tr><th style="width:62mm">{E(a)}</th><td>{E(b)}</td></tr>' for a, b in rows) + "</table>"
    )


def wake(B, bot):
    b = Face(bot).b
    R_ = Rack(bot)
    bd = R_.board()
    br = brain()
    B.n += 1
    B.load = B.n
    B.raw(
        f'<div class="bagtag">{B.bag}</div><div class="top" style="height:15mm"><div class="num">{B.n}</div><h2 style="padding-top:2mm">Load the program into the brain</h2></div><div style="display:flex;gap:6mm"><div style="width:168mm">'
        + code(
            [
                (
                    "1  Get the files",
                    "the folder you downloaded at the start (github.com/QubitMan-hub/QubitMen, **Code**, **Download ZIP**)",
                ),
                ("2  Get the program", "**Arduino IDE 2** from arduino.cc"),
                ("3  Boards Manager", "install **esp32 by Espressif**"),
                ("4  Library Manager", "install **U8g2** and **Adafruit NeoPixel**"),
                ("5  Open", "firmware / qubitmen / qubitmen.ino"),
                ("6  Tools > Board", "**ESP32C3 Dev Module**"),
                ("7  Tools > USB CDC On Boot", "**Enabled**"),
                ("8  Tools > Partition Scheme", "**Minimal SPIFFS (1.9MB APP with OTA)**"),
                ("9  Tools > Port", "the one that appears when you plug the brain in"),
                ("10  Upload (arrow button)", "wait for 100 %"),
                ("11  Tools > Serial Monitor", f"115200, New Line. Type  **name {bot}**  and press Enter"),
            ]
        )
        + '</div><div style="flex:1">'
        + Pic([br], yaw=-30, pitch=38, cap="A USB-C cable that carries data. Many charging cables do not.").html(
            104, 74
        )
        + '<div class="stop" style="height:22mm"><i>!</i><span>No port? Hold BOOT, tap RESET, let go of BOOT, upload again. Still none: try another cable.</span></div></div></div><div style="margin-top:4mm">'
        + Flat(lambda w, h: ide(w, h, bot)).html(279, 78)
        + "</div>"
    )
    face = lambda w, H_: eyes_svg(bot, w, H_)
    B.page(
        Step(
            Pic(
                [bd, brain(9), R_.ribbon().move((0, 9, 0))],
                new=["brain", "ribbon"],
                arrows=[((-6, 82, -15), (-6, 72, -15)), ((7.6, 78, 2), (7.6, 68, 2))],
                tags=[((0, Y + 19, 6), "red edge left", -26, 6)],
                yaw=-24,
                pitch=34,
            ),
            [("brain", 1)],
            "**USB out.** Press the brain in, USB to the left. Press the ribbon plug in: its nose fits the gap.",
            inset=[
                Pic([bd, br], yaw=-24, pitch=34, mark="ok"),
                Pic(
                    [
                        bd,
                        br.move(
                            (0, 0, 0),
                            M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)),
                            ((PCB.BX[0] + PCB.BX[7]) / 2, 0, (PCB.BB + PCB.BF) / 2),
                        ),
                    ],
                    yaw=-24,
                    pitch=34,
                    mark="no",
                ),
            ],
        ),
        Step(
            Flat(face),
            [],
            "Plug in USB. After a few seconds the bot looks at you and the light glows soft blue. Touch both pads: it reacts.",
            check=("Both eyes" if bot == "bo" else "Eyes")
            + ", blue light and both pads work? The hardest part is done.",
            stop="Nothing, or something gets warm? Pull USB out. Go to page **@WRONG@**.",
        ),
    )
    off_ = Step(
        Pic(
            [bd, brain(15), R_.ribbon().move((0, 13, 0))],
            new=["brain", "ribbon"],
            arrows=[((-19, Y + 17, -15), (-19, Y + 30, -15)), ((21, Y + 14, 2), (21, Y + 27, 2))],
            tags=[((-6, Y + 27, -15), f"label: {bot.upper()}", -4, -16)],
            yaw=-24,
            pitch=34,
        ),
        [],
        f"USB out. Stick a label on the brain: **{bot.upper()}**. Take the brain and the ribbon off the board again.",
    )
    if b.halls:
        B.page(
            Step(
                Flat(lambda w, h: serial(w, h, bot)),
                [],
                "No magnet nearby. Type **status** and press Enter.",
                check=("Magnet left and Magnet right show" if bot == "bo" else "Magnet right shows")
                + " 1400 to 1900 mV.",
                stop="Another number? Look at the three legs of " + ("that" if bot == "bo" else "the") + " sensor.",
            ),
            off_,
        )
    else:
        B.page(off_)


def tipcut(up):  # side view: a wire tip on the smooth side, and where to cut it
    def f(w, h):
        c, y = w / 2, h * 0.62
        cut = y - (4.6 if up else 0.6)
        s = (
            f'<rect x="{c-22}" y="{y}" width="44" height="5" fill="{"#1c2f66" if up else "#c8242c"}" stroke="#111" stroke-width=".5"/>'
            + (
                f'<rect x="{c-22}" y="{y-4}" width="22" height="4" fill="#15161a" stroke="#111" stroke-width=".4"/><text x="{c-11}" y="{y-6}" font-size="4" font-weight="800" text-anchor="middle">glass</text>'
                if up
                else ""
            )
        )
        s += f'<path d="M{c+9} {y+9} V{y-14}" stroke="#b9bec5" stroke-width="2"/><path d="M{c+5} {y+.2} Q{c+7.6} {y-.6} {c+8} {y-3.4} H{c+10} Q{c+10.4} {y-.6} {c+13} {y+.2} Z" fill="#d9dde2" stroke="#111" stroke-width=".4"/>'
        return (
            s
            + f'<path d="M{c+1} {cut} h16" stroke="#e4002b" stroke-width="1.1" stroke-dasharray="2 1.2"/>'
            + arrow_svg((c + 27, cut), (c + 19, cut), 2.0)
        )

    return f


def serial(w, h, bot):  # what the Serial Monitor answers
    x, y, W = w / 2 - 60, h / 2 - 36, 120
    rows = (
        ["status", f"I am {bot.capitalize()}. Bots in the air: ...", "Battery 0.00 V (none)   screens 1"]
        + (["Magnet left  1650 mV, ..."] if bot == "bo" else [])
        + ["Magnet right 1650 mV, ..."]
    )
    s = f'<rect x="{x}" y="{y}" width="{W}" height="72" rx="2.4" fill="#fff" stroke="#111" stroke-width=".7"/><rect x="{x}" y="{y}" width="{W}" height="10" rx="2.4" fill="#12808a"/><text x="{x+5}" y="{y+6.8}" font-size="4.6" font-weight="800" fill="#fff">Serial Monitor</text><rect x="{x+5}" y="{y+14}" width="{W-10}" height="9" fill="#fff" stroke="#111" stroke-width=".6"/><text x="{x+8}" y="{y+20.2}" font-size="5" font-weight="700" font-family="Consolas,monospace">status</text>'
    for i, t in enumerate(rows[1:]):
        Y_ = y + 32 + 8.4 * i
        m = t.startswith("Magnet")
        s += (
            (f'<rect x="{x+4}" y="{Y_-5}" width="{W-8}" height="7.2" rx="1" fill="#ffd400"/>' if m else "")
            + f'<text x="{x+7}" y="{Y_}" font-size="{4.6 if m else 4}" font-weight="{800 if m else 400}" font-family="Consolas,monospace" xml:space="preserve">{t}</text>'
        )
    return s


def ide(w, h, bot):  # where to press in the Arduino window
    x, y, W, H_ = 26, 2, 170, h - 4
    dot_ = (
        lambda X, Y_, t: f'<circle cx="{X}" cy="{Y_}" r="4.4" fill="#ffd400" stroke="#111" stroke-width=".5"/><text x="{X}" y="{Y_+1.9}" font-size="{5.2 if len(t) < 2 else 4.6}" font-weight="900" text-anchor="middle">{t}</text>'
    )
    s = f'<rect x="{x}" y="{y}" width="{W}" height="{H_}" rx="2.4" fill="#fff" stroke="#111" stroke-width=".7"/><path d="M{x} {y+8} H{x+W}" stroke="#7d93a3" stroke-width=".4"/><text x="{x+5}" y="{y+5.6}" font-size="3.8" xml:space="preserve">File    Edit    Sketch    <tspan font-weight="800">Tools</tspan>    Help</text><rect x="{x}" y="{y+8}" width="{W}" height="11" fill="#12808a"/><circle cx="{x+8}" cy="{y+13.5}" r="3.6" fill="#fff"/><path d="M{x+6.2} {y+13.6} l1.4 1.5 l2.6 -3" fill="none" stroke="#12808a" stroke-width="1"/><circle cx="{x+18}" cy="{y+13.5}" r="3.6" fill="#ffd400" stroke="#111" stroke-width=".5"/><path d="M{x+15.8} {y+13.5} h4 m-1.7 -1.7 l1.8 1.7 l-1.8 1.7" fill="none" stroke="#111" stroke-width=".9"/><rect x="{x+27}" y="{y+10}" width="58" height="7" rx="1" fill="#fff"/><text x="{x+30}" y="{y+14.9}" font-size="3.8" font-weight="700">ESP32C3 Dev Module</text>'
    s += f'<text x="{x+6}" y="{y+27.6}" font-size="3.7" fill="#4b5b68" font-family="Consolas,monospace">// QubitMen: the program on the bots</text><path d="M{x+6} {y+31} h70 M{x+6} {y+35} h96 M{x+6} {y+39} h52" stroke="#c3ced6" stroke-width="1.3"/><rect x="{x}" y="{y+44}" width="{W}" height="{H_-44}" fill="#e9eef2" stroke="#7d93a3" stroke-width=".4"/><text x="{x+5}" y="{y+49.4}" font-size="3.8" font-weight="800">Serial Monitor</text><rect x="{x+5}" y="{y+51.6}" width="86" height="7" fill="#fff" stroke="#111" stroke-width=".5"/><text x="{x+8}" y="{y+56.6}" font-size="4.2" font-weight="700" font-family="Consolas,monospace">name {bot}</text><rect x="{x+95}" y="{y+51.6}" width="28" height="7" fill="#fff" stroke="#7d93a3" stroke-width=".4"/><text x="{x+98}" y="{y+56.4}" font-size="3.6">New Line</text><rect x="{x+127}" y="{y+51.6}" width="36" height="7" fill="#fff" stroke="#7d93a3" stroke-width=".4"/><text x="{x+130}" y="{y+56.4}" font-size="3.6">115200 baud</text><text x="{x+6}" y="{y+65}" font-size="3.7" font-family="Consolas,monospace">I am {bot.capitalize()} now. Starting again.</text>'
    tip = (
        lambda Y_, n, t, X2, Y2: f'<path d="M{x+W+7} {Y_} H{X2+3} L{X2} {Y2}" fill="none" stroke="#111" stroke-width=".5"/>{dot_(x+W+8, Y_, n)}<text x="{x+W+15}" y="{Y_+1.5}" font-size="4.2" font-weight="800">{t}</text>'
    )
    return (
        s
        + dot_(x - 9, y + 4, "7")
        + f'<path d="M{x-4.4} {y+4} H{x+3} " stroke="#111" stroke-width=".5"/><text x="{x-9}" y="{y+13}" font-size="3.6" font-weight="800" text-anchor="middle">7, 8, 9</text><text x="{x-9}" y="{y+17.4}" font-size="3.6" font-weight="800" text-anchor="middle">in Tools</text>'
        + tip(y + 11.5, "6", "the right board", x + 85, y + 12.5)
        + tip(y + 21.6, "10", "Upload", x + 20.5, y + 17)
        + tip(y + 48, "11", "type here, Enter", x + 91, y + 53)
    )


def orders(w, h):
    s = ""
    for k, names in enumerate((("GND", "VCC", "SCL", "SDA"), ("VCC", "GND", "SCL", "SDA"))):
        x, y = w * (0.27 + 0.46 * k), h * 0.5
        s += (
            f'<g transform="translate({x},{y})"><rect x="-25" y="-24" width="50" height="48" rx="2" fill="#1c2f66" stroke="#111" stroke-width=".6"/><rect x="-22" y="-8" width="44" height="26" rx="1" fill="#15161a" stroke="#111" stroke-width=".4"/>'
            + "".join(
                f'<circle cx="{-13.5+9*i}" cy="-19.5" r="1.9" fill="#dcb24a" stroke="#111" stroke-width=".4"/><text x="{-13.5+9*i}" y="-12.6" font-size="3.6" font-weight="800" fill="{"#ff8a8a" if n == "VCC" else "#fff"}" text-anchor="middle">{n}</text>'
                for i, n in enumerate(names)
            )
            + "</g>"
        )
    return s


def jumpers(w, h):
    return (
        f'<g transform="translate({w/2},{h/2})"><rect x="-26" y="-13" width="52" height="26" rx="2" fill="#c8242c" stroke="#111" stroke-width=".6"/>'
        + "".join(
            f'<rect x="{x-3.4}" y="-5" width="3" height="4.6" fill="#dcb24a" stroke="#111" stroke-width=".3"/><rect x="{x+.4}" y="-5" width="3" height="4.6" fill="#dcb24a" stroke="#111" stroke-width=".3"/><text x="{x}" y="4.6" font-size="4.4" font-weight="900" fill="#fff" text-anchor="middle">{t}</text>'
            for x, t in ((-12, "A"), (12, "B"))
        )
        + "</g>"
    )


def clip_svg(x, y, col, turn=0):
    return f'<g transform="translate({x},{y}) rotate({turn})"><path d="M-1.6 -3.2 L-1 0 L-2.6 9 H2.6 L1 0 L1.6 -3.2" fill="{col}" stroke="#111" stroke-width=".45" stroke-linejoin="round"/><path d="M-1.6 -3.2 L1.6 -1.6 M1.6 -3.2 L-1.6 -1.6" stroke="#111" stroke-width=".4"/></g>'  # a small spring clip that holds a wire


def halltest(w, h):  # sensor on two AA cells, meter between signal and minus
    k = min(1, h / 104)
    return f'<g transform="translate({w/2},{h/2}) scale({k:.3f}) translate({-w/2},-52)">{halltest_(w, 104)}</g>'


def halltest_(w, h):
    x, y = w * 0.30, h * 0.24
    b_ = h * 0.78
    X0 = w * 0.10
    Xe = X0 + 64
    mx, my = w * 0.80, h * 0.40
    L = (x - 11, x, x + 11)
    aa = (
        lambda x0: f'<rect x="{x0}" y="{b_-5}" width="30" height="10" rx="1.6" fill="#3a6fb0" stroke="#111" stroke-width=".5"/><rect x="{x0+30}" y="{b_-2}" width="2" height="4" fill="#c4c8ce" stroke="#111" stroke-width=".4"/><text x="{x0+15}" y="{b_+1.7}" font-size="4.4" font-weight="800" fill="#fff" text-anchor="middle">AA</text>'
    )
    legs = "".join(
        f'<path d="M{x-6+6*i} {y+9} v5 L{L[i]} {y+19} v7" fill="none" stroke="#8d9298" stroke-width="1.6"/>'
        for i in range(3)
    )
    cy_ = y + 26
    rail = b_ - 13
    red = f'<path d="M{L[0]} {cy_+8} V{rail-1} H{x-3.2} a3.2 3.2 0 0 1 6.4 0 H{Xe+8} V{b_} H{Xe}" fill="none" stroke="#d62828" stroke-width="1.5"/>'
    black = f'<path d="M{L[1]} {cy_+8} V{rail+3} H{X0-6} V{b_} H{X0}" fill="none" stroke="#222" stroke-width="1.5"/>'
    probe = f'<path d="M{L[2]} {cy_+8} V{cy_+11} H{mx-19} V{my+27} H{mx-9} a3 3 0 0 1 6 0 H{mx+6} V{my+16.4}" fill="none" stroke="#e4002b" stroke-width="1.1"/><path d="M{X0-6} {b_} V{b_+10} H{mx-6} V{my+16.4}" fill="none" stroke="#111" stroke-width="1"/>'
    tag = lambda X, Y_, t: f'<text x="{X}" y="{Y_}" font-size="3.6" font-weight="800" text-anchor="middle">{t}</text>'
    return (
        black
        + red
        + probe
        + legs
        + clip_svg(L[0], cy_, "#e4002b")
        + clip_svg(L[1], cy_, "#33363c")
        + clip_svg(L[2], cy_, "#ffd400")
        + f'<path d="M{x-10} {y+9} V{y-8} l4 -4 h12 l4 4 V{y+9} Z" fill="#26282e" stroke="#111" stroke-width=".6"/><text x="{x}" y="{y+3}" font-size="5.4" font-weight="800" fill="#fff" text-anchor="middle">49E</text>{aa(X0)}{aa(X0+32)}<text x="{Xe+3.4}" y="{b_+8}" font-size="6" font-weight="900" text-anchor="middle">+</text><text x="{X0-2.6}" y="{b_-3}" font-size="6" font-weight="900" text-anchor="middle">-</text>'
        + f'<g transform="translate({mx-w/2},{my-h/2})">{meter(w, h, None, "1.5")}</g>'
        + tag(mx, my - 21.5, "20 V range")
        + tag(L[2] + 15, cy_ + 4, "red probe:")
        + tag(L[2] + 15, cy_ + 8.4, "right leg")
        + tag(X0 + 22, b_ + 14.6, "black probe: minus")
    )


def eyes_svg(bot, w, h):
    c, d = w / 2, h / 2
    s = min(w / 70, h / 44)
    g = f'<g transform="translate({c},{d}) scale({s})">'
    scr = (
        lambda x, W_: f'<rect x="{x-W_/2}" y="-13" width="{W_}" height="26" rx="2" fill="#26282e" stroke="#111" stroke-width=".6"/>'
    )
    if bot == "bo":
        g += "".join(scr(x, 30) + f'<path d="M{x-8} -2 h16 a8 9 0 0 1 -16 0 Z" fill="#fff"/>' for x in (-17, 17))
    else:
        k = 1 if bot == "ally" else 0.85
        g += scr(0, 52) + "".join(
            f'<rect x="{x-4*k}" y="{-7.4*k}" width="{8*k}" height="{14.8*k}" rx="{3.8*k}" fill="#fff"/>'
            for x in (-10.5 * k, 10.5 * k)
        )
    return g + "</g>"
