# Helping with QubitMen

## The most useful thing: build one and tell us

Nobody has built these yet. A [build report](https://github.com/QubitMan-hub/QubitMen/issues/new/choose) helps the next builder, also if it did not work. Say which bot, which step, what you expected and what happened. A photo says a lot.

Did you find something dangerous, such as a battery that gets hot, or a way to misuse update mode? Then [tell us privately](https://github.com/QubitMan-hub/QubitMen/security/advisories/new) first (you need a GitHub account). Nobody else sees it unless we publish it.

## Set up

Python 3.14 on Windows 11 is what we use. Other systems should work, but we have not tried them.

```
git clone https://github.com/QubitMan-hub/QubitMen.git
cd QubitMen
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

On Linux and macOS, the fourth line is `source .venv/bin/activate`.

PowerShell says that running scripts is disabled? Type `Set-ExecutionPolicy -Scope Process RemoteSigned` and try the fourth line again. This changes only the window you are in.

## Change the 3D design

Most sizes are at the top of `hardware/cad/qubitmen.py`. After a change, run these in this order:

```
python hardware/cad/qubitmen.py
python hardware/cad/check_fit.py ally
python hardware/cad/check_fit.py bo
python hardware/cad/check_fit.py eve
python hardware/cad/make_plates.py
python docs/manual/source/make_manual.py
```

The first line writes the STL and STEP files, `make_plates.py` packs the parts into print files, and `make_manual.py` draws the booklets again.

`check_fit.py` tells you if two parts touch, if every part can really be put in, if the loaded rack still slides in, and if the body still turns on its foot. `make_manual.py` needs Edge, Chrome or Chromium to make the PDF files. It stops if a wire is drawn longer than the booklet tells you to cut it.

## Files that are written by a program

Change the source, not the file:

| File | Source |
|---|---|
| `docs/BOM.md`, `hardware/BOM.csv` | `hardware/make_bom.py` |
| `docs/manual/*.pdf` | `docs/manual/source` |
| `hardware/stl`, `hardware/step` | `hardware/cad/qubitmen.py` |
| `hardware/plates` | `hardware/cad/make_plates.py` |
| the board's zip, `lines.txt`, `board_drawing.json` | `hardware/brain_board/board.py` |
| `firmware/qubitmen/quantum_data.h` | `quantum/make_header.py` |

Git may show print plates and booklets as changed even if you changed nothing: they contain a random number or the time. Commit only the ones that belong to your change.

The pictures in `images` are made by hand. If your change is easy to see in one of them, please say so.

## Tests

```
pip install -r quantum/requirements.txt
python firmware/test/run_tests.py
python hardware/brain_board/check_board.py
python quantum/test_quantum.py
```

| Test | What it checks |
|---|---|
| `run_tests.py` | the game rules, and the whole program on a pretend board |
| `check_board.py` | the factory files against the list of connections |
| `test_quantum.py` | the circuits, the scores and the stored results |

The first test that needs the C++ compiler prints nothing for some minutes: the compiler prepares its own library once. After that it takes about two minutes.

Python code is formatted with `black`: `pip install black`, then `black .` (settings in `pyproject.toml`).

## Please keep

- **Honest labels.** The bots and the texts always say whether results are simulated or measured.
- **Short, plain words**, in the booklets and everywhere else.
- **No keys, passwords or personal data** in any file. This project is public.

What you send in becomes part of the project, under the same [MIT licence](LICENSE).
