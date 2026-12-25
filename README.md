# QubitMen

Three small desk robots that play games with stored results from quantum circuits. You can print, solder and build them yourself.

![Ally, Bo and Eve](images/group.png)

| | Looks | Character | Size in mm |
|---|---|---|---|
| **Ally** | tall, white | wide awake, answers first | 70 x 113 x 60 |
| **Bo** | wide, blue-grey | half asleep, answers when ready | 104 x 79 x 60 |
| **Eve** | small, orange | always listening | 62 x 70 x 60 |

Sizes are width x height x depth.

> **This is a new design that nobody has built yet.** Everything was checked on a computer. If you build one, you are the first: start with one bot, and please [tell us how it went](https://github.com/QubitMan-hub/QubitMen/issues/new/choose).

## What they do

- **Mind-Meld (all three).** Each bot gets a secret question and must answer without talking to the others. People who only agree on a plan beforehand win at most 75% of rounds on average. The bots, with their stored results, win about 95% in our simulation. You play first, then they do.
- **Spy Check (Ally and Bo).** They compare answers that should match. Put Eve between them and about a quarter stop matching, so they know that someone was listening.
- **Birth card.** Each bot belongs to one qubit on one chip. The numbers of that qubit decide how sleepy the bot is, and how often it fibs.

They also have moods, react to touch and turn on their feet. Ally and Bo notice when they stand side by side.

## Build your own

| For all three | |
|---|---|
| Cost | about ₹7,240, with 12% spare ([parts list](docs/BOM.md), prices from Indian shops) |
| 3D printer | any with a 220 x 220 mm bed; 359 g of PLA, about 34 hours at ordinary speed |
| Skills | soldering through holes and onto small modules, using a multimeter |
| Circuit board | made by a factory from [one zip file](hardware/brain_board) |

**Start here: [docs/BUILD.md](docs/BUILD.md)**, the whole way from the first order to the first game.

Each bot has a picture booklet, like the ones that come with building bricks: one step at a time, with the parts for each step.

| [![Ally](images/manual_ally.png)](docs/manual/ally.pdf) | [![Bo](images/manual_bo.png)](docs/manual/bo.pdf) | [![Eve](images/manual_eve.png)](docs/manual/eve.pdf) |
|:---:|:---:|:---:|
| [Ally's booklet](docs/manual/ally.pdf) | [Bo's booklet](docs/manual/bo.pdf) | [Eve's booklet](docs/manual/eve.pdf) |

![Four pages from the booklets](images/manual_steps.png)

All three have the same back with the same electronics, and you buy only one size of screw:

<img src="images/inside.png" alt="The back of Eve with the battery, boards, motor and speaker" width="520">

## What is real, and what is not

- There are **no qubits inside** the bots. They replay stored measurement results, and use each one once.
- The results in this project today are **SIMULATED**, and the bots say so. You can replace them with real ones from a free IBM Quantum account: [quantum/README.md](quantum/README.md).
- Spy Check is a demonstration, not real security.

## How far it is tested

| Part | Checked | Not done yet |
|---|---|---|
| 3D parts | fit, room for wires, order of assembly, slicing; all on a computer | printing |
| Circuit board | the factory files, against a list of connections written by hand | making one |
| Booklets | drawn from the 3D files; the wires in the face compared with their cut lengths | building a bot with them |
| Bot program | game rules and a pretend board on a computer; compiles for the ESP32-C3 | running on a real bot |
| Quantum tools | with simulated results | running on a real quantum computer |

## What is in here

| Folder | Contents |
|---|---|
| [docs](docs) | [build guide](docs/BUILD.md), [parts list](docs/BOM.md), [printing](docs/PRINTING.md), [wiring](docs/WIRING.md), [booklets](docs/manual) |
| [hardware](hardware) | [files ready to print](hardware/plates), [single parts](hardware/stl), [STEP files](hardware/step) for any CAD program, [their source](hardware/cad), [circuit board](hardware/brain_board) |
| [firmware](firmware) | the program on the bots, and its tests |
| [quantum](quantum) | the circuits, and the tools that make the stored results |

To change the design or run the tests, see [CONTRIBUTING.md](CONTRIBUTING.md).

## Licence

Everything in this project, the code, the 3D files, the circuit board and the guides, is under the [MIT licence](LICENSE). You may use, change, share and sell it, as long as you keep the copyright line and the licence text with it.
