# Wiring

All three bots are wired the same way. Ally has one magnet sensor (right), Bo has two, Eve has none.

![Wiring plan](wiring.svg)

## Safety first

1. **Change the charging resistor.** These charger boards push about 1 A into the battery. That is too fast for 600 mAh. Find the resistor marked `122` (1.2 k, joined to pin 2 of the charger chip), remove it, and fit **3.0 k** instead. It then charges at about 0.4 A. If your battery's data sheet allows no more than 300 mA, use 4.0 k.
2. **Set the booster to 5.00 V before anything is connected to its output.** New boards arrive at a random voltage and can destroy everything. Turn the small screw, measure, then lock it with nail varnish.
3. **Battery black goes only to B-.** Every other black wire goes to OUT-. Otherwise the battery protection is bypassed.
4. **Solder one battery wire at a time** and cover the first joint before touching the second. Check red and black with a meter; wire colours are sometimes wrong.
5. **Charge with the bot switched off.** The charger cannot tell when the battery is full while the bot is running. Do not leave the first few charges alone.
6. **Never plug USB into the brain board while the bot is switched on.** The bot could push 5 V back into your computer. That socket is only for loading software, with the cover open and the bot off.

## Notes

- Use a **USB-A to USB-C** cable for charging. Many of these charger boards do nothing with a USB-C to USB-C cable.
- Read the labels on each screen. Some sellers swap VCC and GND, and swapping them kills the screen.
- Bo's two screens can stay on the same address: they show the same eye. To give each its own eye, move the small address resistor on one screen to the `0x7A` position.
- The motor's 10 k resistor from signal to GND stops it jumping at switch-on.
- GPIO21 prints a few characters at switch-on, so the belly light may flash once. That is normal.
- The slide switch is small (rated about 0.5 A). The software keeps the current low by never moving while the radio starts. If the bot restarts when it moves, use a switch rated 2 A.

## Magnets: which way round

Stack all magnets into one stick. Put a pen dot on the top face of each as you slide it off. Every dot is now the same pole.

| Pocket | Dot faces | Result |
|---|---|---|
| Ally, right side | out | pulls Bo |
| Bo, left side | in | pulls Ally |
| Bo, right side | out | |
| Eve, left side | out | pushes Ally and Bo away |
| Eve, right side | in | pushes Bo away |

Check with two bots before the glue sets. Keep magnets away from small children: swallowed magnets are dangerous.
