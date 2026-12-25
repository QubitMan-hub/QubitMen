"""Make SIMULATED results, so the bots work before you have real ones.

Nothing here touches a quantum computer. It is a small noise model with the
numbers below. They are invented, but they are in the range of the Heron chip
snapshot (FakeFez) that ships with qiskit-ibm-runtime: typical T1 about 145 us,
T2 about 88 us, readout error about 0.8%, two-qubit error about 0.4%.

Run:  python simulate.py
"""

from datetime import date
from pathlib import Path

from qiskit_aer.noise import NoiseModel, ReadoutError, depolarizing_error, thermal_relaxation_error
from qiskit_aer.primitives import SamplerV2

from circuits import BATCH, all_jobs, print_report, save

OUT = Path(__file__).parent / "data" / "simulated.json"

# The chance that a gate scrambles its qubits completely ("depolarizing"). A
# scrambled qubit can still be right by luck, so the gate error that IBM would
# print is a bit lower: 0.015% for one qubit and 0.375% for two.
ONE_QUBIT_ERROR = 0.0003
TWO_QUBIT_ERROR = 0.005
TWO_QUBIT_TIME_US = 0.084  # T1 and T2 only act during these gates here
SEED = 2026  # same seed, same answers

# Picked to suit the characters: Ally stays awake, Bo dozes off, Eve mishears.
CARDS = [
    {"bot": "Ally", "chip": "SIMULATED", "qubit": 0, "t1_us": 240.0, "t2_us": 180.0, "readout_error": 0.008},
    {"bot": "Bo", "chip": "SIMULATED", "qubit": 1, "t1_us": 85.0, "t2_us": 60.0, "readout_error": 0.015},
    {"bot": "Eve", "chip": "SIMULATED", "qubit": 2, "t1_us": 140.0, "t2_us": 70.0, "readout_error": 0.025},
]


def noise_model():
    model = NoiseModel()
    model.add_all_qubit_quantum_error(depolarizing_error(ONE_QUBIT_ERROR, 1), ["h", "sdg"])
    fade = [thermal_relaxation_error(c["t1_us"], c["t2_us"], TWO_QUBIT_TIME_US) for c in CARDS]
    for a in range(3):
        for b in range(3):
            if a != b:  # expand: the first listed qubit is a, the second is b
                error = depolarizing_error(TWO_QUBIT_ERROR, 2).compose(fade[a].expand(fade[b]))
                model.add_quantum_error(error, "cx", [a, b])
    for qubit, card in enumerate(CARDS):
        e = card["readout_error"]
        model.add_readout_error(ReadoutError([[1 - e, e], [e, 1 - e]]), [qubit])
    return model


def run(noisy=True):
    options = {"backend_options": {"max_parallel_threads": 2}}
    if noisy:
        options["backend_options"]["noise_model"] = noise_model()
    sampler = SamplerV2(seed=SEED, options=options)
    return sampler.run([c for _, _, c in all_jobs()], shots=BATCH).result()


if __name__ == "__main__":
    OUT.parent.mkdir(exist_ok=True)
    data = save(
        OUT,
        run(),
        CARDS,
        is_real=False,
        backend="simulated noise model",
        job="none (simulated)",
        date=date.today().isoformat(),
        noise={
            "one_qubit_error": ONE_QUBIT_ERROR,
            "two_qubit_error": TWO_QUBIT_ERROR,
            "two_qubit_time_us": TWO_QUBIT_TIME_US,
            "seed": SEED,
        },
    )
    print_report(data)
    print("Saved", OUT.name)
