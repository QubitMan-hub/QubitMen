"""Parts list for all three bots. Prices in INR including GST. Writes hardware/BOM.csv and docs/BOM.md"""

import csv, pathlib

R = pathlib.Path(__file__).resolve().parent.parent
E, H, P, L, LC = "ElectronicsComp", "Hubtronics", "Probots", "Local shop or any seller", "LionCircuits"
B = [  # group, part, what to look for, quantity, price each, shop, seen = price read on the shop's page on 24 Dec 2026
    (
        "Screens",
        "1.3 inch white OLED (Ally)",
        "I2C, **4 pins**, SH1106, board 35.4 x 33.5 mm, pins not soldered on",
        1,
        387.04,
        E,
        1,
    ),
    (
        "Screens",
        "0.96 inch white OLED (Bo 2, Eve 1)",
        "I2C, **4 pins**, SSD1306, one colour, board 27.3 x 27.8 mm, glass 26.7 x 19.3 mm, pins not soldered on",
        3,
        199.42,
        E,
        1,
    ),
    ("Brain", "ESP32-C3 SuperMini", "8 holes on each side, pins not soldered on", 3, 249, H, 1),
    (
        "Brain",
        "Brain board, 5 pieces",
        "made from `hardware/brain_board/brain_board_factory_files.zip`: 44 x 33 mm, 2 layers, 1.6 mm. Price ₹799 + GST",
        1,
        943,
        LC,
        1,
    ),
    ("Brain", "Sockets and pins", "6 sockets with 8 holes, 6 strips with 8 pins, all 2.54 mm, one row", 1, 90, L, 0),
    ("Movement", "SG90 motor (1 spare)", "**180 degrees**, not 360, with its bag of arms and screws", 4, 89.68, E, 1),
    (
        "Movement",
        "Motor extension cable",
        "servo type, 3 wires, 15 cm or longer; you use the end with pins",
        3,
        45,
        L,
        0,
    ),
    ("Senses", "TTP223 touch pad (1 spare)", "small **red** one, 15 x 11 mm, not the 24 x 24 mm one", 7, 10.38, E, 1),
    ("Senses", "49E magnet sensor (1 spare)", "**linear**; not 3144, 44E or a KY module", 4, 41.30, E, 1),
    ("Senses", "Magnet 8 x 3 mm (1 spare)", "neodymium N35 or stronger, no hole", 6, 22.42, E, 1),
    ("Light and sound", "WS2812B light", "one light on a round board, 9.5 to 10 mm", 3, 22.42, E, 1),
    ("Light and sound", "Speaker, 10 mm", "8 ohm, at most 3.5 mm thick", 3, 69, P, 1),
    ("Light and sound", "S8050 transistor (2 spare)", "TO-92, not S8550", 5, 3, H, 1),
    (
        "Power",
        "LiPo battery 503040, 600 mAh",
        "3.7 V, **with protection board**, may be charged with **400 mA** or more, at most 43 x 31 x 6 mm",
        3,
        195,
        P,
        1,
    ),
    ("Power", "TP4056 charger, USB-C", "**6 pads** (OUT+ B+ B- OUT-), at most 17.5 x 29 mm", 3, 18.88, E, 1),
    ("Power", "MT3608 booster", "37 x 17 mm", 3, 46.02, H, 1),
    ("Power", "KCD11 rocker switch (1 spare)", "10 x 15 mm, **2 pins**, not KCD1", 4, 15, P, 1),
    ("Power", "470 uF can", "10 or 16 V, 8 mm wide, at most 12 mm tall", 3, 5, H, 0),
    ("Plugs", "JST-SM 2-pin pair with wires", "for the battery: both halves", 3, 20, L, 0),
    (
        "Plugs",
        "JST-XH 3-pin",
        "2.5 mm, plug with 15 cm wires **and** the straight socket for the board; not PH",
        3,
        25,
        L,
        0,
    ),
    ("Plugs", "JST-XH 2-pin", "the same with 2 pins", 3, 20, L, 0),
    (
        "Plugs",
        "Flat cable with 2 x 5 plugs",
        "10 wires, 30 cm, **2.54 mm**, plugs with holes at both ends; one cable makes two bots",
        2,
        57,
        L,
        0,
    ),
    ("Plugs", "Box socket 2 x 5", "2.54 mm, straight", 3, 10, L, 0),
    (
        "Small parts",
        "Resistors, diodes, disc capacitors",
        "per bot: 3.0k, 2x 100k, 2x 10k, 1k, 470, 330, 47 ohm **1/2 W**; 1N5819; 2x 1N4148; 2x 106 (10 uF); 3x 104 (0.1 uF), legs 5 mm apart",
        3,
        45,
        L,
        0,
    ),
    (
        "Small parts",
        "Wire, shrink sleeve, foam tape",
        "thin wire 28 or 30 AWG in red, black, yellow; 24 or 26 AWG in red, black, orange",
        1,
        200,
        L,
        0,
    ),
    (
        "Small parts",
        "Screws and felt",
        "**30x M2 x 6** pan head, self-tapping, for plastic (25 are used); 12 felt pads 10 mm",
        1,
        120,
        L,
        0,
    ),
    (
        "Small parts",
        "Holder for 2 AA cells, and the cells",
        "to set the booster and test the magnet sensors; fresh ones, not rechargeable",
        1,
        70,
        L,
        0,
    ),
    (
        "Bodies",
        "PLA plastic in four colours, by weight",
        "white, blue-grey, orange, black; includes supports and the fit test",
        360,
        0.90,
        "By weight, from any spool",
        0,
    ),
    ("Bodies", "Dark window film for the visors (optional)", "a small offcut hides the screen edges", 1, 100, L, 0),
    ("Delivery", "Four orders", "Probots 99; the others do not publish theirs", 1, 400, "", 0),
]
g, seen = {}, 0
for a, b, n, q, u, s, k in B:
    g[a] = g.get(a, 0) + q * u
    seen += q * u * k
sub = sum(g.values())
spare = 0.12 * sub
tot = sub + spare
spools = 2903 - 324
with open(R / "hardware/BOM.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["Group", "Part", "Look for", "Quantity", "Price each INR", "Total INR", "Shop", "Basis"])
    for a, b, n, q, u, s, k in B:
        w.writerow(
            [
                a,
                b,
                n.replace("**", "").replace("`", ""),
                q,
                u,
                round(q * u, 2),
                s,
                "seen 24 Dec 2026" if k else "estimate",
            ]
        )
m = [
    "# Parts list for all three bots",
    "",
    f"**Total: about ₹{round(tot,-1):,.0f}**, if the printing costs you only the plastic. That includes 12% spare (₹{spare:,.0f}).",
    "",
    "- The shops are in India. Anywhere else, search for the words in *Look for*; all parts are common ones except the brain board, which [any board factory can make](../hardware/brain_board).",
    f"- Prices read on shop pages on 24 December 2026: ₹{seen:,.0f}. The other ₹{sub-seen:,.0f} are estimates.",
    f"- If you have to buy a full 1 kg spool of each colour instead (₹2,903 for four on Moglix), the total is about ₹{round(tot+spools*1.12,-1):,.0f}, and most of the plastic is left over.",
    "- Not included: soldering iron, solder, multimeter, glue, tape, a USB-A to USB-C data cable.",
    "- The booklets in [docs/manual](manual) show a picture of every part and how many one bot needs.",
    "",
    "| Part | Look for | Qty | Each ₹ | Total ₹ | Shop |",
    "|---|---|---:|---:|---:|---|",
]
last = None
for a, b, n, q, u, s, k in B:
    if a != last:
        m.append(f"| **{a}** | | | | **{g[a]:,.0f}** | |")
        last = a
    m.append(f"| {b} | {n} | {q} | {u:g} | {q*u:,.0f}{'' if k else ' (est.)'} | {s} |")
m += [
    f"| **Spare, 12%** | | | | **{spare:,.0f}** | |",
    f"| **Total** | | | | **{tot:,.0f}** | |",
    "",
    "## Buy these first",
    "",
    "Before ordering the rest, buy one motor, one charger, one rocker switch, two magnets, the M2 x 6 screws and the screen of the bot you build first. Print the fit test and try them; [BUILD.md](BUILD.md) says which parts to measure with a ruler instead. Copies of the same part differ by up to half a millimetre between sellers.",
    "",
    "## Easy to buy wrong",
    "",
    "| Wrong | Right | How to see it |",
    "|---|---|---|",
    "| Charger with 4 pads | 6 pads | it says OUT+ and OUT- as well as B+ and B- |",
    "| Motor with 360 degrees | 180 degrees | the shop title; a 360 one never stops turning |",
    "| 3144 or 44E sensor | 49E | the print on the part |",
    "| JST-PH plugs | JST-XH | 2.5 mm between the pins, not 2.0 mm |",
    "| Flat cable with 1.27 mm pins | 2.54 mm | the plug is about 17 mm long |",
    "| KCD1 switch | KCD11 | the body is 10 x 15 mm, not 15 x 21 mm |",
    "| SPI screen with 7 pins | I2C with 4 pins | GND VCC SCL SDA |",
    '| Battery for 300 mA charging | 400 mA or more | the shop page or data sheet: "maximum charge current". Only 300? See rule 1 in [WIRING.md](WIRING.md) |',
    "| Dark grey ferrite magnet | shiny silver neodymium | the colour, and it pulls hard |",
    "",
]
(R / "docs/BOM.md").write_text("\n".join(m), encoding="utf-8", newline="\n")
print(
    {k: round(v) for k, v in g.items()},
    f"seen {seen:.0f} sub {sub:.0f} spare {spare:.0f} total {tot:.0f} with spools {tot+spools*1.12:.0f}",
)
