# Parts list for all three bots

**Total: about ₹7,240**, if the printing costs you only the plastic. That includes 12% spare (₹776).

- The shops are in India. Anywhere else, search for the words in *Look for*; all parts are common ones except the brain board, which [any board factory can make](../hardware/brain_board).
- Prices read on shop pages on 24 December 2026: ₹4,535. The other ₹1,928 are estimates.
- If you have to buy a full 1 kg spool of each colour instead (₹2,903 for four on Moglix), the total is about ₹10,130, and most of the plastic is left over.
- Not included: soldering iron, solder, multimeter, glue, tape, a USB-A to USB-C data cable.
- The booklets in [docs/manual](manual) show a picture of every part and how many one bot needs.

| Part | Look for | Qty | Each ₹ | Total ₹ | Shop |
|---|---|---:|---:|---:|---|
| **Screens** | | | | **985** | |
| 1.3 inch white OLED (Ally) | I2C, **4 pins**, SH1106, board 35.4 x 33.5 mm, pins not soldered on | 1 | 387.04 | 387 | ElectronicsComp |
| 0.96 inch white OLED (Bo 2, Eve 1) | I2C, **4 pins**, SSD1306, one colour, board 27.3 x 27.8 mm, glass 26.7 x 19.3 mm, pins not soldered on | 3 | 199.42 | 598 | ElectronicsComp |
| **Brain** | | | | **1,780** | |
| ESP32-C3 SuperMini | 8 holes on each side, pins not soldered on | 3 | 249 | 747 | Hubtronics |
| Brain board, 5 pieces | made from `hardware/brain_board/brain_board_factory_files.zip`: 44 x 33 mm, 2 layers, 1.6 mm. Price ₹799 + GST | 1 | 943 | 943 | LionCircuits |
| Sockets and pins | 6 sockets with 8 holes, 6 strips with 8 pins, all 2.54 mm, one row | 1 | 90 | 90 (est.) | Local shop or any seller |
| **Movement** | | | | **494** | |
| SG90 motor (1 spare) | **180 degrees**, not 360, with its bag of arms and screws | 4 | 89.68 | 359 | ElectronicsComp |
| Motor extension cable | servo type, 3 wires, 15 cm or longer; you use the end with pins | 3 | 45 | 135 (est.) | Local shop or any seller |
| **Senses** | | | | **372** | |
| TTP223 touch pad (1 spare) | small **red** one, 15 x 11 mm, not the 24 x 24 mm one | 7 | 10.38 | 73 | ElectronicsComp |
| 49E magnet sensor (1 spare) | **linear**; not 3144, 44E or a KY module | 4 | 41.3 | 165 | ElectronicsComp |
| Magnet 8 x 3 mm (1 spare) | neodymium N35 or stronger, no hole | 6 | 22.42 | 135 | ElectronicsComp |
| **Light and sound** | | | | **289** | |
| WS2812B light | one light on a round board, 9.5 to 10 mm | 3 | 22.42 | 67 | ElectronicsComp |
| Speaker, 10 mm | 8 ohm, at most 3.5 mm thick | 3 | 69 | 207 | Probots |
| S8050 transistor (2 spare) | TO-92, not S8550 | 5 | 3 | 15 | Hubtronics |
| **Power** | | | | **855** | |
| LiPo battery 503040, 600 mAh | 3.7 V, **with protection board**, may be charged with **400 mA** or more, at most 43 x 31 x 6 mm | 3 | 195 | 585 | Probots |
| TP4056 charger, USB-C | **6 pads** (OUT+ B+ B- OUT-), at most 17.5 x 29 mm | 3 | 18.88 | 57 | ElectronicsComp |
| MT3608 booster | 37 x 17 mm | 3 | 46.02 | 138 | Hubtronics |
| KCD11 rocker switch (1 spare) | 10 x 15 mm, **2 pins**, not KCD1 | 4 | 15 | 60 | Probots |
| 470 uF can | 10 or 16 V, 8 mm wide, at most 12 mm tall | 3 | 5 | 15 (est.) | Hubtronics |
| **Plugs** | | | | **339** | |
| JST-SM 2-pin pair with wires | for the battery: both halves | 3 | 20 | 60 (est.) | Local shop or any seller |
| JST-XH 3-pin | 2.5 mm, plug with 15 cm wires **and** the straight socket for the board; not PH | 3 | 25 | 75 (est.) | Local shop or any seller |
| JST-XH 2-pin | the same with 2 pins | 3 | 20 | 60 (est.) | Local shop or any seller |
| Flat cable with 2 x 5 plugs | 10 wires, 30 cm, **2.54 mm**, plugs with holes at both ends; one cable makes two bots | 2 | 57 | 114 (est.) | Local shop or any seller |
| Box socket 2 x 5 | 2.54 mm, straight | 3 | 10 | 30 (est.) | Local shop or any seller |
| **Small parts** | | | | **525** | |
| Resistors, diodes, disc capacitors | per bot: 3.0k, 2x 100k, 2x 10k, 1k, 470, 330, 47 ohm **1/2 W**; 1N5819; 2x 1N4148; 2x 106 (10 uF); 3x 104 (0.1 uF), legs 5 mm apart | 3 | 45 | 135 (est.) | Local shop or any seller |
| Wire, shrink sleeve, foam tape | thin wire 28 or 30 AWG in red, black, yellow; 24 or 26 AWG in red, black, orange | 1 | 200 | 200 (est.) | Local shop or any seller |
| Screws and felt | **30x M2 x 6** pan head, self-tapping, for plastic (25 are used); 12 felt pads 10 mm | 1 | 120 | 120 (est.) | Local shop or any seller |
| Holder for 2 AA cells, and the cells | to set the booster and test the magnet sensors; fresh ones, not rechargeable | 1 | 70 | 70 (est.) | Local shop or any seller |
| **Bodies** | | | | **424** | |
| PLA plastic in four colours, by weight | white, blue-grey, orange, black; includes supports and the fit test | 360 | 0.9 | 324 (est.) | By weight, from any spool |
| Dark window film for the visors (optional) | a small offcut hides the screen edges | 1 | 100 | 100 (est.) | Local shop or any seller |
| **Delivery** | | | | **400** | |
| Four orders | Probots 99; the others do not publish theirs | 1 | 400 | 400 (est.) |  |
| **Spare, 12%** | | | | **776** | |
| **Total** | | | | **7,239** | |

## Buy these first

Before ordering the rest, buy one motor, one charger, one rocker switch, two magnets, the M2 x 6 screws and the screen of the bot you build first. Print the fit test and try them; [BUILD.md](BUILD.md) says which parts to measure with a ruler instead. Copies of the same part differ by up to half a millimetre between sellers.

## Easy to buy wrong

| Wrong | Right | How to see it |
|---|---|---|
| Charger with 4 pads | 6 pads | it says OUT+ and OUT- as well as B+ and B- |
| Motor with 360 degrees | 180 degrees | the shop title; a 360 one never stops turning |
| 3144 or 44E sensor | 49E | the print on the part |
| JST-PH plugs | JST-XH | 2.5 mm between the pins, not 2.0 mm |
| Flat cable with 1.27 mm pins | 2.54 mm | the plug is about 17 mm long |
| KCD1 switch | KCD11 | the body is 10 x 15 mm, not 15 x 21 mm |
| SPI screen with 7 pins | I2C with 4 pins | GND VCC SCL SDA |
| Battery for 300 mA charging | 400 mA or more | the shop page or data sheet: "maximum charge current". Only 300? See rule 1 in [WIRING.md](WIRING.md) |
| Dark grey ferrite magnet | shiny silver neodymium | the colour, and it pulls hard |
