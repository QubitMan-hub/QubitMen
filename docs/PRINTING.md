# Printing the QubitMen

Everything fits an ordinary 220 x 220 mm bed with a 0.4 mm nozzle and PLA. Does someone else print for you? Send them this page and the folder [`hardware/plates`](../hardware/plates).

## Print this first

**`0_fit_test_any_colour.3mf`** (about 19 g, under 2 hours). It checks screw holes, magnet pockets, the USB opening, the switch opening, the motor arm pocket and the light tube on your printer. Try it with your real parts before you print the rest: if a hole is too tight, one number in the design fixes every part.

**Printing all three?** Then print Eve and the small black parts next (plates 5, 6 and 7) and try the real motor, charger, switch and screen in her. She is the smallest and the tightest. If Eve fits, the other two will.

![The fit test](../images/fit_test.png)

| Try this | Good result | If not, change this in `hardware/cad/qubitmen.py` |
|---|---|---|
| Screw an M2 screw into the five posts, and into the four holes in the side of the wall | 1.8 grips and nothing splits (1.7 in the wall) | `PILOT` |
| Press an 8 mm magnet into the three round pockets (8.2, 8.3, 8.5) and the one in the wall | the one in the wall takes it by hand, no hammer | `MAGNET_R` |
| Drop the small loose lens into the round tube, wide end first | it drops in and does not rattle | `LENS_R` |
| Push your USB-C cable through the oval | the plug passes easily. If a few thin threads hang in the opening, cut them off with a knife | the port opening |
| Press the rocker switch into the square opening | it clicks in and stays when you push it from behind with a thumb | the switch opening |
| Lay the motor's double arm in the long pocket | it drops in without wobbling | the arm shape in the foot |
| Hold a phone light behind the four small windows (0.6 to 1.2 mm) | an even glow, no bright spot | the lens thickness |

After a change, make new print files: set up Python as in [CONTRIBUTING.md](../CONTRIBUTING.md), run `python hardware/cad/qubitmen.py`, then `python hardware/cad/make_plates.py`. Print the fit test again.

The screen and the charger have no place in the fit test. Measure them before you print a body or a visor: see step 3 in [BUILD.md](BUILD.md).

## The plates

All files are in [`hardware/plates`](../hardware/plates). They are already turned the right way up.

| File | Colour | Supports | Layer | Plastic | Time* |
|---|---|---|---|---:|---:|
| `0_fit_test_any_colour.3mf` | any | no | 0.2 mm | 19 g | 1 h 50 |
| `1_ally_shell_white_SUPPORTS.3mf` | white | **yes** | 0.16 mm | 70 g | 6 h 32 |
| `2_ally_cover_and_lenses_white.3mf` | white | no | 0.2 mm | 38 g | 3 h 26 |
| `3_bo_shell_blue_grey_SUPPORTS.3mf` | blue-grey | **yes** | 0.16 mm | 70 g | 6 h 37 |
| `4_bo_cover_blue_grey.3mf` | blue-grey | no | 0.2 mm | 37 g | 3 h 20 |
| `5_eve_shell_orange_SUPPORTS.3mf` | orange | **yes** | 0.16 mm | 45 g | 4 h 24 |
| `6_eve_cover_orange.3mf` | orange | no | 0.2 mm | 28 g | 2 h 43 |
| `7_small_parts_black.3mf` | black | no | 0.2 mm | 32 g | 3 h 14 |
| `8_feet_black_PRINT_LAST.3mf` | black | no | 0.2 mm | 21 g | 1 h 28 |
| **Total** | | | | **359 g** | **about 34 h** |

**For one bot only:** Ally needs plates 1, 2, 7 and 8. Bo needs 3, 4, 7 and 8, Eve 5, 6, 7 and 8, and each of them one white lens: [`bo_lens.stl`](../hardware/stl/bo/bo_lens.stl) or [`eve_lens.stl`](../hardware/stl/eve/eve_lens.stl). Plates 7 and 8 hold the parts for all three; delete in your slicer what you do not need.

*Time is from PrusaSlicer with slow, ordinary settings (60 mm/s). A fast printer needs roughly a third of that.

**Which lens is whose?** Plate 2 has three white lenses. Measure the narrow end: 9.1 mm is Ally's, 8.5 mm is Bo's, 6.7 mm is Eve's.

## Settings

- **PLA, 3 walls, 20% infill, 0.2 mm first layer, 3 mm brim.**
- **Supports only for the three shells**: tree (organic) supports, *from the build plate only*, 0.2 mm gap. They stand inside the shell and pull out through the open back.
- **Shells: 0.16 mm layers.** If your slicer has variable layer height, use 0.12 mm for the top 13 mm and 0.08 mm for the last 2 mm. That is the rounded front of the face, and it is what people see. Keep at least 0.8 mm of solid top. If fine rings still show, sand lightly with 400 grit.
- **Seam: "rear".** The shells are already turned so that this puts the seam on the underside, where nobody sees it. Do not turn them.
- **Lenses and fit test:** the slicer warns about "floating bridge anchors" in the light tube. The thin ring there is meant to be a short bridge. The covers slice without a warning.
- **Charger locks:** plate 7 has five lengths, 25 to 29, three of each. The builder needs the one that matches the charger board; the others are spare.
- **Visors print face down.** The bed side is the side people see, so use your cleanest plate.
- **Elephant-foot compensation 0.2 mm** if your slicer has it, so the covers and visors drop in.
- **Feet last.** Motors differ by up to 1 mm, and one number in the foot depends on the real motor. Measure your motor first, as page 6 of the booklet shows, then print plate 8.
- Please do not scale anything.

## Colours

White, blue-grey (slate), orange, black. The three small round lenses must be **white or natural**, because the light shines through them. If a colour is missing, any matte colour works.
