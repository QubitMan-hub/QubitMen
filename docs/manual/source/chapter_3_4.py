"""Chapters 3 and 4: the power parts on the table, then the back with everything in it."""

from chapter_2 import *

FAR = 46  # how far parts stand off before they go in


def cells(n=2, z=0):  # holder with two AA cells
    q = [
        (bx(-30, 30, -16, 16, -8, -6.5), K["black"]),
        (bx(-30, -28.5, -16, 16, -8, 6), K["black"]),
        (bx(28.5, 30, -16, 16, -8, 6), K["black"]),
    ]
    for s in (
        -1,
        1,
    ):  # upper cell: button to the left, at the red wire. lower cell: button to the right, its flat end at the black wire
        a = -s
        q += [
            (cyl("x", s * 7.6, 0, 7.0, -25, 25, 32), (40, 140, 70)),
            (cyl("x", s * 7.6, 0, 7.02, *((-25, -10) if a < 0 else (10, 25)), 32), (190, 130, 40)),
            (cyl("x", s * 7.6, 0, 2.6, *((-27.5, -25) if a < 0 else (25, 27.5)), 20), K["silver"]),
        ]
        q += [txt("+", a * 17.5, s * 7.6, 7.05, 5.5, "white"), txt("-", -a * 18, s * 7.6, 7.05, 5.5, "white")]
    return Part(q, "cells")


def wire(P, c, name, r=0.75, bare=()):
    return Part(
        [lead(P, c, r)]
        + [(tube([np.array(P[i]), np.array(P[i]) + np.array(d)], 0.4, 8, False), K["copper"]) for i, d in bare],
        name,
    )


def sleeve(a, b, r=1.25):
    return Part([(tube([a, b], r, 20, False), (30, 30, 34))], "sleeve")


def flag(w, h, rows):
    return "".join(
        f'<g transform="translate({x},{y})"><rect x="-11" y="-3.4" width="22" height="6.8" rx="1" fill="#fff" stroke="#111" stroke-width=".4"/><text y="1.4" font-size="4" font-weight="800" text-anchor="middle">{t}</text></g>'
        for x, y, t in rows
    )


def chapter3(B, bot):
    B.restart("3  Power parts")
    R_ = Rack(bot)
    c0, c1 = charger(False), charger()
    zb = boxp((-8, -4.5, 1), (0, 5, 4))
    B.page(
        Step(
            Pic([c0], new=["charger"], yaw=0, pitch=0, tags=[((-4.6, 0.6, 2.3), "marked 122", -17, 10)]),
            [("charger", 1), ("r3k", 1, "3k")],
            "Put one big drop of solder over the whole part marked **122**. When **all** of it is liquid, push it off sideways. Never pull. Solder the 3k on the same two spots, legs short, either way round. Too small for you? A phone repair shop does it in a minute.",
            inset=[Pic([c0], yaw=0, pitch=0, box=zb, cap="before"), Pic([c1], yaw=0, pitch=0, box=zb, cap="after")],
        ),
        Step(
            Flat(lambda w, h: meter(w, h, None, "3.0", small="20k range")),
            [],
            "Meter on the two ends of the new resistor. No USB, no battery. (Your battery allows less than 400 mA? Then solder a 4.7k here, and read 4.4 to 5.)",
            check="2.8 to 3.1 k: good. The battery now charges gently.",
            stop="About 1.2 or 0.9: the old part is still there. Do NOT use this board. No number: solder it again.",
        ),
    )
    bo, ce = booster(), cells().move((62, -16, 0))
    wr = wire([(32, -8.4, 0), (27, -2, 1), (22, 5.9, 3), (16.4, 5.9, 2.2)], "red", "wr")
    wk = wire([(32, -23.6, 0), (26, -20, 1), (21, -5.9, 3), (16.4, -5.9, 2.2)], "black", "wk")
    B.page(
        Step(
            Pic(
                [bo, ce, wr, wk],
                yaw=0,
                pitch=28,
                tags=[
                    ((29.4, -5.2, 0.5), "+ red", 2, -15),
                    ((29.4, -23.6, 0), "- black", -6, 13),
                    ((-9.4, -5.5, 8), "turn this|brass screw", 0, 24),
                    ((-16.4, 5.9, 2), "meter red", -10, -14),
                    ((-16.4, -5.9, 2), "meter black", -8, 18),
                    ((62, -16, 7), "2 x AA", 0, -18),
                ],
            ),
            [("booster", 1)],
            "Two AA cells: + on **VIN+**, - on **VIN-**. Hold all wires with small clips, do not solder. Turn the brass screw until the meter shows **5.00**.",
            inset=[
                Flat(
                    lambda w, h: f'<g transform="translate(0,{-3})">'
                    + meter(w, h, None, "5.00", small="20 V range")
                    + "</g>"
                ),
                Flat(
                    lambda w, h: f'<circle cx="{w/2}" cy="{h/2-2}" r="13" fill="#dcb24a" stroke="#111" stroke-width=".7"/><rect x="{w/2-10}" y="{h/2-3.6}" width="20" height="3.2" fill="#111"/><path d="M{w/2+17} {h/2-9} A19 19 0 0 0 {w/2-17} {h/2-9}" fill="none" stroke="#e4002b" stroke-width="1.6"/><path d="M{w/2-19} {h/2-4} l-.5 -7.6 l6 3.4 Z" fill="#e4002b"/><path d="M{w/2-15} {h/2+11} A19 19 0 0 0 {w/2+15} {h/2+11}" fill="none" stroke="#7a7f86" stroke-width=".9"/><path d="M{w/2+17.4} {h/2+7.4} l.6 5.4 l-4.6 -1.6 Z" fill="#7a7f86"/>',
                    cap="Nothing for up to 20 turns: normal. Away from 5, or nothing after 25? Turn the other way.",
                ),
            ],
            check="5.00 V: put a drop of nail polish on the screw. Then take the AA cells off.",
            stop="Never use this board before it shows 5.00. Out of the bag it can give 20 V and kill the bot.",
        )
    )
    bat = battery()
    pa, pb = sm("a"), sm("b")
    # battery plug, one wire at a time
    tab = bat.move((-19.8, -39.4, 10))
    pl = pa.move((34, 0, 10.5), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1)))
    one_ = [
        tab,
        pl,
        wire([(0, 1.2, 8.5), (7, 1.2, 8.5), (13, 0, 8.5), (16, 0, 8.5)], "red", "red"),
        sleeve((6, 1.2, 8.5), (12, 0, 8.5)),
        wire([(0, -0.6, 12.5), (6, -0.6, 13.5), (9, -0.4, 16)], "black", "blk"),
        Part([(cyl("z", 9, -0.4, 1.5, 15, 19), K["yellow"])], "tape"),
    ]
    B.page(
        Step(
            Pic(
                one_,
                yaw=0,
                pitch=48,
                tags=[((9, 0, 8.5), "red first, sleeve on", 6, -17), ((9, 0, 18), "black still taped", -10, 16)],
            ),
            [("battery", 1), ("sma", 1, "hidden metal")],
            "**1** Cut only the red wire. **2** Slide the sleeve on. **3** Solder red to red. **4** Push the sleeve over the joint. **5** Shrink it with the side of the hot iron. Then the same with black. Battery wire plus plug wire: **6 cm** together.",
            inset=[
                Flat(lambda w, h: bare2(w, h, True), cap="one bare end", mark="ok"),
                Flat(lambda w, h: bare2(w, h, False), cap="two bare ends: spark, fire", mark="no"),
            ],
            stop="The battery is live from the first second. Never cut both wires together. No flame near it.",
        ),
        Step(
            Flat(lambda w, h: plugtest(w, h)),
            [("smb", 1, "open pins")],
            "Tape the two loose ends to the table, 3 cm apart. Push the halves together and measure. Red probe on the red wire.",
            check="+3.6 to +4.2 V. Now pull the plug apart again.",
            stop="A minus sign means red and black are swapped. Fix it now. The charger would burn at once.",
        ),
    )
    pf = sm("b").move((1, -34, 1.5), M3((0, -1, 0), (0, 0, -1), (1, 0, 0)))
    fw = [
        wire([(3.9, -12.6, 2.2), (4.4, -17, 3.6), (3.4, -22, 2.4), (3.0, -27, 1.5)], "red", "fr"),
        wire([(-3.9, -12.6, 2.2), (-4.2, -17, 3.6), (-2, -22, 2.4), (-1.0, -27, 1.5)], "black", "fb"),
        wire([(-7.0, -12.6, 2.2), (-9, -17, 4), (-17, -24, 2), (-20, -38, 1), (-19, -52, 1)], "black", "fg"),
        Part([dot((x, -12.6, 1.9), 1.1) for x in (3.9, -3.9, -7.0)], "fd"),
    ]
    B.page(
        Step(
            Pic(
                [c1, pf] + fw,
                new=["fr", "fb", "fg", "sm_b"],
                yaw=0,
                pitch=12,
                tags=[
                    ((3.9, -12.6, 2.2), "B+  red", 21, 10),
                    ((-3.9, -12.6, 2.2), "B-  black", -28, -4),
                    ((-19, -48, 1), "OUT-  black, 14 cm", -4, 12),
                    ((7.0, -12.6, 2.2), "leave free", 24, -3),
                ],
            ),
            [("charger3k", 1), ("smb", 1), ("wire_black", 1, "14 cm")],
            "Shorten the plug's wires to 5 cm. **B+** red, **B-** black. A 14 cm black wire on **OUT-**.",
            check="Beep test on the open pins of the plug. Red pin with OUT+: beeps. Black pin with OUT-: silent. Red pin with black pin: no steady beep.",
            stop="Battery NOT plugged in while you solder.",
        ),
        Step(
            Pic([speaker(), R_.w_speaker()], new=["w_speaker"], yaw=-28, pitch=16),
            [("speaker", 1), ("xh2lead", 1, "15 cm")],
            "Cut the plug's wires to **9 cm**, then solder them to the speaker. Either way round.",
            inset=[
                Flat(clickpic, cap="A cut-off leg in each hole of the plug. Tap the legs on an AA cell: it clicks.")
            ],
        ),
    )
    bd = R_.board()
    pw = xhplug("POWER", ["yellow", "black", "red"], 6, None)
    B.page(
        Step(
            Pic(
                [bd, pw],
                new=[pw],
                arrows=[((-14.6, Y + 34, 0), (-14.6, Y + 25, 0))],
                yaw=-24,
                pitch=34,
                box=boxp((-24, 47, -25.5), (22, 82, 7.5)),
                tags=[
                    (P("MOTOR", 1, 0.3), "beep here:|MOT 5V", -22, 9),
                    (P("MOTOR", 2, 0.3), "and here:|MOT G", 12, 9),
                ],
            ),
            [("xh3lead", 1, "15 cm")],
            "Push the plug in. Beep from each loose wire to the holes marked **MOT**. Tie a paper flag on it.",
            inset=[Flat(flags, cap="Flags close to the plug. Then cut the wires: BAT 10 cm, GND and 5V 6 cm.")],
            check="**5V** beeps with MOT hole 5V. **GND** beeps with MOT hole G. The silent one is **BAT**.",
            stop="Ignore the wire colours! Every shop uses other ones.",
        ),
        Step(
            Pic(
                [
                    bo,
                    wire([(-16.4, 5.9, 2), (-20, 7, 5), (-30, 7.5, 2), (-38, 7, 0)], "red", "p5"),
                    wire([(-16.4, -5.9, 2), (-20, -7, 5), (-30, -7, 2), (-38, -7, 0)], "black", "pg"),
                    wire([(16.4, 5.9, 2), (18, 11, 5), (0, 14, 3), (-20, 14, 2), (-38, 13.5, 0)], "yellow", "pb"),
                ],
                new=["p5", "pg", "pb"],
                yaw=0,
                pitch=25,
                tags=[((-37, 7, 0), "5V", -9, -3), ((-37, -7, 0), "GND", -9, 6), ((-37, 13.5, 0), "BAT", -8, -9)],
            ),
            [("booster", 1)],
            "**5V** to VOUT+. **GND** to VOUT-. **BAT** to VIN+.",
            check="Plug still in the board: VOUT+ beeps with MOT hole 5V, VOUT- with MOT hole G. Then pull the plug out.",
            stop="GND and 5V swapped would burst the big can. Look at the flags, not at the colours.",
        ),
    )
    tl = R_.tail()
    s1 = R_.w_switch()
    s2 = R_.w_switched()
    sw = switch()
    B.page(
        Step(
            Pic(
                [bd, tl],
                new=["tail"],
                yaw=-24,
                pitch=38,
                tags=[
                    (P("MOTOR", 0, 2), "S  orange", -32, 20),
                    (P("MOTOR", 1, 2), "5V  red", 6, 24),
                    (P("MOTOR", 2, 2), "G  brown", 26, 14),
                    ((-26, 38, 17.6), "8 cm", 14, 4),
                ],
            ),
            [("tail", 1, "with pins")],
            "Cut the **extension cable** 8 cm behind the end with **pins**. Not the motor's own cable. Orange (or white) to **S**, red to **5V**, brown (or black) to **G**. Legs under the board: shorter than 2 mm.",
            check="Brown pin beeps with hole 2 of the back socket. Red pin beeps with the right leg of the black diode. Red to brown: no steady beep.",
        ),
        Step(
            Pic(
                [sw, straight(TAB[1], "red"), straight(TAB[0], "orange")],
                new=["st_red", "st_orange"],
                yaw=-35,
                pitch=25,
                tags=[
                    ((TAB[1][0] + 3, TAB[1][1] + 1, 6), "8 cm", 14, 4),
                    ((TAB[0][0] - 2, TAB[0][1] + 1, 26), "14 cm", -10, -10),
                ],
            ),
            [("switch", 1), ("wire_red", 1, "8 cm"), ("wire_orange", 1, "14 cm")],
            "One wire on each metal tab, with a sleeve over the joint.",
            stop="Nothing on the other ends yet. The switch must first go through its hole.",
        ),
    )


def straight(t, c):
    t = np.array(t)
    L = 24 if c == "red" else 50
    o = 3 if c == "red" else -2
    return Part(
        [
            dot(t + (0, 0, 0.3), 1.2),
            lead([t, t + (0, 0, 5), t + (o * 0.6, 0.8, 15), t + (o, 0, L)], c, 0.75),
            (tube([t + (0, 0, -2.5), t + (0, 0, 4)], 1.5, 20, False), (30, 30, 34)),
        ],
        "st_" + c,
    )


def bare2(w, h, ok):
    c, d = w / 2, h / 2
    s = f'<rect x="{c-26}" y="{d-8}" width="22" height="16" rx="1.4" fill="#c4c8ce" stroke="#111" stroke-width=".5"/><rect x="{c-6}" y="{d-7}" width="4" height="14" fill="#ffd42a" stroke="#111" stroke-width=".4"/><path d="M{c-2} {d-4} H{c+14}" stroke="#d62828" stroke-width="2.2"/><path d="M{c+14} {d-4} h7" stroke="#ce8042" stroke-width="1.3"/><path d="M{c-2} {d+4} H{c+14}" stroke="#26282c" stroke-width="2.2"/>'
    return s + (
        f'<rect x="{c+10}" y="{d+1.6}" width="10" height="4.8" rx="1" fill="#ffd400" stroke="#111" stroke-width=".4"/>'
        if ok
        else f'<path d="M{c+14} {d+4} h7" stroke="#ce8042" stroke-width="1.3"/><path d="M{c+23} {d-7} l-3 6 h3 l-3 7 l8 -9 h-3.4 l3 -4 Z" fill="#ffd400" stroke="#e4002b" stroke-width=".5"/>'
    )


def plugtest(w, h):
    c, d = w / 2, h * 0.30
    g = f'<rect x="{c-46}" y="{d-9}" width="30" height="18" rx="1.6" fill="#c4c8ce" stroke="#111" stroke-width=".5"/><rect x="{c-18}" y="{d-8}" width="4" height="16" fill="#ffd42a" stroke="#111" stroke-width=".4"/><path d="M{c-14} {d-3} h12 M{c+18} {d-3} h14" stroke="#d62828" stroke-width="1.8"/><path d="M{c-14} {d+3} h12 M{c+18} {d+3} h14" stroke="#26282c" stroke-width="1.8"/><rect x="{c-2}" y="{d-6}" width="11" height="12" rx="1" fill="#fff" stroke="#111" stroke-width=".5"/><rect x="{c+9}" y="{d-6.6}" width="10" height="13.2" rx="1" fill="#f1f1ee" stroke="#111" stroke-width=".5"/><path d="M{c+32} {d-3} h4 M{c+32} {d+3} h4" stroke="#ce8042" stroke-width="1.2"/>'
    g += f'<path d="M{c+36} {d-3} C{c+58} {d-3} {c+46} {d+58} {c+7} {d+58}" fill="none" stroke="#e4002b" stroke-width="1"/><path d="M{c+36} {d+3} C{c+48} {d+8} {c+30} {d+66} {c-6} {d+58}" fill="none" stroke="#111" stroke-width="1"/>'
    return g + f'<g transform="translate(0,{h*.18})">' + meter(w, h, None, "+3.9", small="20 V range") + "</g>"


def clickpic(w, h):  # speaker, white plug with two cut-off legs, AA cell
    k = min(1, w / 92, h / 34)
    c, d = w / 2, h / 2
    s = f'<circle cx="{c-35}" cy="{d}" r="8" fill="#c4c8ce" stroke="#111" stroke-width=".5"/><circle cx="{c-35}" cy="{d}" r="5.8" fill="#222"/><path d="M{c-45} {d-6} q-3.4 6 0 12" fill="none" stroke="#111" stroke-width=".9"/><path d="M{c-29} {d-3} C{c-22} {d-5} {c-16} {d-2.4} {c-9} {d-2.4}" fill="none" stroke="#d62828" stroke-width="1.3"/><path d="M{c-29} {d+3} C{c-22} {d+5} {c-16} {d+2.4} {c-9} {d+2.4}" fill="none" stroke="#111" stroke-width="1.3"/><rect x="{c-9}" y="{d-5.4}" width="11" height="10.8" rx="1" fill="#fff" stroke="#111" stroke-width=".6"/>'
    s += f'<path d="M{c+2} {d-2.4} C{c+6} {d-3} {c+4} {d-12} {c+10} {d-12} H{c+38} C{c+44} {d-12} {c+44} {d} {c+38.6} {d}" fill="none" stroke="#8d9298" stroke-width="1.3"/><path d="M{c+2} {d+2.4} C{c+4} {d+2.4} {c+4} {d} {c+7} {d}" fill="none" stroke="#8d9298" stroke-width="1.3"/><rect x="{c+7}" y="{d-5}" width="29" height="10" rx="1.2" fill="#3a6fb0" stroke="#111" stroke-width=".5"/><rect x="{c+36}" y="{d-2}" width="2.4" height="4" fill="#c4c8ce" stroke="#111" stroke-width=".4"/><text x="{c+21.5}" y="{d+1.8}" font-size="5" font-weight="800" fill="#fff" text-anchor="middle">AA</text>'
    return f'<g transform="translate({c},{d}) scale({k:.2f}) translate({-c},{-d})">{s}</g>'


def flags(w, h):
    c, d = w / 2, h / 2 - 1
    g = f'<rect x="{c-38}" y="{d-9}" width="12" height="18" rx="1.2" fill="#fff" stroke="#111" stroke-width=".5"/>'
    g += "".join(
        f'<path d="M{c-26} {d+o} C{c-10} {d+o} {c-6} {d+o*2.1} {c+10} {d+o*2.1}" fill="none" stroke="#7a7f86" stroke-width="1.6"/>'
        for o in (-5, 0, 5)
    )
    return g + flag(w, h, [(c + 20, d - 10.5, "BAT"), (c + 20, d, "GND"), (c + 20, d + 10.5, "5V")])


def chapter4(B, bot):
    B.restart("4  The back")
    r = Rack(bot)
    cv, sp, wso, wsp, free = r.cover(), speaker(), r.w_speaker_out(), r.w_speaker(), r.w_free()
    fr = dict(yaw=-32, pitch=26)
    sv, mp0, bu = r.servo(), r.motor_plug(), r.bundle()
    mp = mp0.move((0, 0, -10))
    sw, s1, s2 = switch(), r.w_switch(), r.w_switched()
    ch, wb, pb, wg, lk = r.charger(), r.w_battery(), r.plug_b(), r.w_ground(), r.lock()
    bt, pa, ba, pf = r.battery(), r.plug_a(), r.battery(True), r.plug_a(True)
    bd, tl, pw, dr, bo = r.board(), r.tail(), r.power(), r.door(), r.booster()
    br = brain()
    f = FAR
    out = lambda q, d=f: q.move((0, 0, d))
    B.page(
        Step(
            Pic(
                [cv, sp, wso],
                new=["speaker", "w_speaker"],
                arrows=[((0, SPK_Y, 34), (0, SPK_Y, -8))],
                tags=[((-23, 30, -13), "wires out here", -12, -18)],
                yaw=-20,
                pitch=12,
            ),
            [("cover", 1), ("speaker", 1)],
            "A drop of glue on the ring. Lead the plug out through the left window.",
        ),
        Step(
            Pic(
                [cv, sw.move((0, 0, -26)), s1.move((0, 0, -26)), s2.move((0, 0, -26))],
                new=["switch"],
                yaw=205,
                pitch=16,
                arrows=[((-7, 12.8, -52), (-7, 12.8, -33))],
                tags=[((-7, 12.8, -58), "wires first", 14, -14)],
            ),
            [("switch", 1)],
            "From **outside**: both wires through the hole, then press the switch in until it clicks.",
            inset=[Pic([cv, sp, wso, sw], yaw=205, pitch=16, cap="It must not move when you press it.", mark="ok")],
        ),
    )
    base = [cv, sp, wso, sw]
    B.page(
        Step(
            Pic(
                base + [free, out(sv, 58), out(mp, 58), out(bu, 38)],
                new=["servo", "dupont_holes", "bundle", "w_free"],
                arrows=[((-5, 26, 44), (-5, 26, 30)), ((-5, 26, 18), (-5, 26, 2))],
                tags=[
                    ((-25, 20.6, 40), "plug: out of the|left window", -8, 18),
                    ((-5, 34, 21), "spare cable,|folded and taped", 20, -12),
                ],
                **fr,
            ),
            [("motor", 1)],
            "**Both switch wires forward, under the motor, right of the shaft.** Fold the spare cable flat and tape it. Plug out of the left window, 3 cm outside. Bundle in first, then the motor, shaft down.",
        ),
        Step(
            Pic(
                base + [free, bu, sv, mp] + [servoscrew(x, 14) for x in CAD.SERVO_X],
                new=["servoscrew"],
                yaw=-28,
                pitch=-38,
                arrows=[((x, -8, 0), (x, 5, 0)) for x in CAD.SERVO_X],
            ),
            [("servoscrew", 2, "motor's bag")],
            "Two pointed screws from the motor's own bag, from below.",
            check="The white shaft sits in the middle, under the motor. Both switch wires hang out in front. None touches the shaft.",
        ),
    )
    base += [bu, sv, mp]
    a1 = np.array(ch_at("OUT+"))
    t1 = np.array(TAB[1])
    long1 = Part(
        [
            dot(t1 + (0, 0, 0.3), 1.2),
            dot(a1 + (0, 0, f)),
            lead(
                [
                    t1,
                    t1 + (1, -1, 4),
                    (6, 8.8, -4),
                    (13, 8, 14),
                    a1 + (6, -3, f + 4),
                    a1 + (2.2, -0.5, f),
                    a1 + (0, 0, f),
                ],
                "red",
            ),
        ],
        "w_switch",
    )
    s2o = Part(
        [
            dot(np.array(TAB[0]) + (0, 0, 0.3), 1.2),
            lead([TAB[0], (-1, 8.9, -9.5), (6, 8.4, 0), (4, 6, 14), (0, 3, 30)], "orange"),
        ],
        "w_switched",
    )
    B.page(
        Step(
            Pic(
                base + [long1, s2o, out(ch), out(wb), out(pb), out(wg)],
                new=["w_switch"],
                yaw=42,
                pitch=18,
                tags=[(a1 + (0, 0, f), "OUT+", 10, 20)],
                arrows=[((16, 34, 52), (16, 34, 26))],
            ),
            [("charger3k", 1)],
            "Measure the charger board **without** its USB socket and write it down. Short red wire of the switch to **OUT+**. Then slide the charger into its rails, USB first.",
        ),
        Step(
            Pic(
                base + [s1, s2o, ch, wb, pb, wg, out(lk, 26)],
                new=["lock"],
                arrows=[((16, 20.7, 28), (16, 20.7, 13))],
                yaw=42,
                pitch=18,
            ),
            [("lock", 1, "25 to 29")],
            "Take the lock with the number you measured, or the next bigger one. It may still slide: the door will hold it.",
        ),
    )
    base += [s1, ch, wb, pb, wg, lk]
    B.page(
        Step(
            Pic(
                base
                + [
                    s2o,
                    out(merge([ba, pf, Part([(bx(-19, 13, 36.1, 36.6, -1.5, 5.2), K["yellow"])], "tp")], "battery")),
                ],
                new=["battery"],
                arrows=[((-2, 40, 32), (-2, 40, 12))],
                tags=[((-10, 36.4, 51), "tape under the|front edge only", -14, 17)],
                **fr,
            ),
            [("battery", 1), ("sma", 1, "on it")],
            "Slide it in along the left wall, wires on the right. Then press the front edge down on its tape. Nothing on top: a battery needs room.",
            stop="Never push hard. Do NOT join the plug yet. Switch to OFF: the side with the **O** pressed in.",
        ),
        Step(
            Pic(
                base + [s2o, ba, pf, out(bd), out(tl)],
                new=["brainboard", "tail"],
                arrows=[((0, 62, 36), (0, 62, 14))],
                **fr,
            ),
            [("pcb", 1)],
            "Slide the brain board into the top rails, all the way to the back. Keep the speaker plug outside, on the left. The brain itself stays out for now.",
        ),
    )
    base += [ba, pf, bd, tl]
    d0 = 38
    o2 = lambda q: q.move((0, 0, d0))
    vi, vn = np.array(bo_at("VIN+")), np.array(bo_at("VIN-"))
    sl = Part(
        [
            dot(vi + (0, 0, d0), 1.1),
            lead(
                [TAB[0], (-1, 8.9, -9.5), (6, 8.4, 0), (5, 6, 14), (4, 9, 34), vi + (2, -4, d0 + 2), vi + (0, 0, d0)],
                "orange",
            ),
        ],
        "w_switched",
    )
    gl = Part(
        [
            dot(vn + (0, 0, d0), 1.1),
            lead(
                [
                    ch_at("OUT-"),
                    np.array(ch_at("OUT-")) + (2.6, 0, 1),
                    (21.2, 25, 8),
                    (20, 12, 24),
                    (4, 7, d0 + 6),
                    vn + (0, -4, d0 + 3),
                    vn + (0, 0, d0),
                ],
                "black",
            ),
        ],
        "w_ground",
    )
    nog = [q for q in base if q.name != "w_ground"]
    B.page(
        Step(
            Pic(
                nog + [o2(dr), o2(bo), sl, gl, o2(pw)],
                new=["booster", "w_switched", "w_ground"],
                tags=[
                    (vi + (0, 0, d0), "VIN+ orange|beside BAT", 25, 8),
                    (vn + (0, 0, d0), "VIN- black", -20, 12),
                    (np.array(bo_at("VOUT+")) + (0, 0, d0), "VOUT end up", 14, -20),
                ],
                yaw=-24,
                pitch=14,
            ),
            [("door", 1), ("foam", 1, "foam tape"), ("booster", 1)],
            "Stick the booster on the door with foam tape. Orange wire of the switch to **VIN+**, black wire of the charger to **VIN-**.",
            stop="VIN+ already has BAT. Melt that solder and push orange in beside it.",
        ),
        Step(
            Pic(
                [q for q in base if q is not wso]
                + [wsp, s2, dr, bo, pw]
                + [screw(6).move((x, y, 28)) for x, y in CAD.SCREWS],
                new=["screw", "w_power", "w_speaker"],
                arrows=[((x, y, 26), (x, y, 14)) for x, y in CAD.SCREWS],
                tags=[
                    ((-17, Y + 13, 0), "POWER", -20, -10),
                    ((-8.4, Y + 13, -1), "SPK", 10, -20),
                    ((-25, 19, 10), "not yet!", -4, 20),
                    ((40, 40, 24), "apart!", 0, 14),
                ],
                yaw=-32,
                pitch=24,
            ),
            [("screw6", 2, "M2x6")],
            "Plug in **POWER** and **SPK**, not the motor. Close the door with two screws. No wire may be pinched.",
            inset=[
                Pic(
                    [cv, sp, wso, sw, ch, lk],
                    yaw=205,
                    pitch=14,
                    box=boxp((2, 9, -30), (30, 33, -30)),
                    cap="Push a USB plug in: the charger must not move",
                    mark="ok",
                )
            ],
            split=0.70,
        ),
    )
    base = [q for q in base if q is not ba and q is not pf and q is not wso] + [wsp, s2, dr, bo, pw]
    B.page(
        Step(
            Pic(
                base + [bt, pa],
                new=["sm_a", "sm_b"],
                yaw=-32,
                pitch=22,
                box=boxp((-34, 2, -28), (22, 84, 20)),
                tags=[((-25, 18.8, -4), "red probe: red pin|black probe: brown pin", -10, 15)],
            ),
            [],
            "**First power, without brain and motor.** Beep test first, red pin to brown pin: a steady beep means STOP. No beep? Meter to **20 V**. Then join the battery plug, switch on and measure.",
            inset=[
                Flat(
                    lambda w, h: f'<g transform="translate({w/2},{h/2-2}) scale({min(1, h/46):.2f}) translate({-w/2},{-h/2})">'
                    + meter(w, h, None, "5.0", small="20 V range")
                    + "</g>"
                )
            ],
            split=0.66,
            check="4.8 to 5.2 V: perfect. Switch OFF, battery plug apart.",
            stop="**Minus sign: switch OFF at once.** Probes the right way round? Then red and brown are swapped in the MOT holes. Change those two, not the booster wires. About 1 V: GND and BAT are swapped. 3.5 to 4.2 V: 5V and BAT are swapped. 0 V: switch OFF, charging cable in for 2 seconds, out, switch ON.",
        ),
        Step(
            Pic(
                [q for q in base if q is not mp] + [mp0, ba, pf, br.move((0, 16, 0))],
                new=["brain", "dupont_holes"],
                arrows=[((-6, Y + 36, -15), (-6, Y + 27, -15))],
                tags=[((40, 40, 24), "apart!", 0, 14)],
                yaw=-32,
                pitch=30,
                box=boxp((-34, 2, -28), (44, 90, 20)),
            ),
            [("brain", 1)],
            "Battery plug apart, switch OFF. Press the brain in. Join the motor: orange to orange (or white), brown to brown (or black). Leave the battery plug apart.",
            stop="USB to the LEFT. It must go in by itself: the key stops it when it is turned.",
            inset=[
                Pic([bd, br], yaw=-24, pitch=52, box=boxp((-22, 50, -25.5), (8, 64, -4)), mark="ok"),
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
                    pitch=52,
                    box=boxp((-22, 50, -25.5), (8, 64, -4)),
                    mark="no",
                ),
            ],
        ),
    )


def servoscrew(x, d=0):
    return Part([(m, c) for m, c in SCREWP()], "servoscrew").move((x, YM + 4.3 - d, 0))


def SCREWP():  # pointed screw, tip up
    c = trimesh.creation.cone(0.85, 6.5, sections=20)
    c.apply_transform(trimesh.transformations.rotation_matrix(-math.pi / 2, (1, 0, 0)))
    return [
        (c, K["silver"]),
        (cyl("y", 0, 0, 2.2, -1.6, 0), K["silver"]),
        (bx(-1.4, 1.4, -1.65, -1.55, -0.25, 0.25), K["black"]),
        (bx(-0.25, 0.25, -1.65, -1.55, -1.4, 1.4), K["black"]),
    ]


def icons4(bot):
    r = Rack(bot)
    icon("motor", [r.servo(), r.motor_plug()], yaw=-30, pitch=20, w=19, h=14)
    icon("servoscrew", [Part(SCREWP(), "ss")], yaw=-20, pitch=10, w=8, h=11)
    icon("screw6", [screw(6)], yaw=0, pitch=-60, w=7, h=13)
    icon("door", [r.door()], yaw=-30, pitch=20, w=17, h=14)
    icon("lock", [r.lock()], yaw=-30, pitch=25, w=12, h=12)
    icon("foam", [foam()], yaw=-20, pitch=-40, w=18, h=10)
    icon("cover", [r.cover()], yaw=-32, pitch=26, w=17, h=16)
