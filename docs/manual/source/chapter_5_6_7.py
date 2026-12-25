"""Chapters 5 to 7: the face, closing the bot, playing with it."""

from chapter_3_4 import *
import models

BACK = dict(yaw=203, pitch=16)
SIDE = {1: "right", -1: "left"}


def turned(p, b):
    c = b.visor[0]
    return p.move((0, 2 * c, 0), M3((-1, 0, 0), (0, -1, 0), (0, 0, 1)))


def visor_back(bot):
    f = Face(bot)
    return f.visor()


def stack(w, h):
    c, d = w / 2, h / 2 + 4
    return (
        "".join(
            f'<rect x="{c-30}" y="{d+8-5.4*i}" width="22" height="5" rx=".8" fill="#c4c8ce" stroke="#111" stroke-width=".45"/>'
            for i in range(5)
        )
        + f'<ellipse cx="{c-19}" cy="{d-13.6}" rx="3" ry="1.1" fill="#e4002b"/><path d="M{c-4} {d-6} h12 m-4 -3.4 l5 3.4 l-5 3.4" fill="none" stroke="#111" stroke-width="1.1"/>'
        + "".join(
            f'<g transform="translate({c+20+q*15},{d-6})"><circle r="6.4" fill="#c4c8ce" stroke="#111" stroke-width=".5"/><circle r="1.7" fill="#e4002b"/></g>'
            for q in range(2)
        )
    )


def pushpull(bot):
    f = Face(bot)
    S = f.b.magnets

    def g(w, h):
        s = ""
        n = len(S)
        for k, sg in enumerate(sorted(S)):
            x = w * (k + 0.5) / n
            y = h * 0.52
            push = f.dot_out(sg)
            s += f'<rect x="{x-13}" y="{y-11}" width="26" height="24" rx="5" fill="#fff" stroke="#111" stroke-width=".6"/><rect x="{x-9}" y="{y-7}" width="18" height="8" rx="2" fill="#26282e"/><circle cx="{x}" cy="{y+7}" r="1.6" fill="#19c3e6"/>'
            m = x + sg * 20
            s += f'<rect x="{m-1.6}" y="{y-3}" width="3.2" height="12" rx=".6" fill="#c4c8ce" stroke="#111" stroke-width=".5"/><circle cx="{m-sg*2.3}" cy="{y+3}" r="1.1" fill="#e4002b"/><text x="{x}" y="{y+20}" font-size="4.6" font-weight="900" text-anchor="middle">{SIDE[sg]}: {"PUSHES" if push else "PULLS"}</text>'
        return s

    return g


def wires_reach(bot, *looms):  # no wire may be drawn longer than chapter 2 lets you cut it
    red, blk = lengths(bot)
    L = {(c, frozenset((x, y))): l for c, r in (("red", red), ("black", blk)) for x, y, l in r}
    N = {"A": "screen0", "B": "screen0", "R": "hallR", "L": "hallL"}
    for lo in looms:
        for m, n, m2, n2, c, V in lo.ways():
            P = np.array(models.curve(lo.path(m, n, m2, n2, V)), float)
            d = np.linalg.norm(np.diff(P, axis=0), axis=1).sum()
            cut = 70 if m == "S" else 60 if {m, m2} == {"A", "B"} else L[c, frozenset((N.get(m, m), N.get(m2, m2)))]
            assert d <= cut, f"{bot}: {c} wire {m} {n} - {m2} {n2} is drawn {d:.0f} mm long but cut to {cut}"


def ribbon_to(
    bot, gap
):  # the flat 8 cm of the ribbon, from the brain board to the screen of a face that is still `gap` mm away
    _, y, z = Loom(bot).S
    z += gap
    P = [
        (0, Y + 10.6, 1.6),
        (0, Y + 11.4, 7),
        (0, Y + 12, 15),
        (-4, (Y + 16 + y) / 2 + 3, z * 0.58),
        (-7.6, y + 7, z - 5),
        (-7.6, y, z),
    ]
    d = np.linalg.norm(np.diff(np.array(models.curve(P), float), axis=0), axis=1).sum()
    assert d <= 79, f"{bot}: the ribbon is drawn {d:.0f} mm long, only 80 are left flat"
    return idcplug(0, P)


def chapter5(B, bot):
    B.restart("5  The face")
    f = Face(bot)
    b = f.b
    sh, vi, le = f.shell(), f.visor(), f.lens()
    hs = sorted(b.halls)
    eye = (0, b.visor[0], 0)
    c = np.array((0, b.visor[0], b.zf))
    vb = [vi]
    s1 = Step(
        Pic([sh, vi.move((0, 0, 34))], new=["visor"], arrows=[(c + (0, 0, 32), c + (0, 0, 6))], yaw=-30, pitch=18),
        [("shell", 1), ("visor", 1)],
        "**No glue yet.** The visor must sink in flat. Then lay a screen into it from behind: the glass must sink in too. Dark film (optional): lay it on the glass before you clip the screen in.",
        inset=[
            Pic(
                vb
                + [
                    Part(
                        [
                            (
                                extr(
                                    Polygon(
                                        [
                                            (b.up[0] - 1.7, b.up[1] - 1.5),
                                            (b.up[0] + 1.7, b.up[1] - 1.5),
                                            (b.up[0], b.up[1] + 1.7),
                                        ]
                                    ),
                                    0.06,
                                    "z",
                                    b.zf - CAD.VT - 0.08,
                                ),
                                K["white"],
                            )
                        ],
                        "uparrow",
                        lines=False,
                    )
                ],
                yaw=180,
                pitch=0,
                tags=[((*b.up, b.zf - 3), "arrow up", 14, 13), ((*b.stud, b.zf - 3.7), "stud", -9, 12)],
                cap="the back of the visor",
            ),
            Pic([sh, turned(vi, b).move((0, 0, 1.2))], yaw=-30, pitch=18, cap="upside down: it wobbles", mark="no"),
        ],
        check="Fits? Take it out, tiny drops of super glue on the ledge, push it in again.",
    )
    ly = b.lens[0]
    s2 = Step(
        Pic([sh, vi, le.move((0, 0, -44))], new=["lens"], arrows=[((0, ly, -26), (0, ly, 0))], **BACK),
        [("lens", 1)],
        "The lens goes in from behind, notch down. Push until it stops. One dot of glue.",
        inset=[Pic([le], yaw=203, pitch=16, tags=[((0, ly - 5, b.led_z), "notch down", 16, 5)])],
    )
    B.page(s1, s2)
    lab = {sg: "dot to the wall" if f.dot_out(sg) else "dot to the middle of the bot" for sg in b.magnets}
    far = lambda p, sg: p.move((-sg * 22, 0, -8))
    s3 = Step(
        Flat(stack),
        [("magnet", len(b.magnets), "8 x 3 mm")],
        "Take the magnets for **all** bots in one stack. Before you pull one off, put a red dot on its top.",
        stop="Every dot must be on the same side of the stack. Mix them up and the bots push where they should pull.",
    )
    s4 = Step(
        Pic(
            [sh, vi] + [far(f.magnet(sg), sg) for sg in b.magnets],
            new=["magnet"],
            arrows=[((sg * (b.W / 2 - 20), CAD.MAG_Y, -6), (sg * (b.W / 2 - 7), CAD.MAG_Y, -1)) for sg in b.magnets],
            tags=[
                ((sg * (b.W / 2 - 24.5), CAD.MAG_Y, -8), f"{SIDE[sg].upper()}: {lab[sg]}", 0, 22 if sg > 0 else -20)
                for sg in b.magnets
            ],
            yaw=180,
            pitch=14,
        ),
        [("magnet", len(b.magnets))],
        "Seen from **behind**, so right is on your left. **No glue yet:** hold the magnet in with a finger and test. Right? Then a drop of glue, same way round.",
        inset=[Flat(pushpull(bot), cap="Test without glue: a spare magnet, dot to the wall")],
    )
    B.page(s3, s4)
    if hs:
        k = CAD.MAG_Y
        lw = {sg: f.legwires(sg) for sg in hs}
        hh = [f.holder(sg) for sg in hs]
        ha = [f.hall(sg) for sg in hs]
        mg = [f.magnet(sg) for sg in b.magnets]
        s5 = Step(
            Pic(
                [hh[-1], ha[-1].move((0, 0, 14)), lw[hs[-1]].move((0, 0, 14))],
                new=["hall"],
                arrows=[((b.W / 2 - 15.5, k - 5, 19), (b.W / 2 - 15.5, k - 5, 7))],
                yaw=-42,
                pitch=24,
                tags=[((b.W / 2 - 13, k - 3.4, -2.6), "slanted edge", -14, 14)],
            ),
            [("holder", len(hs)), ("hall", len(hs), "with wires")],
            "Slide the sensor into its holder. Either way round is fine. A drop of glue holds it.",
            check="The three bare legs do not touch each other.",
        )
        s6 = Step(
            Pic(
                [sh, vi]
                + mg
                + [q.move((-sg * 18, 0, -14)) for q, sg in zip(hh, hs)]
                + [q.move((-sg * 18, 0, -14)) for q, sg in zip(ha, hs)]
                + [lw[sg].move((-sg * 18, 0, -14)) for sg in hs],
                new=["holder"] + [q.name for q in hh] + ["hall"],
                arrows=[((sg * (b.W / 2 - 24), k, -12), (sg * (b.W / 2 - 13), k, -3)) for sg in hs],
                tags=[
                    ((sg * (b.W / 2 - 28), k, -14), f"{SIDE[sg].upper()}: wire {8 if sg > 0 else 9}", 0, 20)
                    for sg in hs
                ],
                yaw=196,
                pitch=22,
            ),
            [],
            "Glue the holder onto the magnet pad. Slot to the **face**: the legs point forward. The **slanted edge** looks to the middle of the bot.",
            inset=[
                Pic([f.magnet(1), hh[-1], ha[-1], lw[1]], yaw=-42, pitch=24, cap="Legs to the face", mark="ok"),
                Pic(
                    [f.magnet(1)]
                    + [q.move((0, 0, 0), M3((1, 0, 0), (0, 0, -1), (0, 1, 0)), (0, k, 0)) for q in (hh[-1], ha[-1])],
                    yaw=-42,
                    pitch=24,
                    cap="Legs up: the back hits them",
                    mark="no",
                ),
            ],
            stop="Turned round, the sensor is blinded by its own magnet.",
        )
        B.page(s5, s6)
        held = mg + hh + ha
    else:
        held = [f.magnet(sg) for sg in b.magnets]
    N = range(len(b.scr))
    M = range(len(b.clips))
    base = [sh, vi, le] + held
    side = b.belly[0] == "side"
    l7, l8, l9, lA, LB_ = (
        Loom(bot, {"screen": (0, 0, -30)}, ["head", "belly", "light"]),
        Loom(bot, {"light": (0, 0, -34)}, ["head", "belly"]),
        Loom(bot, {"head": (0, -20, -6)}, ["belly"]),
        Loom(bot, {"belly": (-20, 0, -8) if side else (0, 0, -26)}),
        Loom(bot),
    )
    wires_reach(bot, l7, l8, l9, lA, LB_)
    L7, L8, L9, LA = l7.parts(up=True), l8.parts(up=True), l9.parts(), lA.parts(up=-16 if side else True)
    LB = LB_.parts(ribbon=False)
    LT = Loom(bot).parts(up=True)
    s7 = Step(
        Pic(
            base
            + L7
            + [f.screen(i).move((0, 0, -30)) for i in N]
            + [f.clip(i).move((0, 0, -46)) for i in M]
            + [f.clipscrew(i).move((0, 0, -56)) for i in M],
            new=["screen", "screw"] + [f"clip{i}" for i in M],
            arrows=[((b.scr[i]["x"], b.scr[i]["yc"] - 6, -10), (b.scr[i]["x"], b.scr[i]["yc"] - 6, 14)) for i in N],
            **BACK,
        ),
        [("screen", len(b.scr)), ("clip", len(b.clips)), ("screw6", len(b.clips), "M2x6")],
        "Lay the shell on its face. Lower the whole wired set in. Both pads and the light stay **loose** for now. Screen pins at the **top**. Clips on the edge of the board. Stop turning when the screw touches the clip.",
        inset=[
            Pic(
                base + [f.screen(i) for i in N] + [f.clip(i) for i in M] + [f.clipscrew(i) for i in M],
                mark="ok",
                yaw=180,
                pitch=0,
                cap="wires left out of this picture",
            )
        ],
        stop="Cut the solder points on the glass side shorter than 1 mm, or the glass can crack.",
    )
    base += [f.screen(i) for i in N] + [f.clip(i) for i in M] + [f.clipscrew(i) for i in M]
    lt = f.light()
    s8 = Step(
        Pic(base + L8 + [lt.move((0, 0, -34))], new=["light"], arrows=[((0, ly, -14), (0, ly, 4))], **BACK),
        [("light", 1)],
        "The light goes into the tube, its bright side to the front. The wires leave through the gap at the side.",
        inset=[
            Pic(
                base + [lt, f.lighttape()],
                new=["lighttape"],
                box=boxp((-14, ly - 9, b.led_z - 6), (14, ly + 9, b.led_z - 6)),
                **BACK,
            )
        ],
        stop="Electrical tape over its back and onto the tube: it holds the light and covers the bare metal.",
    )
    B.page(s7, s8)
    base += [lt, f.lighttape()]
    hp, bp = f.head(), f.belly()
    hp.name = "headpad"
    s9 = Step(
        Pic(
            base + L9 + [hp.move((0, -20, -6))],
            new=["headpad"],
            arrows=[((b.head, b.top - 20, -4), (b.head, b.top - 7, 0))],
            tags=([((b.head - 4.2, b.top - 23, -6), "three holes", 24, 6)] if side else [])
            + [((b.head + (3 if side else 5), b.top - 21, -6), "head: wire 4", -24, 12)],
            yaw=196,
            pitch=-32,
        ),
        [("touch", 1, "head")],
        "Smooth side to the wall, no wire tips. Thin double-sided tape or a drop of glue. No air gap."
        + (" Its three holes look to the **left**. From behind that is on your right." if side else ""),
    )
    if side:
        p10 = Pic(
            base + LA + [hp, bp.move((-20, 0, -8))],
            new=["touch"],
            arrows=[((b.W / 2 - 18, b.belly[2], b.belly[1] - 7), (b.W / 2 - 5, b.belly[2], b.belly[1] - 1))],
            yaw=222,
            pitch=16,
        )
    else:
        p10 = Pic(
            base + LA + [hp, bp.move((0, 0, -26))],
            new=["touch"],
            arrows=[((b.belly[1], b.belly[2], 0), (b.belly[1], b.belly[2], 16))],
            **BACK,
        )
    s10 = Step(
        p10,
        [("touch", 1, "side" if side else "belly")],
        f"The second pad goes on the {'RIGHT side wall' if side else 'front wall, into its shallow pocket'}. Smooth side to the wall."
        + (" Its three holes look to the **face**, the wires lie flat." if side else ""),
        check="Battery plug apart. Ribbon into the brain board, USB into the brain. Eyes upright? Light blue? Both pads work? Then USB out, ribbon off. The brain stays in.",
    )
    B.page(s9, s10)
    full = base + [hp, bp] + LB
    tp = lambda x, y, z, w=9, h_=6: (bx(x - w / 2, x + w / 2, y - h_ / 2, y + h_ / 2, z - 0.4, z), K["yellow"])
    S = LB_.S
    tapes = Part(
        [tp(0, S[1] + 0.6, S[2] - 2.2, 20, 5)]
        + {
            "ally": [tp(27, 70, 15.6, 9, 5), tp(0, 56.6, 18.6, 20, 5)],
            "bo": [tp(26, 31.4, 16.4, 5, 9), tp(-24, 31.4, 16.4, 5, 9), tp(9, 40.5, 15.6, 9, 5)],
            "eve": [tp(24, 35, 16.4, 9, 5), tp(4, 56.6, 12, 5, 8)],
        }[bot],
        "tapes",
    )
    px = [max(b.posts), min(b.posts)]
    lows = [p for p in b.posts if p[1] < b.cy]
    tops = [p for p in b.posts if p[1] > b.cy]
    px = [max(tops), min(tops)]
    B.page(
        Step(
            Pic(
                base + [hp, bp] + LT + [tapes],
                new=["tapes"],
                yaw=180,
                pitch=0,
                tags=[
                    (
                        (x, y, -27),
                        "keep free",
                        *(
                            (22 if x < 0 else -22, -2)
                            if y > b.cy and bot != "bo"
                            else (12 if x < 0 else -12, -13 if y > b.cy else 13)
                        ),
                    )
                    for x, y in b.posts
                ]
                + [((-15, b.top + 3, -19), "ribbon:|leave free", *((30, -1) if bot != "bo" else (24, 2)))],
            ),
            [],
            f"Tape the flat end of the ribbon onto the {'two screens' if bot == 'bo' else 'screen'}. Press all wires flat against the front and the walls and tape them too. The **ribbon** comes out at the back, red edge on the **right**, seen from behind.",
            check="Nothing lies over the four screw posts or in the slot at the bottom.",
            inset=[
                Pic(
                    full
                    + [
                        Part(
                            [
                                lead(
                                    (
                                        [
                                            (px[0][0] - 14, px[0][1] - 12, -20),
                                            (px[0][0] - 6, px[0][1] - 3, -27.6),
                                            (px[0][0] + 1, px[0][1] + 2, -28),
                                            (px[0][0] - 4, px[0][1] + 8, -22),
                                        ]
                                        if px[0][1] < b.cy
                                        else [
                                            (px[0][0] - 16, px[0][1] - 10, -20),
                                            (px[0][0] - 5, px[0][1] - 2, -27.8),
                                            (px[0][0] + 2, px[0][1] + 1, -28),
                                            (px[0][0] + 3, px[0][1] - 12, -22),
                                        ]
                                    ),
                                    "red",
                                    0.8,
                                )
                            ],
                            "bad",
                        )
                    ],
                    new=["bad"],
                    yaw=190,
                    pitch=8,
                    box=boxp((px[0][0] - 14, px[0][1] - 11, -27), (px[0][0] + 8, px[0][1] + 8, -27)),
                    cap="A wire over a post: the back cannot close",
                    mark="no",
                )
            ],
            split=0.70,
        )
    )


def steps_table(rows):
    return (
        '<table style="width:100%">'
        + "".join(
            f'<tr><td style="width:12mm;font:900 6mm Arial;text-align:center;background:#ffd400">{i+1}</td><td style="width:92mm"><b>{E(a)}</b></td><td>{E(c)}</td></tr>'
            for i, (a, c) in enumerate(rows)
        )
        + "</table>"
    )


def closed(bot, eyes=True, foot=True, on=True):
    f = Face(bot)
    r = Rack(bot)
    b = f.b
    q = [f.shell(), f.visor(), stl(bot, "lens", (25, 195, 230) if on else "white"), r.cover()] + (
        [stl(bot, "foot", "print")] if foot else []
    )
    if eyes:
        q.append(Part(eyes3d(bot), "eyes"))
    return q


def eyes3d(bot):
    b = CAD.Bot(bot)
    z = b.zf - 1.24
    q = []
    for s in b.scr:
        q.append(
            (
                bx(
                    s["x"] - s["lw"] / 2 - 0.4,
                    s["x"] + s["lw"] / 2 + 0.4,
                    s["eye"] - s["lh"] / 2 - 0.4,
                    s["eye"] + s["lh"] / 2 + 0.4,
                    z - 0.3,
                    z - 0.05,
                ),
                (20, 21, 25),
            )
        )
    if bot == "bo":
        for s in b.scr:
            P = Polygon(
                [(s["x"] + 6 * math.cos(t), s["eye"] + 1.8 + 6.2 * math.sin(t)) for t in np.linspace(-math.pi, 0, 40)]
            )
            q.append((extr(P, 0.1, "z", z), (255, 255, 255)))
    else:
        k = 1 if bot == "ally" else 0.76
        for x in (-6.2 * k, 6.2 * k):
            q.append(
                (
                    extr(
                        rect(x - 2.3 * k, b.scr[0]["eye"] - 4.4 * k, x + 2.3 * k, b.scr[0]["eye"] + 4.4 * k)
                        .buffer(-2.2 * k)
                        .buffer(2.2 * k),
                        0.1,
                        "z",
                        z,
                    ),
                    (255, 255, 255),
                )
            )
    return q


def chapter6(B, bot):
    B.restart("6  Close it")
    f, r = Face(bot), Rack(bot)
    b = f.b
    apart, rack = r.all(True), r.all()
    shell = [f.shell(), f.visor(), f.lens(), Part(eyes3d(bot), "eyes")]
    far = 52
    rib = ribbon_to(bot, far)
    inner = (
        [f.light(), f.lighttape(), f.head(), f.belly()]
        + [f.screen(i) for i in range(len(b.scr))]
        + [f.clip(i) for i in range(len(b.clips))]
        + [f.magnet(s) for s in b.magnets]
        + [f.holder(s) for s in b.halls]
        + [f.hall(s) for s in b.halls]
        + Loom(bot).parts(ribbon=False)
    )
    B.page(
        Step(
            Pic(
                apart + [rib] + [q.move((0, 0, far)) for q in shell],
                new=["ribbon"],
                arrows=[((7.6, Y + 34, 2), (7.6, Y + 23, 2))],
                tags=[
                    ((40, 44, 9) if bot == "bo" else (40, 38, 24), "apart!", *((24, 14) if bot == "bo" else (-4, 13)))
                ],
                yaw=58,
                pitch=26,
            ),
            [],
            "Lay the face in front of the back. Push the ribbon plug into the brain board. Red edge to the left.",
            split=0.6,
            inset=[
                Pic(
                    [r.board(), brain(0), r.ribbon().move((0, 9, 0))],
                    new=["ribbon"],
                    tags=[((0, Y + 19, 6), "red edge left", -30, 2)],
                    yaw=-24,
                    pitch=34,
                    box=boxp((-22, 52, -20), (24, 70, 7)),
                )
            ],
            stop="Battery plug apart, switch OFF. Never use the brain's USB and the battery at the same time.",
        ),
        Step(
            Flat(lambda w, h: usbflow(w, h, bot, B.load)),
            [],
            "Do these in order."
            + (
                ""
                if bot == "eve"
                else " While the USB cable is in: no other bot and no loose magnet nearby. For the test have one ready."
            ),
            check="You saw "
            + ("**both** whole screens" if bot == "bo" else "the **whole** screen")
            + " light up and the light glow, heard four notes, saw the white shaft turn, and the screen says **All good**.",
            stop="**Nothing at all?** Switch OFF. Charging cable into the BACK for 2 seconds, out, switch ON. **One part missing?** Look at its wires now, not when the bot is closed.",
        ),
    )
    ep = (
        "**Tape** the joined battery plug upright on the door, right of the booster. Motor plug flat on the left. The **ribbon stays in**: fold it flat above the booster."
        + (" Keep the battery wires away from the right wall." if bot == "eve" else "")
    )
    zz = -52.0
    joined = ribbon_to(bot, -zz)
    B.page(
        Step(
            Pic(
                [q.move((0, 0, zz)) for q in rack + [joined]] + shell + inner,
                new=["cover", "ribbon"],
                arrows=[((-(b.W / 2 - 6), b.cy + b.H * 0.30, -50), (-(b.W / 2 - 6), b.cy + b.H * 0.30, -32))],
                yaw=-118,
                pitch=22,
            ),
            [],
            f"{ep} Slide the back in.",
            inset=[
                Pic(
                    rack + [r.tape()],
                    new=["platape"],
                    tags=[((9, 36, 19.7), "tape", 20, -10), ((-25, 18.8, 4), "motor plug", -16, 8)],
                    yaw=-14,
                    pitch=12,
                    box=boxp((-34, 4, -28), (24, 72, 20)),
                )
            ],
            split=0.56,
            stop="Switch OFF. It must close by hand until the gap is under 1 mm. Something in the way? Open again. Never pull it shut with the screws.",
        ),
        Step(
            Pic(
                closed(bot, foot=False)
                + [switch()]
                + [screw(6).move((x, y, b.zb - 12), M3((-1, 0, 0), (0, 1, 0), (0, 0, -1))) for x, y in b.posts],
                new=["screw"],
                arrows=[((x, y, b.zb - 10), (x, y, b.zb - 1)) for x, y in b.posts],
                yaw=205,
                pitch=16,
            ),
            [("screw6", 4, "M2x6")],
            "Four screws. Tight enough is when the gap is gone.",
        ),
    )
    ar, ft = arm(), stl(bot, "foot", "print")
    C6 = closed(bot, foot=False)
    B.page(
        Step(
            Pic(C6 + [ar.move((0, -16, 0))], new=["arm"], arrows=[((0, -10, 0), (0, 3, 0))], yaw=-25, pitch=-34),
            [("arm", 1, "motor's bag")],
            "Switch on, count to 5, switch off. Push the arm on so that it points **left and right**.",
            inset=[
                Pic(C6 + [ar], yaw=0, pitch=-89.9, mark="ok"),
                Pic(
                    C6 + [ar.move((0, 0, 0), rot(28, 0))],
                    yaw=0,
                    pitch=-89.9,
                    cap="Pull off, turn, try again",
                    mark="no",
                ),
            ],
        ),
        Step(
            Pic(
                C6
                + [ar, ft.move((0, -24, 0)), Part([(m.copy(), c) for m, c in SCREWP()], "armscrew").move((0, -34, 0))],
                new=["foot", "armscrew"],
                arrows=[((0, -30, 0), (0, -14, 0))],
                yaw=-25,
                pitch=-34,
            ),
            [("foot", 1), ("armscrew", 1, "smallest"), ("felt", 4)],
            "**Try it dry first:** you must see a thin gap between foot and body. No gap? Card under the arm (page 6). Then glue in the groove, not in the round hole. Press it on, facing forward. Last the smallest motor screw.",
            inset=[
                Pic(
                    C6
                    + [ar, ft]
                    + [
                        felt().move((x, -0.4, z))
                        for x in (-b.foot[0] / 2 + 8, b.foot[0] / 2 - 8)
                        for z in (-b.foot[1] / 2 + 8, b.foot[1] / 2 - 8)
                    ],
                    yaw=-25,
                    pitch=-60,
                    cap="4 felt pads",
                )
            ],
            check="Switch on and wait a minute: the bot turns a little by itself and nothing scrapes. Never turn it by hand.",
        ),
    )


def usbflow(w, h, bot, load):
    R = (
        ["USB cable: computer to BRAIN", f"Arduino, Serial Monitor (chapter 2, step {load})"]
        + ([] if bot == "eve" else ["type  calibrate  + Enter: Saved"])
        + [
            "type  test  + Enter: Saved",
            "USB cable OUT",
            "battery plug together",
            "switch ON: the test starts",
            "do what the screen says (no motor arm yet)",
            "switch OFF",
        ]
    )
    R = [(str(i + 1), t) for i, t in enumerate(R)]
    st = min(12.4, h / len(R))
    y0 = (h - len(R) * st) / 2
    return "".join(
        f'<g transform="translate({w/2-58},{y0+i*st})"><rect width="116" height="10.4" rx="2" fill="#fff" stroke="#111" stroke-width=".5"/><circle cx="6.4" cy="5.2" r="3.9" fill="#ffd400" stroke="#111" stroke-width=".4"/><text x="6.4" y="7" font-size="5" font-weight="900" text-anchor="middle">{a}</text><text x="14" y="6.9" font-size="4.7" font-weight="700" xml:space="preserve">{html.escape(t)}</text></g>'
        for i, (a, t) in enumerate(R)
    )


def tbl(head, rows, wid=None):
    return (
        '<table style="width:100%">'
        + (
            "<tr>"
            + "".join(f'<th{"" if not wid else f" style=width:{wid[i]}mm"}>{E(x)}</th>' for i, x in enumerate(head))
            + "</tr>"
        )
        + "".join("<tr>" + "".join(f"<td>{E(x)}</td>" for x in q) + "</tr>" for q in rows)
        + "</table>"
    )


def chapter7(B, bot):
    B.bag = "7  Play"
    nm_ = bot.capitalize()
    sec = "side" if bot == "eve" else "belly"
    hero = Pic(
        closed(bot),
        yaw=28 if bot == "eve" else -28,
        pitch=12,
        tags=[
            ((Face(bot).b.head, Face(bot).b.top, 0), "head pad", 26, -8),
            (
                (
                    (CAD.Bot(bot).W / 2, CAD.Bot(bot).belly[2], 8)
                    if bot == "eve"
                    else (CAD.Bot(bot).belly[1], CAD.Bot(bot).belly[2], CAD.Bot(bot).zf - 1)
                ),
                "side pad:|right wall" if bot == "eve" else "belly pad",
                *((-4, 24) if bot == "eve" else (30, 6)),
            ),
        ],
    )
    B.raw(
        f'<div class="bagtag">{B.bag}</div>{B.head(nm_ + " is awake!")}<div style="display:flex;gap:7mm;margin-top:4mm"><div>{hero.html(112, 150)}</div><div style="flex:1">'
        + tbl(
            ["When", "Tap head", f"Tap {sec}", "Hold head 2 s", f"Hold {sec} 2 s"],
            [
                ["Nothing going on", "says 0", "says 1", "birth card", "game menu"],
                ["Game menu", "Mind-Meld", "Spy Check", "-", "-"],
                ["A question", "answer 0", "answer 1", "-", "-"],
                ["Waiting", "-", "-", "-", "stop the game"],
            ],
        )
        + '<div class="card" style="margin-top:5mm"><b>Mind-Meld</b> (all three bots). Three people, one at each bot. Agree on a plan before you start, then no more talking. The bots wait 2 minutes at most. Each bot shows X or Y. Tap head for 0, second pad for 1. <b>XXX</b>: you win with an even number of ones. <b>XYY, YXY, YYX</b>: with an odd number. People win at most 75 % on average. Then the bots play from their stored quantum results.</div><div class="card" style="margin-top:4mm"><b>Spy Check</b> (Ally and Bo). They play 60 stored pairs and compare about half. Is Eve on? She asks if she sits between them: tap her side for yes, her head for no. If yes, she listens in, and the errors jump above 11 %.</div><div class="card" style="margin-top:4mm"><b>Honest:</b> there are no qubits in this bot. It replays stored results. Today they are <b>SIMULATED</b> and the screen says so, until you load results from a real quantum computer.</div></div></div>'
    )
    B.raw(
        f'<div class="bagtag">{B.bag}</div>{B.head("Care")}<div style="display:grid;grid-template-columns:1fr 1fr;gap:6mm;margin-top:5mm">'
        + "".join(
            f'<div class="card"><h2>{a}</h2><div style="font-size:4.3mm;line-height:6mm">{E(t)}</div></div>'
            for a, t in [
                (
                    "Charge",
                    "Switch **OFF** first. USB-C cable into the back of the bot, the other end into a normal USB-A charger. Red light: charging. Blue or green: full, after about 2 hours. Never leave it charging alone.",
                ),
                ("Put away for weeks", "Switch OFF. An empty bot left ON can ruin its battery."),
                (
                    "Open it again",
                    "**1.** Unscrew the small screw under the foot, pull foot and arm off. **2.** Then the four screws at the back. **3.** Pull the back out a little, unplug the ribbon. The arm would block the way and break the motor.",
                ),
                (
                    "New program",
                    "**Without opening:** switch ON, then within 5 seconds one hand on each pad, for a second. Follow the screen (firmware/README.md, Update mode). **By cable:** open the bot, switch OFF, battery plug **apart**. Only then the USB cable into the brain.",
                ),
                (
                    "Stop at once if",
                    "the battery is fat, warm, dented or smells. Switch OFF, put the bot outside on stone, do not charge it again. Old batteries go to e-waste, not in the bin.",
                ),
                (
                    ("Eve pushes the others away", "That is on purpose: she is the spy. Leave a small gap.")
                    if bot == "eve"
                    else (
                        "Ally and Bo ignore each other",
                        "Switch each bot on while it stands alone. Then push them together until the sides **touch**: Ally on the left, Bo on the right.",
                    )
                ),
            ]
        )
        + "</div>"
    )
    B.raw(
        f'<div class="bagtag">{B.bag}</div>{B.head("If something is wrong", "Switch OFF first. Look at the picture of the step again before you unsolder anything.")}<div style="margin-top:4mm">'
        + tbl(
            ["What you see", "Try this, from top to bottom"],
            [
                [
                    "Nothing at all, but the battery is new",
                    "Switch OFF. Charging cable into the back for 2 seconds, pull it out. Switch ON. (The charger board sleeps after a battery is plugged in.)",
                ],
                [
                    "Something gets warm on USB",
                    f"USB out at once. Do the beep test again (chapter 2, step {B.load - 1}). Look at GND and VCC on YOUR screen, the stripes of the diodes and the minus side of the big can.",
                ],
                [
                    "Works from USB, not from the battery",
                    "Measure 4.8 to 5.2 V on the motor cable, red to brown. Nothing: switch, battery plug, orange wire. 3.5 to 4.2 V: the 5V and BAT wires are swapped. 5 V is there: does the silver stripe of the 1N5819 point left?",
                ],
                *(
                    [
                        [
                            "Only one eye dark",
                            "The four joints on that screen, and the four short wires between screen A and screen B: SCL to SCL, SDA to SDA, red to VCC, black to GND.",
                        ]
                    ]
                    if bot == "bo"
                    else []
                ),
                [
                    "Both eyes dark, light and pads work" if bot == "bo" else "Screen dark, light and pads work",
                    "Wires 2 and 3 swapped? Black on GND, red on VCC of YOUR screen?",
                ],
                [
                    "Everything in the face is dead",
                    "Ribbon plug fully in? Red wire must beep with hole 3 of the back socket, the last wire with hole 2.",
                ],
                [
                    "Light stays dark",
                    "Wire 7 must go to DIN, not DO or DOUT. Stripe of the 4148 next to the 1N5819: left.",
                ],
                ["No sound", "S8050 with its flat side left? Speaker plug in? S8050, not S8550?"],
                [
                    "Motor buzzes or scrapes",
                    "Foot rubs, or the arm is not straight. Hold the bot by the head and look underneath. Foot too close to the body: card under the arm, see page 6.",
                ],
                ["Motor turns round and round", "It is a 360 degree motor. You need the 180 degree type."],
                ['"No battery" while it runs on battery', "The two 100k resistors on the brain board."],
                [
                    '"Two of me!"',
                    "Two bots have the same name. A bot that was never named calls itself Ally. Open the one that is NOT Ally, battery plug apart, USB in, type  name bo  or  name eve.",
                ],
                *(
                    []
                    if bot == "eve"
                    else [
                        [
                            "Test says: magnets",
                            "Hold a loose magnet at the side the screen asks for, or the other bot so that the sides touch. Still nothing: look at the sensor's three wires."
                            + (" Or wires 8 and 9 are swapped." if bot == "bo" else ""),
                        ]
                    ]
                ),
                ["Picture upside down", "In pins.h set SCREEN_UPSIDE_DOWN to 1, upload again."],
            ],
            (74, 205),
        )
        + "</div>"
    )


def icons5(bot):
    f = Face(bot)
    b = f.b
    icon("shell", [f.shell()], yaw=-30, pitch=18, w=17, h=17)
    icon("visor", [f.visor()], yaw=-25, pitch=12, w=17, h=12)
    icon("lens", [f.lens()], yaw=203, pitch=16, w=11, h=11)
    icon("magnet", [f.magnet(b.magnets[-1])], yaw=-60 if f.dot_out(b.magnets[-1]) else 60, pitch=18, w=11, h=11)
    if b.halls:
        icon("holder", [f.holder(b.halls[-1])], yaw=150, pitch=22, w=12, h=12)
    icon("clip", [f.clip(0)], yaw=203, pitch=16, w=13, h=11)
    icon("arm", [arm()], yaw=-25, pitch=35, w=20, h=9)
    icon("foot", [stl(bot, "foot", "print")], yaw=-30, pitch=30, w=20, h=11)
    icon("felt", [felt()], yaw=-25, pitch=35, w=11, h=8)
    icon("armscrew", [Part(SCREWP(), "ss")], yaw=-20, pitch=10, w=6, h=8)
