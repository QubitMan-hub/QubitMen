# QubitMen

Three small desk robots that play games with stored results from a quantum computer.

![Ally, Bo and Eve](images/group.png)

| | Looks | Character | Size (W x H x D) |
|---|---|---|---|
| **Ally** | tall, white | wide awake, answers first | 64 x 107 x 54 mm |
| **Bo** | wide, blue-grey | half asleep, answers when ready | 98 x 73 x 58 mm |
| **Eve** | small, orange | always listening | 56 x 62 x 54 mm |

## What they do

- **Mind-Meld (all three).** Each bot gets a secret question and must answer without talking to the others. People who only agree a plan beforehand win at most 75% of rounds on average. The bots, using quantum results, win about 95% in our simulation. You play first, then they do.
- **Spy Check (Ally and Bo).** They compare matching answers. Put Eve between them and about a quarter of the answers stop matching, so they know someone was listening.
- **Birth card.** Each bot belongs to one qubit on one chip. That qubit's measured numbers decide how sleepy or fib-prone the bot is.

## What is real, and what is not

- There are **no qubits inside** the bots. They replay stored measurement results, using each one once.
- The results in this repository today are **SIMULATED**, and the bots say so. You can replace them with real ones from a free IBM Quantum account: see [quantum/README.md](quantum/README.md).
- Spy Check is a demonstration, not real security.

## Status

| Part | State |
|---|---|
| 3D files | Designed; checked on the computer for fit, assembly order and slicing, then reviewed twice. **Not printed yet.** |
| Electronics | Planned from datasheets. **Not built yet.** |
| Bot software | Game rules tested on a computer; the first build for the real board worked. **Not run on a real bot yet.** |
| Quantum tools | Tested with simulated results. **Not run on a real quantum computer yet.** |

Please print the fit test and build one bot before making all three.

## Where things are

| Folder | What is in it |
|---|---|
| [docs/PRINTING.md](docs/PRINTING.md) | Send this to whoever prints the parts |
| [docs/BUILD.md](docs/BUILD.md) | Step-by-step build |
| [docs/WIRING.md](docs/WIRING.md) | One wiring plan for all three |
| [docs/BOM.md](docs/BOM.md) | Parts, prices and shops (India) |
| [hardware/plates](hardware/plates) | One 3MF file per print job |
| [hardware/stl](hardware/stl), [hardware/step](hardware/step) | Single parts, and CAD files you can edit in any CAD program |
| [hardware/cad](hardware/cad) | The source of every part, in Python |
| [firmware](firmware) | The software on the bots |
| [quantum](quantum) | Makes the stored results |

![Inside](images/inside.png)

## Changing the design

All sizes are at the top of `hardware/cad/qubitmen.py`.

```
python -m venv .venv
.venv/Scripts/pip install build123d trimesh manifold3d lxml networkx
.venv/Scripts/python hardware/cad/qubitmen.py
.venv/Scripts/python hardware/cad/check_fit.py ally
.venv/Scripts/python hardware/cad/make_plates.py
```

`check_fit.py` tells you if any two parts touch, if every part can really be put in, if the loaded rack still slides in, and if the body still turns on its foot.
