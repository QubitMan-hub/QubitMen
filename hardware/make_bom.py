"""Parts list for all three bots. Prices in INR including GST. Writes hardware/BOM.csv and docs/BOM.md"""
import csv, pathlib
R = pathlib.Path(__file__).resolve().parent.parent
E, H, P, L = "ElectronicsComp", "Hubtronics", "Probots", "Local shop or any seller"
B = [  # group, part, what to look for, quantity, price each, shop, seen = read on the shop's page or listing on 24 Dec 2026
("Screens", "1.3 inch white OLED, I2C, 4 pins (Ally)", "SH1106, 35.4 x 33.5 mm, pins NOT soldered on", 1, 387.04, E, 1),
("Screens", "0.96 inch white OLED, I2C, 4 pins (Bo 2, Eve 1)", "SSD1306, about 27 x 28 mm, pins NOT soldered on", 3, 199.42, E, 1),
("Brain", "ESP32-C3 SuperMini", "no header pins soldered", 3, 249, H, 1),
("Movement", "SG90 servo (1 spare)", "with its bag of arms and screws", 4, 89.68, E, 1),
("Senses", "TTP223 touch module (1 spare)", "small red one, 15 x 11 mm", 7, 10.38, E, 1),
("Senses", "49E linear Hall sensor (1 spare)", "linear type, not a switch type", 4, 41.30, E, 1),
("Senses", "8 x 3 mm round magnet (1 spare)", "N35 or stronger", 6, 22.42, E, 1),
("Light and sound", "Single WS2812B on a round 9-10 mm board", "", 3, 22.42, E, 1),
("Light and sound", "Speaker, 10 mm, 8 ohm", "", 3, 69, P, 1),
("Light and sound", "S8050 transistor (2 spare)", "TO-92", 5, 3, H, 1),
("Power", "600 mAh LiPo 503040, with protection", "43 x 30.5 x 6 mm at most", 3, 195, P, 1),
("Power", "TP4056 USB-C charger, with protection", "6 pads: has OUT+ and OUT-", 3, 18.88, E, 1),
("Power", "MT3608 booster", "37 x 17 mm", 3, 46.02, H, 1),
("Power", "SS-12F15 slide switch", "the type with two screw ears, 15 mm apart", 4, 9, L, 0),
("Power", "470 uF 10 V capacitor", "8 mm wide, 12 mm long", 3, 5, H, 0),
("Small parts", "Resistors, diodes, small capacitors", "per bot: 3.0k, 2x 100k, 2x 10k, 1k, 470, 330, 47 ohm 1/2 W; 1N5819; 2x 1N4148; 10 uF x2; 0.1 uF x5", 3, 45, L, 0),
("Small parts", "Perfboard, wire, heat-shrink", "26 AWG for power, 30 AWG for signals", 1, 230, L, 0),
("Small parts", "Screws and felt", "18x M2x8 and 7x M2x6 self-tapping, 6x M2x8 with nuts, 12 felt pads 10 mm", 1, 220, L, 0),
("Bodies", "PLA plastic in four colours, by weight", "white, blue-grey, orange, black; includes supports and the fit test", 300, 0.90, "Your friend's spools", 0),
("Bodies", "Dark window film for the visors (optional)", "a small offcut hides the screen edges", 1, 100, L, 0),
("Delivery", "Three electronics orders", "Probots 99; the other two do not publish theirs", 1, 299, "", 0)]
g, seen = {}, 0
for a, b, n, q, u, s, k in B: g[a] = g.get(a, 0) + q*u; seen += q*u*k
sub = sum(g.values()); spare = .12*sub; tot = sub + spare; spools = 2903 - 270
with open(R/"hardware/BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["Group", "Part", "Look for", "Quantity", "Price each INR", "Total INR", "Shop", "Basis"])
    for a, b, n, q, u, s, k in B: w.writerow([a, b, n, q, u, round(q*u, 2), s, "seen 24 Dec 2026" if k else "estimate"])
m = ["# Parts list for all three bots", "", f"**Total: about ₹{round(tot,-1):,.0f}**, printed by a friend who charges only for plastic. That includes 12% spare (₹{spare:,.0f}).", "",
 f"- Prices read on shop pages or listings on 24 December 2026: ₹{seen:,.0f}. The other ₹{sub-seen:,.0f} are estimates.",
 f"- If you have to buy a full 1 kg spool of each colour instead (₹2,903 for four on Moglix), the total is about ₹{round(tot+spools*1.12,-1):,.0f}, and most of the plastic is left over.",
 "- Not included: soldering iron, solder, multimeter, glue, a USB-A to USB-C cable.", "", "| Part | Look for | Qty | Each ₹ | Total ₹ | Shop |", "|---|---|---:|---:|---:|---|"]
last = None
for a, b, n, q, u, s, k in B:
    if a != last: m.append(f"| **{a}** | | | | **{g[a]:,.0f}** | |"); last = a
    m.append(f"| {b} | {n} | {q} | {u:g} | {q*u:,.0f}{'' if k else ' (est.)'} | {s} |")
m += [f"| **Spare, 12%** | | | | **{spare:,.0f}** | |", f"| **Total** | | | | **{tot:,.0f}** | |", "",
 "## Buy these first", "", "Buy one motor, one 0.96 inch screen, one charger and two magnets, and print the fit test, before ordering the rest. Copies of the same part differ by up to half a millimetre between sellers.", ""]
(R/"docs/BOM.md").write_text("\n".join(m), encoding="utf-8"); print({k: round(v) for k, v in g.items()}, f"seen {seen:.0f} sub {sub:.0f} spare {spare:.0f} total {tot:.0f} with spools {tot+spools*1.12:.0f}")
