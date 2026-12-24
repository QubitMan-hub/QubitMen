# Printing the QubitMen

Thank you for printing these. Everything fits an ordinary 220 x 220 mm bed with a 0.4 mm nozzle and PLA.

## Print this first

**`0_fit_test_any_colour.3mf`** (about 16 g, 1.5 hours). It checks screw holes, magnet pockets, the USB opening, the motor arm pocket and the light tube on your printer, both upright and lying on their side. Please send it over before printing the rest: if a hole is too tight, one number in the design fixes every part.

**Then print Eve** (plates 5 and 6) and try the real motor, charger and screen in her. She is the smallest and the tightest. If Eve fits, the other two will.

![The fit test](../images/fit_test.png)

| Try this | Good result | If not, change this in `hardware/cad/qubitmen.py` |
|---|---|---|
| Screw an M2 screw into the five posts, and into the four holes in the side of the wall | 1.8 grips and nothing splits (1.7 in the wall) | `PILOT` |
| Press an 8 mm magnet into the three round pockets (8.2, 8.3, 8.5) and the one in the wall | the one in the wall takes it by hand, no hammer | the magnet radius `4.15` |
| Drop the small loose lens into the round tube, wide end first | it drops in and does not rattle | the lens radius `5.15` |
| Push your USB-C cable through the oval | the plug passes easily | the port opening |
| Lay the motor's double arm in the long pocket | it drops in without wobbling | the arm shape in the foot |
| Hold a phone light behind the four small windows (0.6 to 1.2 mm) | an even glow, no bright spot | the lens thickness |

## The plates

All files are in [`hardware/plates`](../hardware/plates). They are already turned the right way up.

| File | Colour | Supports | Layer | Plastic | Time* |
|---|---|---|---|---:|---:|
| `0_fit_test_any_colour.3mf` | any | no | 0.2 mm | 16 g | 1 h 34 |
| `1_ally_shell_white_SUPPORTS.3mf` | white | **yes** | 0.16 mm | 58 g | 5 h 36 |
| `2_ally_cover_and_lenses_white.3mf` | white | no | 0.2 mm | 32 g | 2 h 42 |
| `3_bo_shell_blue_grey_SUPPORTS.3mf` | blue-grey | **yes** | 0.16 mm | 61 g | 5 h 56 |
| `4_bo_cover_blue_grey.3mf` | blue-grey | no | 0.2 mm | 32 g | 2 h 40 |
| `5_eve_shell_orange_SUPPORTS.3mf` | orange | **yes** | 0.16 mm | 35 g | 3 h 34 |
| `6_eve_cover_orange.3mf` | orange | no | 0.2 mm | 22 g | 2 h 00 |
| `7_small_parts_black.3mf` | black | no | 0.2 mm | 23 g | 2 h 18 |
| `8_feet_black_PRINT_LAST.3mf` | black | no | 0.2 mm | 17 g | 1 h 16 |
| **Total** | | | | **297 g** | **about 28 h** |

*Time is from PrusaSlicer with slow, ordinary settings (60 mm/s). A fast printer needs roughly a third of that.

## Settings

- **PLA, 3 walls, 20% infill, 0.2 mm first layer, 3 mm brim.**
- **Supports only for the three shells**: tree (organic) supports, *from the build plate only*, 0.2 mm gap. They stand inside the shell and pull out through the open back.
- **Shells: 0.16 mm layers.** If your slicer has variable layer height, use 0.12 mm for the top 13 mm and 0.08 mm for the last 2 mm. That is the rounded front of the face, and it is what people see. Keep at least 0.8 mm of solid top. If fine rings still show, sand lightly with 400 grit.
- **Seam: "rear".** The shells are already turned so that this puts the seam on the underside, where nobody sees it. Do not turn them.
- **Covers:** the slicer warns about long bridges. That is one 23 mm bridge inside the motor opening. It is meant to be there.
- **Visors print face down.** The bed side is the side people see, so use your cleanest plate.
- **Elephant-foot compensation 0.2 mm** if your slicer has it, so the covers and visors drop in.
- **Feet last.** Motors differ by up to 1 mm, and one number in the foot depends on the real motor. Wait for the go-ahead before printing plate 8.
- Please do not scale anything.

## Colours

White, blue-grey (slate), orange, black. The three small round lenses must be **white or natural**, because the light shines through them. If a colour is missing, any matte colour works.
