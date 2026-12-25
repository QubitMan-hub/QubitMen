# Wiring

**To build a bot, follow its booklet in [docs/manual](manual), not this page.** This page is the same wiring as one table, for people who want to check or change something.

All three bots are wired the same way. Ally has one magnet sensor (right), Bo has two, Eve has none. Left and right are as you see the bot's face looking at you.

## Power

| From | To | Wire |
|---|---|---|
| Battery + / - | plug JST-SM, then charger `B+` / `B-` | red / black |
| Charger `OUT+` | switch, one tab | red, 8 cm |
| Switch, other tab | booster `VIN+` | orange, 14 cm |
| Charger `OUT-` | booster `VIN-` | black, 14 cm |
| Brain board `POWER`: `BAT` | booster `VIN+` (second wire there) | plug lead, JST-XH 3-pin |
| Brain board `POWER`: `GND` (the middle pin) | booster `VOUT-` | the same lead |
| Brain board `POWER`: `5V` | booster `VOUT+` | the same lead |
| Brain board `SPK` | speaker, either way round | JST-XH 2-pin |
| Brain board `MOT`: `S`, `5V`, `G` | motor: orange, red, brown | half of an extension cable |

The colours of ready-made plug leads differ from shop to shop. Go by the printed names, never by the colours.

## The flat cable to the face

| Wire | Goes to | Pin of the brain |
|---:|---|---|
| 1 (red) | `VCC` of the screen(s), both touch pads and the magnet sensors (3.3 V) | 3.3 |
| 2 | `SCL` of the screen(s) | 7 |
| 3 | `SDA` of the screen(s) | 6 |
| 4 | head pad `I/O` | 4 |
| 5 | belly pad `I/O` (Eve: side pad) | 5 |
| 6 | light `5V` | through a diode |
| 7 | light `DIN` | 21 |
| 8 | right magnet sensor, signal | 3 |
| 9 | left magnet sensor, signal (Bo only) | 1 |
| 10 | `GND` of everything in the face | G |

The brain board itself is described in [hardware/brain_board/parts.py](../hardware/brain_board/parts.py). `check_board.py` compares the finished factory files with a list of connections written by hand.

## Rules that protect the parts

1. **Change the charging resistor.** These charger boards push about 1 A into the battery. That is too fast for 600 mAh. Remove the resistor marked `122` (1.2 k) and fit **3.0 k** instead. It then charges at about 0.4 A. The battery must allow that: some of this size allow only 0.3 A. For those, fit **4.7 k** (about 0.25 A).
2. **Set the booster to 5.00 V before anything is connected to its output.**
3. **Battery black goes only to `B-`.** Every other black wire goes to `OUT-`. Otherwise the battery protection is bypassed.
4. **One battery wire at a time.** Never have both ends bare.
5. **Charge with the bot switched off**, with a **USB-A to USB-C** cable. Many of these charger boards do nothing with a cable that has USB-C at both ends.
6. **Never use the brain's USB and the battery together.** Before USB: switch OFF and battery plug apart.
7. **Read the names on each screen.** Some sellers swap `VCC` and `GND`, and swapping them kills the screen.

## Notes

- Bo's two screens stay on the same address: they show the same eye. To give each its own eye, move the small address resistor on one screen to the `0x7A` position.
- GPIO21 prints a few characters at switch-on, so the light may flash once. That is normal.
- After a battery is plugged in, many charger boards sleep until they get power from a charging cable once.

## Magnets: which way round

Stack all magnets into one stick. Put a red dot on the top face of each before you slide it off. Every dot is now the same pole.

| Pocket | Dot faces | Result |
|---|---|---|
| Ally, right side | the wall | pulls Bo |
| Bo, left side | you | pulls Ally |
| Bo, right side | the wall | |
| Eve, left side | the wall | pushes Ally and Bo away |
| Eve, right side | you | pushes Bo away |

Keep magnets away from small children: swallowed magnets are dangerous.
