# The brain board

One small circuit board that holds the brain (an ESP32-C3 SuperMini) and joins it to the battery, motor, speaker and face. All three bots use the same one. Every part on it has legs through holes; there are no tiny parts to solder.

**Nobody has made this board yet.** The factory files were checked on a computer against a list of connections written by hand.

## Order it

Upload **[brain_board_factory_files.zip](brain_board_factory_files.zip)** to any circuit board factory. Do not unpack it. Choose:

| Setting | Value |
|---|---|
| Layers | 2 |
| Size | 44 x 33 mm (the factory should read this from the file) |
| Thickness | 1.6 mm |
| Copper | 1 oz (the normal one) |
| Finish | HASL, lead-free if you can |
| Colour | any; the booklets show green |
| Quantity | 5, usually the smallest order. Three are used |
| Assembly, stencil | no |

The thinnest lines are 0.25 mm and the smallest gaps 0.2 mm, which is ordinary for any factory. Look at the preview before you pay: you should see one board with the words `USB`, `POWER`, `MOT` and `SPK` on it.

Where each part goes is in chapter 1 of the [booklets](../../docs/BUILD.md).

## The files

| File | What it is |
|---|---|
| `brain_board_factory_files.zip` | Gerber and drill files for the factory |
| `parts.py` | every part, its place and its connections. The 3D design and the booklets read this too |
| `netlist.txt` | what must be connected, written by hand |
| `board.py` | draws the board and writes the zip |
| `route.cpp`, `lines.txt` | finds the paths of the copper lines, and the paths it found |
| `check_board.py` | reads the finished zip and compares it with `netlist.txt` |
| `board_drawing.json` | the same drawing for the booklets |

## Change it

In the main folder:

```
pip install -r requirements.txt
python hardware/brain_board/board.py
python hardware/brain_board/check_board.py
```

Did you move a part or change a connection? Then `board.py` must find new paths for the copper lines: write `route` after it. This replaces `lines.txt`.

Always run `check_board.py` before you order. It checks the connections, gaps, holes and the openings in the paint. It cannot know the real parts: compare the places of their legs in `parts.py`, and the printed words, with your parts by eye.
