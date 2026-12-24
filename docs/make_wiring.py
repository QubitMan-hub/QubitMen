"""Draws docs/wiring.svg, the one wiring plan used by all three bots."""
import pathlib
W, H = 1240, 900; o = []
C = dict(bat="#c0392b", five="#e07b00", three="#b8860b", gnd="#30363d", sig="#1f6feb", bus="#1a7f5a")
def t(x, y, s, size=15, w=400, a="start", c="#1b2230"): o.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{w}" text-anchor="{a}" fill="{c}">{s}</text>')
def b(x, y, w, h, title, lines=(), fill="#fff"):
    o.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="12" fill="{fill}" stroke="#aab4c0" stroke-width="1.5"/>'); t(x+14, y+25, title, 16, 700)
    for i, l in enumerate(lines): t(x+14, y+47+i*19, l, 13, c="#4a5564")
def l(pts, c, lab=None, at=None, a="middle", w=3):
    o.append(f'<polyline points="{" ".join(f"{x},{y}" for x, y in pts)}" fill="none" stroke="{C[c]}" stroke-width="{w}" stroke-linejoin="round" stroke-linecap="round"/>')
    if lab: o.append(f'<text x="{at[0]}" y="{at[1]}" font-size="12.5" font-weight="600" text-anchor="{a}" fill="{C[c]}">{lab}</text>')
t(40, 48, "QubitMen wiring: the same for Ally, Bo and Eve", 25, 700)
t(40, 74, "Power runs along the top. Signals run down from the brain board. Every black GND wire joins at the charger's OUT&#8722; pad.", 14, c="#4a5564")
# power row
b(40, 110, 170, 92, "Battery", ["600 mAh LiPo", "red B+, black B&#8722;"]); b(270, 110, 190, 92, "Charger (TP4056)", ["charge resistor 3.0 k", "USB-C faces the back"]); b(520, 110, 130, 92, "Switch", ["between OUT+", "and VIN+"]); b(710, 110, 190, 92, "Booster (MT3608)", ["set to 5.00 V first,", "then connect"]); b(960, 110, 240, 92, "5 V rail", ["470 &#181;F + 0.1 &#181;F across it,", "stripe of the 470 to GND"], "#fff4e3")
l([(210, 150), (270, 150)], "bat"); l([(460, 150), (520, 150)], "bat", "OUT+", (490, 141)); l([(650, 150), (710, 150)], "bat", "VIN+", (680, 141)); l([(900, 150), (960, 150)], "five", "VOUT+", (930, 141))
# brain
b(420, 330, 330, 470, "Brain board (ESP32-C3 SuperMini)", [], "#eef4ff")
pins = [("5V", "five"), ("3V3", "three"), ("GND", "gnd"), ("GPIO0", "sig"), ("GPIO1", "sig"), ("GPIO3", "sig"), ("GPIO4", "sig"), ("GPIO5", "sig"), ("GPIO6", "bus"), ("GPIO7", "bus"), ("GPIO10", "sig"), ("GPIO20", "sig"), ("GPIO21", "sig")]
left = ["5V", "3V3", "GND", "GPIO0", "GPIO1", "GPIO3"]; right = ["GPIO6", "GPIO7", "GPIO4", "GPIO5", "GPIO21", "GPIO10", "GPIO20"]
yl = {k: 390+i*68 for i, k in enumerate(left)}; yr = {k: 382+i*62 for i, k in enumerate(right)}
for k in left: t(434, yl[k]+5, k, 14, 700)
for k in right: t(736, yr[k]+5, k, 14, 700, "end")
t(585, 780, "Leave GPIO2, 8 and 9 empty", 13, 600, "middle", "#9a3412")
# left side
l([(1080, 202), (1080, 262), (300, 262), (300, 390), (420, 390)], "five", "D1: 1N5819, stripe towards the brain, then 10 &#181;F from the 5V pin to GND", (690, 254))
b(40, 330, 210, 74, "3.3 V rail", ["10&#8211;22 &#181;F to GND"], "#fff9e0"); l([(420, 458), (330, 458), (330, 366), (250, 366)], "three")
b(40, 424, 210, 84, "GND", ["everything black goes here", "never to battery B&#8722;"], "#f1f3f5"); l([(420, 526), (300, 526), (300, 466), (250, 466)], "gnd")
b(40, 528, 210, 96, "Battery level", ["VIN+ &#8594; 100 k &#8594; GPIO0", "GPIO0 &#8594; 100 k + 0.1 &#181;F &#8594; GND"]); l([(420, 594), (250, 594)], "sig")
b(40, 644, 210, 74, "Magnet sensor, left", ["49E, 3.3 V: only Bo"]); l([(420, 662), (250, 662)], "sig")
b(40, 738, 210, 74, "Magnet sensor, right", ["49E, 3.3 V: Ally and Bo"]); l([(420, 730), (330, 730), (330, 775), (250, 775)], "sig")
# right side
b(900, 340, 300, 86, "Screen or screens", ["3.3 V. SDA to GPIO6, SCL to GPIO7", "Bo: both screens on the same two wires"]); l([(750, 382), (900, 382)], "bus", "SDA", (825, 374)); l([(750, 444), (820, 444), (820, 404), (900, 404)], "bus", "SCL", (790, 436))
b(900, 444, 300, 64, "Head touch (TTP223)", ["3.3 V, I/O to GPIO4"]); l([(750, 506), (850, 506), (850, 476), (900, 476)], "sig")
b(900, 524, 300, 64, "Belly touch (TTP223)", ["3.3 V, I/O to GPIO5. On Eve: right side"]); l([(750, 568), (900, 568)], "sig")
b(900, 604, 300, 82, "Belly light (WS2812B)", ["power: brain 5V pin &#8594; 1N4148 &#8594; light", "data: GPIO21 &#8594; 330 &#937; &#8594; DIN"]); l([(750, 630), (900, 630)], "sig", "330 &#937;", (825, 622))
b(900, 702, 300, 82, "Speaker + S8050", ["5 V &#8594; 47 &#937; &#189; W &#8594; speaker &#8594; collector", "GPIO10 &#8594; 1 k &#8594; base, 10 k base to GND"]); l([(750, 692), (830, 692), (830, 742), (900, 742)], "sig", "1 k", (866, 734))
b(900, 800, 300, 76, "Motor (SG90)", ["red to 5 V rail, brown to GND", "orange &#8592; 470 &#937; &#8592; GPIO20, 10 k to GND"]); l([(750, 754), (800, 754), (800, 838), (900, 838)], "sig", "470 &#937;", (850, 830))
for i, (k, s) in enumerate((("bat", "battery voltage"), ("five", "5 V"), ("three", "3.3 V"), ("gnd", "GND"), ("sig", "signal"), ("bus", "screen bus"))):
    x = 40+i*138; o.append(f'<line x1="{x}" y1="866" x2="{x+26}" y2="866" stroke="{C[k]}" stroke-width="4" stroke-linecap="round"/>'); t(x+34, 871, s, 13)
svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" font-family="Segoe UI, Arial, sans-serif"><rect width="{W}" height="{H}" fill="#f7f8fa"/>' + "".join(o) + "</svg>"
pathlib.Path(__file__).with_name("wiring.svg").write_text(svg, encoding="utf-8")
