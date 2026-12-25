# Hardware

| Folder or file | What it is | You need it to |
|---|---|---|
| [`plates`](plates) | parts packed for printing, one file per colour | print the bots. Start with [the printing guide](../docs/PRINTING.md) |
| [`stl`](stl) | every part on its own, turned the right way up for printing | print one part again |
| [`step`](step) | the three complete bots | open the design in any CAD program |
| [`brain_board`](brain_board) | the circuit board, with the file for the factory | order the board |
| [`BOM.csv`](BOM.csv) | the [parts list](../docs/BOM.md) as a table | open it in a spreadsheet |
| [`cad`](cad) | the source of the 3D design, and the programs that check and pack it | change the design: see [CONTRIBUTING.md](../CONTRIBUTING.md) |
| `make_bom.py` | writes the parts list | change a price or a part |
| `print_profile.ini`, `slice_plates.sh` | the settings and the script of our test slicing in PrusaSlicer | check that every plate still slices |

All sizes are in millimetres.
