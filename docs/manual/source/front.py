"""Everything around the steps: cover, how to read, tools, parts, chapter openers, the last page."""

from chapter_5_6_7 import *

ACC = {"ally": "#d8d3c4", "bo": "#6f859d", "eve": "#f0812b"}
CAT = {  # icon: (name, what to look for when you buy it)
    "pcb": ("Brain board", "made from our files: github.com/ QubitMan-hub/QubitMen"),
    "r10k": ("Resistor 10k", "1/4 W"),
    "r100k": ("Resistor 100k", "1/4 W"),
    "r470": ("Resistor 470", "1/4 W"),
    "r1k": ("Resistor 1k", "1/4 W"),
    "r330": ("Resistor 330", "1/4 W"),
    "r3k": ("Resistor 3k", "1/4 W, goes on the charger"),
    "r47": ("Resistor 47, thick", "47 ohm, **1/2 W**"),
    "4148": ("Diode 1N4148", "small, orange glass"),
    "5819": ("Diode 1N5819", "black, silver stripe"),
    "104": ("Disc 104", "0.1 uF, legs 5 mm apart"),
    "106": ("Disc 106", "10 uF, 16 V or more"),
    "s8050": ("Transistor S8050", "**not** S8550"),
    "470u": ("Can 470 uF", "10 or 16 V, 8 mm wide, at most 12 mm tall"),
    "socket": ("Socket, 8 holes", "2.54 mm, one row"),
    "pins8": ("Pin strip, 8 pins", "2.54 mm, one row"),
    "xh3": ("White socket, 3 pins", "**JST-XH** 2.5 mm. Not PH"),
    "xh2": ("White socket, 2 pins", "**JST-XH** 2.5 mm. Not PH"),
    "box": ("Box socket, 10 pins", "2 x 5, 2.54 mm, straight"),
    "brain": ("Brain: ESP32-C3 SuperMini", "8 holes on each side, pins not soldered on"),
    "touch": ("Touch pad TTP223", "small **red** one, 15 x 11 mm. Not the 24 x 24 one"),
    "light": ("Light WS2812B", "one light on a round board, 9.5 to 10 mm"),
    "hall": ("Magnet sensor 49E", "**linear**. Not 3144, not 44E, not a module"),
    "ribbon": ("Flat cable, 10 wires", "2 x 5 plugs both ends, 30 cm, **2.54 mm**. One cable makes two bots"),
    "charger": ("Charger TP4056, USB-C", "**6 pads**: OUT+ B+ B- OUT-. At most 17.5 x 29 mm"),
    "booster": ("Booster MT3608", "37 x 17 mm, blue screw block"),
    "battery": (
        "Battery 503040, 600 mAh",
        "LiPo 3.7 V **with protection board**, may be charged with **400 mA**, at most 43 x 31 x 6 mm",
    ),
    "sma": ("Battery plug, half 1", "**JST-SM** 2-pin pair with wires: the half with hidden metal"),
    "smb": ("Battery plug, half 2", "the other half of the same pair"),
    "speaker": ("Speaker, 10 mm", "8 ohm, at most 3.5 mm thick"),
    "xh2lead": ("Plug with 2 wires", "JST-XH 2.5 mm, 15 cm"),
    "xh3lead": ("Plug with 3 wires", "JST-XH 2.5 mm, 15 cm"),
    "tail": ("Motor extension cable", "servo type, 3 wires, 15 cm or longer. You use the end with pins"),
    "switch": ("Rocker switch KCD11", "10 x 15 mm, **2 pins**. Not KCD1"),
    "motor": ("Motor SG90", "**180 degrees**. Not 360. Comes with arm and screws"),
    "magnet": ("Magnet 8 x 3 mm", "neodymium, silver, no hole. Buy one more to test with"),
    "wire_red": ("Red wire", "face 28-30 AWG, power 24-26 AWG"),
    "wire_black": ("Black wire", "face 28-30 AWG, power 24-26 AWG"),
    "wire_orange": ("Orange wire", "24-26 AWG, 14 cm"),
    "wire_yellow": ("Yellow wire", "28-30 AWG, 60 mm"),
    "foam": ("Foam tape", "double-sided, 1 mm, for the booster"),
    "felt": ("Felt pads", "10 mm round. Not rubber"),
    "screw6": ("Screw M2 x 6", "for plastic, pan head, self-tapping. Get a few more"),
    "shell": ("Body", "plate {S}"),
    "cover": ("Back", "plate {C}"),
    "visor": ("Visor", "plate 7"),
    "lens": ("Lens", "plate 2, white. Narrow end: Ally 9.1, Bo 8.5, Eve 6.7 mm"),
    "door": ("Door", "plate 7"),
    "lock": ("Charger lock", "plate 7, five sizes: 25 to 29"),
    "holder": ("Sensor holder", "plate 7"),
    "clip": ("Screen clip", "plate 7"),
    "foot": ("Foot", "plate 8"),
}
CAT["screen"] = None
PRINTED = ("shell", "cover", "visor", "lens", "door", "lock", "holder", "clip", "foot")
INBAG = ("servoscrew", "arm", "armscrew", "pins7")
ONCE = {
    "pcb",
    "brain",
    "screen",
    "touch",
    "light",
    "hall",
    "ribbon",
    "charger",
    "booster",
    "battery",
    "sma",
    "smb",
    "speaker",
    "switch",
    "motor",
    "magnet",
    "xh2lead",
    "xh3lead",
    "foam",
    "shell",
}


def cat(bot, k):
    if k == "screen":
        return (
            ("Screen 1.3 inch, white", "OLED **I2C, 4 pins**, SH1106, board 35.4 x 33.5 mm")
            if bot == "ally"
            else (
                "Screen 0.96 inch, white",
                "OLED **I2C, 4 pins**, SSD1306, board 27.3 x 27.8 mm, glass 26.7 x 19.3 mm",
            )
        )
    n, t = CAT[k]
    return n, t.replace("{S}", {"ally": "1", "bo": "3", "eve": "5"}[bot]).replace(
        "{C}", {"ally": "2", "bo": "4", "eve": "6"}[bot]
    )


def count(B):  # what each chapter needs for the first time, and the whole list
    seen, per, tot = set(), {}, {}
    for bag, L in B.items.items():
        here = {}
        for k, n, *e in L:
            k = "charger" if k == "charger3k" else k
            if k == "pins7":
                continue
            if k in ONCE:
                here[k] = max(here.get(k, 0), n if not isinstance(n, str) else int(n))
            else:
                here[k] = here.get(k, 0) + int(n)
        per[bag] = {k: n for k, n in here.items() if not (k in ONCE and k in seen)}
        seen |= set(here)
        for k, n in per[bag].items():
            tot[k] = tot.get(k, 0) + n
    tot["cover"] = 1
    return per, tot


def item(bot, k, n, words=True):
    if k in INBAG:
        nm_, t = {"servoscrew": ("Pointed screws", ""), "arm": ("Motor arm", ""), "armscrew": ("Smallest screw", "")}[
            k
        ][0], "in the motor's bag"
    else:
        nm_, t = cat(bot, k)
    return (
        f'<div class="it"><div class="im"><img src="{ICON[k][0]}"></div><div><b class="c">{n}x</b><div class="nm">{E(nm_)}</div>'
        + (f'<div class="bw">{E(t)}</div>' if words else "")
        + "</div></div>"
    )


def hero(bot, ch):
    r = Rack(bot)
    f = Face(bot)
    if ch == 1:
        return Pic([pcb(), *[small(n) for n in PCB.P if PCB.P[n][0] != "wires"], brain()], yaw=-28, pitch=32)
    if ch == 2:
        h = Harness(bot)
        return Pic(h.modules() + [h.ribbon()] + h.wires() + h.extra(), yaw=0, pitch=6)
    if ch == 3:
        return Pic(
            [
                r.charger(),
                r.w_battery(),
                r.plug_b(),
                r.w_ground(),
                r.booster(),
                switch(),
                r.w_switch(),
                r.w_switched(),
                r.power(),
            ],
            yaw=-30,
            pitch=20,
        )
    if ch == 4:
        return Pic(r.all(True), yaw=-32, pitch=26)
    if ch == 5:
        b = f.b
        N = range(len(b.scr))
        M = range(len(b.clips))
        return Pic(
            [f.shell(), f.visor(), f.lens(), f.light(), f.head(), f.belly()]
            + [f.magnet(s) for s in b.magnets]
            + [f.holder(s) for s in b.halls]
            + [f.hall(s) for s in b.halls]
            + [f.lighttape()]
            + [f.screen(i) for i in N]
            + [f.clip(i) for i in M]
            + [f.clipscrew(i) for i in M],
            yaw=203,
            pitch=16,
        )
    return Pic(closed(bot), yaw=-28, pitch=12)


def opener(B, bot, bag, L):
    no, name = bag.split("  ")
    ks = [k for k in L]
    c = 3 if len(ks) > 8 else 2
    return (
        f'<section class="page bag"><div style="display:flex;gap:8mm;height:182mm"><div style="width:112mm"><div class="bagno">{no}</div><h1 style="margin:7mm 0 4mm;color:#fff;-webkit-text-stroke:.35mm #111">{E(name)}</h1><div class="card" style="padding:1.5mm">{hero(bot, int(no)).html(106, 84)}</div></div><div style="flex:1;align-self:center"><div class="items" style="grid-template-columns:repeat({c},1fr)">'
        + "".join(item(bot, k, L[k], words=len(ks) <= 12) for k in ks)
        + ('<div class="it"><div class="nm">Nothing new: use what you made before.</div></div>' if not ks else "")
        + '</div></div></div><div class="pn">@PN@</div></section>'
    )


TOOLS = [
    (
        "Soldering iron",
        "thin tip, thin solder, solder wick",
        '<path d="M-9 7 L3 -5" stroke="#26282e" stroke-width="4.4" stroke-linecap="round"/><path d="M3 -5 L9 -11" stroke="#c4c8ce" stroke-width="2"/><path d="M8 -10 l3 -3" stroke="#e08a00" stroke-width="1.4"/>',
    ),
    (
        "Multimeter",
        "volt, ohm and beep",
        '<rect x="-7" y="-12" width="14" height="23" rx="2" fill="#ffc400" stroke="#111" stroke-width=".5"/><rect x="-5" y="-10" width="10" height="6" fill="#d6e6cf" stroke="#111" stroke-width=".3"/><circle cy="3" r="3.6" fill="#333"/>',
    ),
    (
        "Cross screwdriver",
        "PH00 or PH0",
        '<path d="M-10 6 L0 0" stroke="#e4002b" stroke-width="5" stroke-linecap="round"/><path d="M0 0 L11 -6.6" stroke="#8d9298" stroke-width="1.8"/>',
    ),
    (
        "Cutter and pliers",
        "small ones",
        '<path d="M-7 9 L2 -3 M7 9 L-2 -3" stroke="#2f6fb5" stroke-width="3" stroke-linecap="round"/><path d="M2 -3 L-2 -11 M-2 -3 L2 -11" stroke="#8d9298" stroke-width="2.4"/>',
    ),
    ("Tweezers", "", '<path d="M-9 8 Q0 -2 9 -9 M-7 10 Q3 1 9 -9" fill="none" stroke="#8d9298" stroke-width="1.6"/>'),
    (
        "Glue",
        "super glue, tiny drops",
        '<path d="M-4 10 V-3 h8 V10 Z" fill="#fff" stroke="#111" stroke-width=".6"/><path d="M-2.4 -3 L0 -11 L2.4 -3 Z" fill="#e4002b" stroke="#111" stroke-width=".5"/>',
    ),
    (
        "Tape",
        "electrical, thin double-sided, paper for labels",
        '<circle r="9" fill="#26282e" stroke="#111"/><circle r="4.4" fill="#e3edf4" stroke="#111" stroke-width=".5"/>',
    ),
    (
        "Shrink sleeve",
        "2 to 3 mm. The side of the hot iron shrinks it",
        '<rect x="-10" y="-2.6" width="20" height="5.2" rx="1" fill="#26282e"/><ellipse cx="10" rx="1.2" ry="2.6" fill="#555"/>',
    ),
    (
        "2 AA cells in a holder",
        "fresh ones, not rechargeable",
        '<rect x="-11" y="-6" width="22" height="12" rx="1" fill="#333"/><rect x="-9" y="-5" width="18" height="4.4" rx=".8" fill="#28a050"/><rect x="-9" y=".6" width="18" height="4.4" rx=".8" fill="#28a050"/>',
    ),
    (
        "USB-C cable, USB-A end",
        "one that carries data",
        '<path d="M-10 6 C-4 6 0 -8 5 -4" fill="none" stroke="#26282e" stroke-width="1.8"/><rect x="5" y="-7" width="7" height="5" rx="1.6" fill="#8d9298" stroke="#111" stroke-width=".4"/>',
    ),
    (
        "Eye protection",
        "clipped legs fly",
        '<path d="M-10 -3 h20 v4 a4.6 4.6 0 0 1 -9 1 h-2 a4.6 4.6 0 0 1 -9 -1 Z" fill="#cfe9f5" stroke="#111" stroke-width=".7"/>',
    ),
    (
        "Marker, toothpick",
        "red dots, and the key",
        '<path d="M-9 7 L6 -8" stroke="#e4002b" stroke-width="3.4"/><path d="M6 -8 l3 -3" stroke="#111" stroke-width="1.6"/><path d="M-3 10 L11 -4" stroke="#d6aa6e" stroke-width="1.1"/>',
    ),
    (
        "Computer",
        "with internet and a USB socket",
        '<rect x="-10" y="-9" width="20" height="13" rx="1.2" fill="#33363c" stroke="#111" stroke-width=".5"/><rect x="-8.4" y="-7.4" width="16.8" height="9.8" fill="#bfe3f2"/><path d="M-13 8 L-10.4 4 H10.4 L13 8 Z" fill="#c4c8ce" stroke="#111" stroke-width=".5"/>',
    ),
    (
        "Flat screwdriver",
        "2 mm, for the brass screw",
        '<path d="M-10 6 L0 0" stroke="#2f6fb5" stroke-width="5" stroke-linecap="round"/><path d="M0 0 L8 -4.8" stroke="#8d9298" stroke-width="1.6"/><path d="M7.4 -6 L12 -8.6 L12.8 -7.2 L8.6 -3.8 Z" fill="#8d9298"/>',
    ),
    (
        "4 small clip wires",
        "crocodile or test clips",
        '<path d="M-7 4 C-3 12 3 -8 7 2" fill="none" stroke="#d62828" stroke-width="1.6"/><path d="M-9.4 -6 L-8 -1 L-9.6 6 H-4.4 L-6 -1 L-4.6 -6" fill="#e4002b" stroke="#111" stroke-width=".5"/><path d="M4.6 -7 L6 -2 L4.4 5 H9.6 L8 -2 L9.4 -7" fill="#e4002b" stroke="#111" stroke-width=".5"/>',
    ),
    (
        "Ruler, nail polish",
        "the polish locks the brass screw",
        '<rect x="-12" y="3" width="24" height="6" fill="#ffd42a" stroke="#111" stroke-width=".5"/><path d="M-9 3 v3 M-5 3 v2 M-1 3 v3 M3 3 v2 M7 3 v3" stroke="#111" stroke-width=".6"/><rect x="-4" y="-6" width="8" height="7.4" rx="1.4" fill="#e4002b" stroke="#111" stroke-width=".5"/><rect x="-1.7" y="-13" width="3.4" height="7" rx=".8" fill="#26282e"/>',
    ),
]


def readme(bot, first):
    left = f'<svg width="96mm" height="44mm" viewBox="0 0 96 44"><rect x="33" y="4" width="30" height="34" rx="6" fill="#fff" stroke="#111" stroke-width=".6"/><rect x="37" y="9" width="22" height="10" rx="2.4" fill="#26282e"/><rect x="43.4" y="11" width="2.6" height="6" rx="1.2" fill="#fff"/><rect x="50" y="11" width="2.6" height="6" rx="1.2" fill="#fff"/><circle cx="48" cy="27" r="2" fill="#19c3e6"/><text x="15" y="24" font-size="6" font-weight="900" text-anchor="middle">LEFT</text><text x="81" y="24" font-size="6" font-weight="900" text-anchor="middle">RIGHT</text></svg>'
    rows = [
        (
            '<div class="num" style="font-size:10mm;line-height:10mm">1</div>',
            "One step. Do it completely before the next one.",
        ),
        (
            '<div class="parts" style="height:9mm;width:16mm"><b style="font:800 4mm Arial">2x</b></div>',
            "The parts you need for this step.",
        ),
        (
            '<div style="width:14mm;height:8mm;border:.8mm solid #e4002b;border-radius:2mm;background:#ddd"></div>',
            "Red outline: this is new in the picture.",
        ),
        (f'<svg width="16mm" height="8mm" viewBox="0 0 16 8">{arrow_svg((1, 4), (15, 4))}</svg>', "Move it this way."),
        (
            '<div class="check" style="margin:0;height:8mm;width:15mm"><i>✓</i></div>',
            "Check. Go on only when it is true.",
        ),
        (
            '<div class="stop" style="margin:0;height:8mm;width:15mm"><i>!</i></div>',
            "Stop. This mistake breaks something.",
        ),
    ]
    return (
        f'<section class="page"><h1>How to read this booklet</h1><div style="display:flex;gap:8mm;margin-top:5mm"><div style="width:150mm"><table style="width:100%">'
        + "".join(
            f'<tr><td style="width:24mm;height:13.5mm">{a}</td><td style="font:700 4.3mm/5.4mm Arial">{t}</td></tr>'
            for a, t in rows
        )
        + '</table><div class="card" style="margin-top:5mm;text-align:center">'
        + left
        + '<div class="say">Left and right: always as you see the face looking at you.</div></div></div><div style="flex:1"><div class="card"><h2>Chapters</h2><table style="width:100%">'
        + "".join(
            f'<tr><td style="font:900 6mm Arial;text-align:center;width:12mm;background:#ffd400">{b.split("  ")[0]}</td><td style="font:700 4.4mm Arial">{E(b.split("  ")[1])}</td><td style="text-align:right;width:20mm">page {p}</td></tr>'
            for b, p in first
        )
        + '</table></div><div class="card" style="margin-top:5mm;font:400 4mm/5.4mm Arial"><b>Before you start</b><br>First time soldering? Practise ten joints on a scrap board. Build <b>one</b> bot completely before you start the next. Eve is the smallest, start with Ally or Bo.</div></div></div><div class="pn">@PN@</div></section>'
    )


def toolpage():
    return (
        '<section class="page"><h1>Tools and safety</h1><div class="items" style="grid-template-columns:repeat(4,1fr);margin-top:4mm;gap:2mm">'
        + "".join(
            f'<div class="it" style="height:21mm"><div class="im"><svg width="18mm" height="18mm" viewBox="-14 -14 28 28">{s}</svg></div><div><div class="nm" style="font-size:4mm;line-height:4.6mm">{a}</div><div class="bw" style="font-size:3.4mm;line-height:4mm">{t}</div></div></div>'
            for a, t, s in TOOLS
        )
        + '</div><div style="display:grid;grid-template-columns:1fr 1fr;gap:2.4mm;margin-top:4mm">'
        + "".join(
            f'<div class="stop" style="margin:0;min-height:17mm;font-size:4.1mm;line-height:5.2mm"><i>!</i><span>{E(t)}</span></div>'
            for t in (
                "**The battery is live from the first second.** Never let its two wires touch. Never cut both at once. Never solder with the battery plugged in.",
                "**Never use the brain's USB and the battery at the same time.** Before USB: switch OFF and battery plug apart.",
                "**A fat, warm or dented battery is finished.** Put it outside on stone. Do not charge it, do not press it into the bot.",
                "**350 degrees.** Put the iron back in its stand every time. Open a window. Wash your hands after soldering. Children only with an adult.",
                "**Small magnets and small screws** are dangerous for small children and pets. Keep them in a closed box.",
                "**Charge only with the bot switched OFF** and with somebody at home.",
            )
        )
        + '</div><div class="pn">@PN@</div></section>'
    )


def partpages(bot, tot):
    order = [k for k in CAT if k in tot]
    el = [k for k in order if k not in PRINTED]
    pr = [k for k in order if k in PRINTED]
    out = []
    half = (len(el) + 1) // 2
    for i, ks in enumerate((el[:half], el[half:])):
        out.append(
            f'<section class="page"><h1>Parts for {bot.capitalize()}  {i+1}/3</h1><div class="items" style="grid-template-columns:repeat(4,1fr);margin-top:4mm;gap:2mm">'
            + "".join(item(bot, k, tot[k]) for k in ks)
            + '</div><div class="pn">@PN@</div></section>'
        )
    scr = '<svg width="250mm" height="26mm" viewBox="0 0 250 26"><g transform="translate(12,8)"><path d="M0 0 h3.8 v1.5 h-3.8 Z M.9 1.5 h2 v4.8 l-1 1.2 l-1 -1.2 Z" fill="#c4c8ce" stroke="#111" stroke-width=".25"/></g><text x="22" y="14" font-size="4.4" font-weight="800">The only screw you buy, in real size: M2 x 6</text><path d="M130 12 h50 M130 9 v6 M180 9 v6" stroke="#111" stroke-width=".6"/><text x="186" y="13.6" font-size="4" font-weight="700">must measure 50 mm on paper</text></svg>'
    out.append(
        f'<section class="page"><h1>Parts for {bot.capitalize()}  3/3: printed</h1><div class="items" style="grid-template-columns:repeat(3,1fr);margin-top:5mm">'
        + "".join(item(bot, k, tot[k]) for k in pr)
        + f'</div><div class="check" style="margin-top:6mm;min-height:14mm"><i>✓</i><span>Print the <b>fit test</b> (plate 0) first and try the real screw, magnet, switch, USB plug and motor arm in it. Copies of the same part differ from shop to shop.</span></div><div class="stop" style="min-height:14mm"><i>!</i><span>Before you print the body and the visor, measure the board of your screen ({'35.4 x 33.5' if bot == 'ally' else '27.3 x 27.8'} mm) and your charger (at most 17.5 x 29 mm). Take all supports out of the body.</span></div><div class="stop" style="min-height:14mm"><i>!</i><span><b>Print the foot last.</b> Push the arm onto the motor. From the flat side of the motor to the outside of the arm: 9.3 mm. Yours is less? Put paper or card of the difference under the arm when you glue it into the foot.</span></div><div class="card" style="margin-top:5mm">{scr}</div><div class="pn">@PN@</div></section>'
    )
    return out


def trio(yaw=-20, pitch=10):
    q = []
    x = 0
    for k, b in enumerate(("ally", "bo", "eve")):
        W = CAD.Bot(b).W
        x += W / 2 + ((0, 3, 26)[k])
        for p in closed(b):
            q.append(p.move((x, 0, 0)))
        x += W / 2
    return q


def cover(bot, pieces):
    no = {"ally": 1, "bo": 2, "eve": 3}[bot]
    return f'<section class="page bag" style="padding:0"><div style="position:absolute;left:14mm;top:12mm"><div style="font:900 15mm/16mm Arial Black,Arial;color:#111">QubitMen</div><div style="font:900 50mm/48mm Arial Black,Arial;color:#fff;-webkit-text-stroke:1.1mm #111;letter-spacing:-2mm">{bot.capitalize()}</div></div><div style="position:absolute;left:14mm;bottom:12mm;display:flex;gap:4mm;align-items:end"><div class="card" style="text-align:center;font:900 11mm/11mm Arial Black,Arial">{pieces}<div style="font:700 4mm Arial">pieces</div></div><div class="card" style="text-align:center;font:900 11mm/11mm Arial Black,Arial">{no}/3<div style="font:700 4mm Arial">booklet</div></div><div class="card" style="font:700 4mm/5.2mm Arial;width:62mm">Hot iron and lithium battery inside: adults, or children with an adult.</div></div><div style="position:absolute;right:8mm;top:8mm">{Pic(closed(bot), yaw=-28, pitch=12).html(140, 194)}</div></section>'


def last():
    return f'<section class="page"><h1>Collect all three</h1><div style="margin-top:2mm">{Pic(trio(), yaw=-18, pitch=10).html(279, 138)}</div><div class="say" style="text-align:center;font-size:5mm;line-height:7mm">Ally and Bo click together: Ally on the left, Bo on the right. Eve pushes both away. She is the spy.<br>Files, program and news: github.com/QubitMan-hub/QubitMen</div><div class="pn">@PN@</div></section>'


def make(bot, out):
    icons1()
    icons2(bot)
    icons4(bot)
    icons5(bot)
    B = Book(f"QubitMen {bot.capitalize()}: building instructions", ACC[bot])
    for c in (chapter1, chapter2, chapter3, chapter4, chapter5, chapter6):
        c(B, bot)
    per, tot = count(B)
    n7 = len(B.pages)
    chapter7(B, bot)
    B.pages.append(last())
    steps = B.pages
    starts = {i: b for b, i in B.first.items()}
    pages = []
    where = {}
    nfront = 6
    for i, p in enumerate(steps):
        if i in starts and starts[i] in per:
            where[starts[i]] = nfront + len(pages) + 1
            pages.append(opener(B, bot, starts[i], per[starts[i]]))
        if i == n7:
            where["7  Play and care"] = nfront + len(pages) + 1
        pages.append(p)
    pieces = sum(tot.values())
    B.pages = [cover(bot, pieces), readme(bot, sorted(where.items())), toolpage(), *partpages(bot, tot)] + pages
    assert len(B.pages) == nfront + len(pages)
    wrong = 1 + next(i for i, p in enumerate(B.pages) if "<h1>If something is wrong</h1>" in p)
    B.pages = [p.replace("@WRONG@", str(wrong)) for p in B.pages]
    f = B.write(f"book_{bot}")
    pdf(f, out)
    print(bot, len(B.pages), "pages,", pieces, "pieces,", round(pathlib.Path(out).stat().st_size / 1e6, 1), "MB")
    print(bot, tot)


if __name__ == "__main__":
    make(sys.argv[1], sys.argv[2])
