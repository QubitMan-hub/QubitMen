"""The quantum circuits for both games, and the results file they are saved in.

simulate.py and run_ibm.py both use this file, so the pretend run and the real
run do exactly the same thing. Only the machine behind them is different.

One shot = one number from 0 to 7:
    bit 0 = Ally's answer, bit 1 = Bo's answer, bit 2 = Eve's answer.
"""

import json

import numpy as np
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister

ALLY, BO, EVE = 0, 1, 2
NAMES = ["Ally", "Bo", "Eve"]

# The order here is the order in the bots' firmware. Do not change it.
GHZ_SETTINGS = ["XXX", "XYY", "YXY", "YYX"]  # questions for Ally, Bo, Eve
PAIR_SETTINGS = ["ZZ", "ZX", "XZ", "XX"]     # bases for Ally, Bo

SHOTS = 2048         # stored shots for each setting
BATCH = SHOTS // 2   # every setting is run as two batches (see all_jobs)


def turn_to(circuit, qubit, basis):
    """Chips can only measure Z, so rotate X or Y onto Z first."""
    if basis == "Y":
        circuit.sdg(qubit)
    if basis in "XY":
        circuit.h(qubit)


def ghz_circuit(questions):
    """Mind-Meld: tie three qubits together, then ask each one X or Y."""
    circuit = QuantumCircuit(QuantumRegister(3, "q"), ClassicalRegister(3, "bots"))
    circuit.h(BO)  # Bo is in the middle, so only neighbours need to interact
    circuit.cx(BO, ALLY)
    circuit.cx(BO, EVE)
    circuit.barrier()
    for qubit, question in enumerate(questions):
        turn_to(circuit, qubit, question)
    circuit.measure([ALLY, BO, EVE], [ALLY, BO, EVE])
    return circuit


def pair_circuit(bases, spy_basis=None):
    """Spy Check: an entangled pair (Phi+), one half for Ally and one for Bo.

    With spy_basis "Z" or "X", Eve measures Bo's half on its way to him.
    """
    circuit = QuantumCircuit(QuantumRegister(2, "q"), ClassicalRegister(2, "bots"))
    circuit.h(ALLY)
    circuit.cx(ALLY, BO)
    circuit.barrier()
    if spy_basis:
        note = ClassicalRegister(1, "eve")
        circuit.add_register(note)
        turn_to(circuit, BO, spy_basis)
        circuit.measure(BO, note[0])     # the measurement in the middle
        turn_to(circuit, BO, spy_basis)  # H undoes H: send on what she saw
        circuit.barrier()
    turn_to(circuit, ALLY, bases[0])
    turn_to(circuit, BO, bases[1])
    circuit.measure([ALLY, BO], [ALLY, BO])
    return circuit


def all_jobs():
    """Everything to run, as (group, setting, circuit). BATCH shots each.

    Each setting appears twice. For the spy, Eve uses Z in the first batch and
    X in the second. (IBM wants the same number of shots for every circuit in
    a job, so the other settings are simply run twice.)
    """
    jobs = []
    for setting in GHZ_SETTINGS:
        jobs += [("ghz", setting, ghz_circuit(setting))] * 2
    for setting in PAIR_SETTINGS:
        jobs += [("pair", setting, pair_circuit(setting))] * 2
    for setting in PAIR_SETTINGS:
        for spy_basis in "ZX":
            jobs.append(("pair_spy", setting, pair_circuit(setting, spy_basis)))
    return jobs


def collect(result):
    """Turn a Sampler result into {group: {setting: "0370..."}}, a digit per shot.

    The two batches are woven together, so in "pair_spy" the even shots are
    from Eve looking in Z and the odd shots from Eve looking in X.
    """
    batches = {}
    for (group, setting, _), one in zip(all_jobs(), result, strict=True):
        shots = one.data["bots"].array[:, -1].copy()
        if group == "pair_spy":
            shots |= one.data["eve"].array[:, -1] << 2
        batches.setdefault(group, {}).setdefault(setting, []).append(shots)
    return {
        group: {setting: "".join(map(str, np.column_stack(two).ravel()))
                for setting, two in settings.items()}
        for group, settings in batches.items()
    }


def save(path, result, cards, *, is_real, backend, job, date, **extra):
    """Write one results file. "is_real" is True only for a real quantum chip."""
    data = {
        "is_real": is_real,
        "source": "REAL" if is_real else "SIMULATED",
        "backend": backend,
        "job": job,
        "date": date,
        "shots": SHOTS,
        "cards": cards,
        **extra,
        **collect(result),
    }
    path.write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8")
    return data


# --- Scores -----------------------------------------------------------------

def ghz_wins(data, setting):
    """Share of rounds won: parity 0 for XXX, parity 1 for the other three."""
    want = 0 if setting == "XXX" else 1
    shots = data["ghz"][setting]
    return sum(int(s).bit_count() % 2 == want for s in shots) / len(shots)


def disagree(data, group, setting):
    """Share of shots where Ally and Bo gave different answers."""
    shots = data[group][setting]
    return sum((int(s) & 1) != (int(s) >> 1 & 1) for s in shots) / len(shots)


def print_report(data):
    print(f"{data['source']} | {data['backend']} | job {data['job']} | {data['date']}")
    wins = [ghz_wins(data, s) for s in GHZ_SETTINGS]
    print("Mind-Meld rounds won:",
          ", ".join(f"{s} {w:.1%}" for s, w in zip(GHZ_SETTINGS, wins)),
          f"| average {sum(wins) / 4:.1%} (best shared plan: 75%)")
    for group, label in [("pair", "Spy Check, no spy:  "), ("pair_spy", "Spy Check, with spy:")]:
        print(label, "Ally and Bo differ",
              ", ".join(f"{s} {disagree(data, group, s):.1%}" for s in PAIR_SETTINGS))
