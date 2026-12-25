"""Chapter 1: the brain board. The same for all three bots, apart from the name."""

from scene import *
from book import *

CAM = dict(yaw=-24, pitch=52)


def P(n, i=0, up=0):
    l = PCB.P[n][2][i]
    return np.array((l[1], Y + up, l[2]))


def mid(n, up=2):
    return (P(n, 0) + P(n, -1)) / 2 + (0, up, 0)


def loose(n, d):
    return small(n).move(d)


def one(n, d=(0, 0, 0)):
    k = PCB.P[n]
    L = k[2]
    c = np.array((sum(l[1] for l in L) / len(L), Y, sum(l[2] for l in L) / len(L)))
    return small(n).move(-c)


def res_icon(name, code):
    icon(
        name,
        [
            Part(
                res((-6, 0, 0), (6, 0, 0), BANDS[code], 1.15 if code != "47" else 1.75, 6.3 if code != "47" else 9.2),
                name,
            )
        ],
        yaw=-20,
        pitch=35,
        w=19,
        h=11,
    )


def icons1():
    for c in ("10k", "100k", "1k", "470", "330", "47", "3k"):
        res_icon("r" + c, c)
    for n, i in (
        ("D1", "5819"),
        ("D2", "4148"),
        ("C4", "104"),
        ("C2", "106"),
        ("Q1", "s8050"),
        ("POWER", "xh3"),
        ("SPEAKER", "xh2"),
        ("FRONT", "box"),
        ("C1", "470u"),
    ):
        icon(i, [one(n)], yaw=-28, pitch=30, w=17 if n not in ("FRONT",) else 22, h=13)
    s = small("BRAIN")
    icon(
        "socket",
        [
            Part(
                [(m, c) for m, c in [(bx(-10.2, 10.2, 0, 8.5, -1.25, 1.25), K["black"])]]
                + [
                    (bx(-8.89 + 2.54 * i - 0.45, -8.89 + 2.54 * i + 0.45, 8.5, 8.55, -0.45, 0.45), K["grey"])
                    for i in range(8)
                ]
                + [
                    (bx(-8.89 + 2.54 * i - 0.3, -8.89 + 2.54 * i + 0.3, -2.8, 0, -0.2, 0.2), K["silver"])
                    for i in range(8)
                ],
                "socket",
            )
        ],
        w=24,
        h=13,
    )
    icon("pcb", [pcb()], yaw=-24, pitch=50, w=20, h=14)
    icon("brain", [brain()], yaw=-28, pitch=35, w=19, h=14)
    icon(
        "pins8",
        [
            Part(
                [(bx(-10.2, 10.2, -1.25, 1.25, -1.25, 1.25), K["black"])]
                + [
                    (bx(-8.89 + 2.54 * i - 0.32, -8.89 + 2.54 * i + 0.32, -7.2, 4.4, -0.32, 0.32), K["gold"])
                    for i in range(8)
                ],
                "pins8",
            )
        ],
        w=23,
        h=13,
    )
    icon(
        "pins7",
        [
            Part(
                [(bx(-10.2, 10.2, -1.25, 1.25, -1.25, 1.25), K["black"])]
                + [
                    (bx(-8.89 + 2.54 * i - 0.32, -8.89 + 2.54 * i + 0.32, -7.2, 4.4, -0.32, 0.32), K["gold"])
                    for i in range(8)
                    if i != 5
                ],
                "pins7",
            )
        ],
        w=23,
        h=13,
    )
    icon("tail", [merge([dupont("pins", ("orange", "red", "brown"))], "tail")], w=20, h=12)


def meter(w, h, pts, big, col="#1a9c3e", small=""):  # a multimeter drawing: what the display should show
    return f'<g transform="translate({w/2},{h/2})"><rect x="-13" y="-19" width="26" height="38" rx="3" fill="#ffc400" stroke="#111" stroke-width=".6"/><rect x="-10" y="-15.5" width="20" height="10" rx="1" fill="#d6e6cf" stroke="#111" stroke-width=".4"/><text y="-8.3" font-size="{6.2 if len(big) < 5 else 4.4}" font-weight="800" text-anchor="middle">{big}</text><circle cy="3.6" r="6" fill="#333" stroke="#111"/><path d="M0 3.6 L3.4 -.6" stroke="#fff" stroke-width="1.2"/><circle cx="-6" cy="14.6" r="1.6" fill="#111"/><circle cx="6" cy="14.6" r="1.6" fill="#e4002b"/><text y="24" font-size="3.4" font-weight="700" text-anchor="middle">{small}</text></g>'


def solder_flat(kind):  # side view of one joint: good, too little, blob, leg too long
    def f(w, h):
        c = w / 2
        y = h * 0.60
        leg = dict(good=(6.5, 4.6), dry=(9, 1.6), blob=(5.5, 5.2), long=(15, 4.6))[kind]
        s = f'<rect x="{c-15}" y="{y-3.2}" width="30" height="3.2" fill="#24784e" stroke="#111" stroke-width=".4"/><rect x="{c-4.2}" y="{y-.5}" width="8.4" height=".9" fill="#dcb24a" stroke="#111" stroke-width=".25"/><rect x="{c-.7}" y="{y-10}" width="1.4" height="{10+leg[0]}" fill="#c4c8ce" stroke="#111" stroke-width=".3"/><rect x="{c-7}" y="{y-13}" width="14" height="6" rx="1.6" fill="#e2ca9e" stroke="#111" stroke-width=".4"/>'
        if kind in ("good", "long"):
            s += f'<path d="M{c-4} {y+.4} Q{c-1.3} {y+1.4} {c-1.0} {y+5} L{c+1.0} {y+5} Q{c+1.3} {y+1.4} {c+4} {y+.4} Z" fill="#d9dde2" stroke="#111" stroke-width=".4"/>'
        elif kind == "dry":
            s += f'<path d="M{c-1.6} {y+4.4} a2.2 2 0 1 0 3.2 0 a2.2 2 0 1 0 -3.2 0" fill="#d9dde2" stroke="#111" stroke-width=".4"/>'
        else:
            s += f'<circle cx="{c}" cy="{y+3.6}" r="4.6" fill="#d9dde2" stroke="#111" stroke-width=".4"/>'
        return s

    return f


def howto(k):  # four small pictures: how to solder one leg (the board lies upside down)
    def f(w, h):
        c, y = w / 2, h * 0.66
        s = f'<rect x="{c-19}" y="{y}" width="38" height="4" fill="#24784e" stroke="#111" stroke-width=".5"/><rect x="{c-5.4}" y="{y-1}" width="10.8" height="1.2" fill="#dcb24a" stroke="#111" stroke-width=".3"/><rect x="{c-.9}" y="{y-12}" width="1.8" height="22" fill="#c4c8ce" stroke="#111" stroke-width=".35"/><rect x="{c-8}" y="{y+6}" width="16" height="6.4" rx="1.8" fill="#e2ca9e" stroke="#111" stroke-width=".45"/>'
        iron = (
            lambda d: f'<g transform="translate({c+1.4+d},{y-1.4-d*.8})"><path d="M0 0 L5 -5.6 L8 -3 Z" fill="#b8bcc2" stroke="#111" stroke-width=".5"/><path d="M6.5 -4.3 L19 -17" stroke="#26282e" stroke-width="6" stroke-linecap="round"/></g>'
        )
        blob_ = f'<path d="M{c-5} {y-.8} Q{c-1.7} {y-2} {c-1.3} {y-7} L{c+1.3} {y-7} Q{c+1.7} {y-2} {c+5} {y-.8} Z" fill="#d9dde2" stroke="#111" stroke-width=".5"/>'
        wire_ = (
            lambda d: f'<path d="M{c-1.6-d} {y-2-d*.5} L{c-22-d*.3} {y-13-d*.6}" stroke="#9aa0a8" stroke-width="1.6" stroke-linecap="round"/>'
        )
        away = lambda x, d: arrow_svg((x, y - 15), (x + d * 8, y - 23), 2.2)
        return (
            s
            + [
                iron(0),
                blob_ + wire_(0) + iron(0),
                blob_ + wire_(6) + iron(0) + away(c - 13, -1),
                blob_ + iron(4) + away(c + 7, 1),
            ][k]
        )

    return f


def threeways(k):  # bend, solder, cut
    def f(w, h):
        c, y = w / 2, h * 0.42
        s = f'<rect x="{c-17}" y="{y-3.4}" width="34" height="3.4" fill="#24784e" stroke="#111" stroke-width=".45"/><rect x="{c-8}" y="{y-9.6}" width="16" height="6" rx="1.8" fill="#e2ca9e" stroke="#111" stroke-width=".45"/>'
        for e in (-1, 1):
            x = c + e * 10.6
            s += (
                f'<path d="M{c+e*8} {y-6.6} H{x} V{y+(12 if k == 1 else 2.6 if k == 2 else 3)}'
                + (f" l{e*5} 10" if k == 0 else "")
                + '" fill="none" stroke="#8d9298" stroke-width="1.5" stroke-linejoin="round"/>'
            )
            if k:
                s += f'<path d="M{x-2.8} {y+.2} Q{x-.9} {y+.8} {x-.7} {y+3} L{x+.7} {y+3} Q{x+.9} {y+.8} {x+2.8} {y+.2} Z" fill="#d9dde2" stroke="#111" stroke-width=".4"/>'
            if k == 2:
                s += f'<path d="M{x} {y+7.4} v8" stroke="#8d9298" stroke-width="1.5"/><path d="M{x-4} {y+5.2} h8" stroke="#e4002b" stroke-width=".9" stroke-dasharray="1.6 1"/>'
        k_ = min(1, w / 40, h / 36)
        return f'<g transform="translate({w/2},{h*.42}) scale({k_:.2f}) translate({-w/2},{-h*.42})">{s}</g>'

    return f


def chapter1(B, bot):
    B.restart("1  Brain board")
    B.raw(
        f'<div class="bagtag">{B.bag}</div>'
        + B.head(
            "How to solder one leg",
            "Never done it? Practise ten legs on a scrap board first. The board lies upside down, the legs look up at you.",
        )
        + '<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:5mm;margin-top:6mm">'
        + "".join(
            f'<div class="card" style="padding:2mm"><div class="num" style="font-size:9mm;line-height:9mm">{"abcd"[k]}</div>{Flat(howto(k)).html(61, 48)}<div class="say">{E(t)}</div></div>'
            for k, t in enumerate(
                (
                    "Iron on the gold ring **and** the leg. Count to 2.",
                    "Push the solder in, from the other side.",
                    "It flows round the leg. Solder away.",
                    "Iron away. Do not move it for 3 seconds.",
                )
            )
        )
        + f'</div><div class="card" style="margin-top:6mm;display:flex;gap:4mm;align-items:center">{Flat(joints).html(150, 50)}<div class="say" style="font-size:4.6mm;line-height:6mm">Good: a small shiny hill, and you still see the leg.<br>Too little: heat it again and add solder.<br>Too much, or it touches the next one: heat it and suck the solder off with solder wick.</div></div>'
    )
    have = [pcb()]
    parts = {n: small(n) for n in PCB.P if PCB.P[n][0] != "wires"}

    def add(ns, tags=(), **k):
        have.extend(parts[n] for n in ns)
        cam = {**CAM, "box": VIEW, **{a: k.pop(a) for a in ("yaw", "pitch", "box") if a in k}}
        return Pic(list(have), new=ns, tags=tags, **cam, **k)

    VIEW = boxp((-22, 47, -25.5), (22, 62, 7.5))
    flip = Pic([pcb()] + [parts[n] for n in ("R1", "R2")], yaw=-24, pitch=-48, cap="solder on the **underside**")
    s1 = Step(
        add(["R1", "R6"], [(mid("R1"), "10k", -10, 14), (mid("R6"), "10k", 8, -16)]),
        [("pcb", 1), ("r10k", 2, "10k")],
        "Colour rings lie: **measure each resistor first** (ohm). Push the legs through, bend them a little, solder, cut. Do this for every part.",
        inset=[
            flip,
            Flat(threeways(0), cap="bend"),
            Flat(threeways(1), cap="solder"),
            Flat(threeways(2), cap="cut short"),
        ],
    )
    s2 = Step(
        add(["R3", "R4"], [(mid("R3"), "100k", -14, 16), (mid("R4"), "100k", 4, -17)]),
        [("r100k", 2, "100k")],
        "Meter: 95 to 105 k. Either way round is fine for every resistor.",
    )
    s3 = Step(
        add(["R2", "R5", "R7"], [(mid("R2"), "470", -16, 14), (mid("R5"), "1k", 0, -19), (mid("R7"), "330", 14, -14)]),
        [("r470", 1, "470"), ("r1k", 1, "1k"), ("r330", 1, "330")],
        "Each place has its number printed on the board.",
    )
    B.page(s1, s2)
    s4 = Step(
        add(["D2", "D3"], [(P("D3", 1, 1), "stripes left", -4, 17)]),
        [("4148", 2, "4148")],
        "Glass, very small. Both black stripes point **left**.",
        inset=[
            Pic(
                [pcb()] + [parts[n] for n in ("D2", "D3")],
                yaw=0,
                pitch=89,
                box=boxp((5.5, 50, -9.2), (20, 50, -2)),
                mark="ok",
            ),
            Pic(
                [
                    pcb(),
                    parts["D3"],
                    parts["D2"].move((0, 0, 0), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)), ((9.5 + 17.12) / 2, 0, -6.8)),
                ],
                yaw=0,
                pitch=89,
                box=boxp((5.5, 50, -9.2), (20, 50, -2)),
                mark="no",
            ),
        ],
    )
    B.page(s3, s4)
    s5 = Step(
        add(["D1", "R8"], [(P("D1", 1, 1), "stripe left", -16, 15), (mid("R8", 3), "47", 12, -12)]),
        [("5819", 1, "1N5819"), ("r47", 1, "47, thick")],
        "The black one: silver stripe to the left. The thick resistor can go in either way.",
    )
    s6 = Step(
        add(
            ["C4", "C5", "C6"],
            [(mid("C5", 6), "104", -14, -12), (mid("C6", 6), "104", -4, -17), (mid("C4", 6), "104", 14, -14)],
        ),
        [("104", 3, "104")],
        "Small orange discs. Either way round. Push them down until they touch the board.",
    )
    B.page(s5, s6)
    s7 = Step(
        add(["C2", "C3"], [(mid("C2", 8), "106", -8, -14), (mid("C3", 8), "106", -22, -6)]),
        [("106", 2, "106")],
        "The bigger ones. Read the print: **106**, not 104.",
    )
    s8 = Step(
        add(["Q1"], [(P("Q1", 1, 6) + (-1.2, 0, 0), "flat side left", -18, -14)]),
        [("s8050", 1, "S8050")],
        "Spread the three legs gently. Leave 3 mm of leg under the body.",
        inset=[
            Pic([pcb(), parts["Q1"]], yaw=0, pitch=89, box=boxp((4, 50, -25), (15, 50, -15.5)), mark="ok"),
            Pic(
                [pcb(), parts["Q1"].move((0, 0, 0), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (8.5, 0, -19.96))],
                yaw=0,
                pitch=89,
                box=boxp((4, 50, -25), (15, 50, -15.5)),
                mark="no",
            ),
        ],
    )
    B.page(s7, s8)
    s9k = Step(
        Pic(
            [strip8()],
            new=["strip8"],
            arrows=[((7.4, 5, 0), (7.4, 13, 0))],
            tags=[((3.81, 1.4, 0), "third pin|from the end", -34, -16)],
            yaw=-20,
            pitch=22,
            box=boxp((-11, -8, -2), (11, 16.5, 2)),
        ),
        [("pins8", 1, "8 pins")],
        "One strip gets a gap: hold the plastic, pull the pin out with pliers. This makes a **key**: the brain then fits only one way.",
        inset=[
            Pic(
                [sock8()],
                yaw=-24,
                pitch=40,
                cap="Toothpick tip with glue in the third hole of one socket. Cut it flat.",
            )
        ],
    )
    s9 = Step(
        add(
            ["BRAIN"],
            [
                ((PCB.BX[5], Y + 8.8, PCB.BB), "toothpick:|far from USB", 24, -13),
                ((-18.75, Y + 0.1, -7.9), "USB side", -5, 14),
            ],
        ),
        [("socket", 2, "8 holes"), ("pins8", 1), ("pins7", 1, "with gap"), ("brain", 1)],
        "Stack all three, then solder: first the sockets under the board, then the pins on top of the brain. Gap and toothpick meet in the **back** row, at the hole marked **2** on the brain.",
        check="Before you solder: count from the USB side. The toothpick is in hole **6**.",
        inset=[
            Pic(
                [pcb(), parts["BRAIN"], brain(9)],
                arrows=[((-3, 76, -15), (-3, 66, -15))],
                yaw=-24,
                pitch=18,
                cap="Long side of the pins down",
                mark="ok",
            ),
            Pic(
                [
                    pcb(),
                    parts["BRAIN"],
                    brain(9).move(
                        (0, 0, 0),
                        M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)),
                        ((PCB.BX[0] + PCB.BX[7]) / 2, 0, (PCB.BB + PCB.BF) / 2),
                    ),
                ],
                yaw=-24,
                pitch=18,
                cap="USB on the wrong side",
                mark="no",
            ),
        ],
        stop="USB points LEFT, to the word USB. Corner 5V on corner 5V. Chips and buttons look UP.",
    )
    s10 = Step(
        add(["POWER", "SPEAKER"], [(P("POWER", 1, 5) + (-2.3, 0, 0), "open slots|to the left", -13, 14)]),
        [("xh3", 1, "3 pins"), ("xh2", 1, "2 pins")],
        "White sockets. Hold them flat on the board while you solder the first pin.",
    )
    B.page(s9k, s9)
    s11 = Step(
        add(["FRONT"], [((7.6, 55, 7.1), "gap to|the front", 16, 12)]),
        [("box", 1, "10 pins")],
        "The gap in the wall faces the edge of the board. Solder **one** pin, look at the picture again, then the other nine.",
        inset=[
            Pic([pcb(), parts["FRONT"]], yaw=0, pitch=60, box=boxp((-5, 49, -4), (20, 59, 9)), mark="ok"),
            Pic(
                [pcb(), parts["FRONT"].move((0, 0, 0), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)), (7.62, 0, 2.6))],
                yaw=0,
                pitch=60,
                box=boxp((-5, 49, -4), (20, 59, 9)),
                mark="no",
            ),
        ],
    )
    s12 = Step(
        add(["C1"], [((19.2, 56, -20), "pale stripe|to the right", 3, -21)]),
        [("470u", 1, "470 uF")],
        "The tall can. Long leg left (+), pale stripe right.",
        inset=[Flat(can(True), mark="ok"), Flat(can(False), mark="no")],
        stop="The wrong way round it can burst. Look twice.",
    )
    B.page(s10, s11)
    s13 = Step(
        Pic(
            list(have),
            yaw=-24,
            pitch=52,
            box=boxp((-22, 50, -25.5), (8, 60, 7.5)),
            tags=[
                (P("BRAIN", 0, 9), "1", -8, 15),
                (P("BRAIN", 1, 9), "2", 2, 18),
                (P("BRAIN", 2, 9), "3", 14, 17),
                (P("MOTOR", 1, 0.3), "MOT 5V", -18, 9),
                (P("MOTOR", 2, 0.3), "MOT G", 17, 8),
            ],
        ),
        [],
        "The brain is **out**. Meter tips are too thick for the holes: put a **cut-off leg** into each hole and touch the legs. First touch the two tips together: it must beep.",
        check="1 and 2, 2 and 3, MOT 5V and MOT G: **no steady beep**. A short chirp is the can filling up: fine. Nothing under the board is longer than 2 mm.",
        stop="A steady beep: two solder points touch. Look under the board with a bright light.",
        inset=[
            Flat(
                lambda w, h: f'<g transform="translate({w/2},{h/2-1.5}) scale({min(1, h/50):.2f}) translate({-w/2},{-h/2})">'
                + meter(w, h, None, "beep", small="beep setting")
                + "</g>"
            )
        ],
    )
    B.page(s12, s13)


def strip8():
    return Part(
        [(bx(-10.2, 10.2, -1.25, 1.25, -1.25, 1.25), K["black"])]
        + [
            (
                bx(
                    -8.89 + 2.54 * i - 0.32,
                    -8.89 + 2.54 * i + 0.32,
                    -7.2 + (9.5 if i == 5 else 0),
                    4.4 + (9.5 if i == 5 else 0),
                    -0.32,
                    0.32,
                ),
                K["gold"],
            )
            for i in range(8)
        ],
        "strip8",
    )


def sock8():
    return Part(
        [(bx(-10.2, 10.2, 0, 8.5, -1.25, 1.25), K["black"])]
        + [(bx(-8.89 + 2.54 * i - 0.3, -8.89 + 2.54 * i + 0.3, -3, 0, -0.2, 0.2), K["silver"]) for i in range(8)]
        + [
            (bx(-8.89 + 2.54 * i - 0.45, -8.89 + 2.54 * i + 0.45, 8.49, 8.53, -0.45, 0.45), (92, 92, 98))
            for i in range(8)
            if i != 5
        ]
        + [(cyl("y", 3.81, 0, 0.75, 6, 8.75, 20), K["wood"])],
        "sock8",
    )


def joints(w, h):
    return "".join(
        f'<g transform="translate({w*(k-1)/3},0)"><g transform="translate(0,{h-5}) scale(1,-1)">{solder_flat(q)(w, h-5)}</g><text x="{w/2}" y="{h-2}" font-size="3.7" font-weight="800" text-anchor="middle">{("good", "too little", "too much")[k]}</text></g>'
        for k, q in enumerate(("good", "dry", "blob"))
    )


def can(right):  # the tall can from the front: long leg +, pale stripe -
    def f(w, h):
        c, y = w / 2, h * 0.62
        k = 1 if right else -1
        return f'<rect x="{c-26}" y="{y}" width="52" height="3.4" fill="#24784e" stroke="#111" stroke-width=".4"/><rect x="{c-10}" y="{y-29}" width="20" height="27" rx="2" fill="#22305f" stroke="#111" stroke-width=".6"/><rect x="{c+(3.2 if right else -8.6)}" y="{y-28.6}" width="5.4" height="26.2" fill="#c9d0dc"/><text x="{c+k*5.9}" y="{y-12}" font-size="8" font-weight="900" text-anchor="middle">-</text><path d="M{c-5} {y-2} v11 M{c+5} {y-2} v11" stroke="#8d9298" stroke-width="1.2"/><text x="{c-17}" y="{y-3}" font-size="8" font-weight="900" text-anchor="middle">+</text><text x="{c+17}" y="{y-3}" font-size="8" font-weight="900" text-anchor="middle">-</text>'

    return f


def boxp(a, b):
    return np.array([[x, y, z] for x in (a[0], b[0]) for y in (a[1], b[1]) for z in (a[2], b[2])], float)
