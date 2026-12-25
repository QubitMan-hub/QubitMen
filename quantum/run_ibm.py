"""Fetch REAL results from an IBM quantum chip, using your own free account.

    python run_ibm.py             show the plan, ask, then send the job and wait
    python run_ibm.py --collect   fetch a job you sent earlier
    python run_ibm.py --rehearse  try all of this on your own computer first:
                                  no account, no cost, and the results are
                                  SIMULATED (saved in build/, not in data/)

Your key is never written into this project. It is read from the account you
saved once with QiskitRuntimeService.save_account(), or from the environment
variables QISKIT_IBM_TOKEN and QISKIT_IBM_INSTANCE. See README.md.

IBM pages this was written from (read in December 2026, runtime 0.53):
  free plan, 10 minutes per 28 days: quantum.cloud.ibm.com/docs/en/guides/plans-overview
  saving your account:   quantum.cloud.ibm.com/docs/en/guides/save-credentials
  opening the account:   quantum.cloud.ibm.com/docs/en/guides/initialize-account
  time estimate:         quantum.cloud.ibm.com/docs/en/guides/estimate-job-run-time
  time limit on a job:   quantum.cloud.ibm.com/docs/en/guides/max-execution-time
  job mode (the free plan has no sessions):
                         quantum.cloud.ibm.com/docs/ibm-quantum-compute/execution-modes
"""

import argparse
import json
from datetime import date
from pathlib import Path

from qiskit.transpiler import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2
from qiskit_ibm_runtime.exceptions import (
    IBMError,
    RuntimeInvalidStateError,
    RuntimeJobFailureError,
    RuntimeJobMaxTimeoutError,
)

from circuits import ALLY, BATCH, BO, EVE, NAMES, all_jobs, print_report, save

DATA = Path(__file__).parent / "data"
BUILD = Path(__file__).parent.parent / "build"  # git-ignored
WAITING = BUILD / "ibm_job_waiting.json"  # lets --collect find the job
TIME_LIMIT_S = 60  # IBM stops the job after this


def pick_chain(backend):
    """Find three neighbouring qubits with the smallest total error.

    Returns [Ally's qubit, Bo's, Eve's]. Bo is in the middle. Of the two ends,
    Ally gets the one with the longer T1, because she is the wide-awake one.
    """
    target = backend.target
    info = target.qubit_properties
    gate = next(g for g in ("cz", "ecr", "cx") if g in target.operation_names)

    # Error of each working link, and each qubit's working neighbours.
    link, neighbours = {}, {}
    for (a, b), props in target[gate].items():
        if props and props.error is not None and props.error < 0.5:
            link[a, b] = link[b, a] = props.error
            neighbours.setdefault(a, set()).add(b)
            neighbours.setdefault(b, set()).add(a)

    def readout(q):
        return target["measure"][(q,)].error

    def usable(q):
        return info[q].t1 and info[q].t2 and readout(q) is not None

    chains = [
        (link[a, mid] + link[mid, b] + readout(a) + readout(mid) + readout(b), a, mid, b)
        for mid in neighbours
        for a in neighbours[mid]
        for b in neighbours[mid]
        if a < b and usable(a) and usable(mid) and usable(b)
    ]
    _, a, mid, b = min(chains)
    ally, eve = (a, b) if info[a].t1 >= info[b].t1 else (b, a)
    return [ally, mid, eve]


def birth_cards(backend, chain):
    """The chip's own latest check-up numbers for our three qubits."""
    cards = []
    for name, q in zip(NAMES, chain):
        props = backend.target.qubit_properties[q]
        cards.append(
            {
                "bot": name,
                "chip": backend.name,
                "qubit": q,
                "t1_us": round(props.t1 * 1e6, 1),
                "t2_us": round(props.t2 * 1e6, 1),
                "readout_error": round(backend.target["measure"][(q,)].error, 5),
            }
        )
    return cards


def translate(backend, chain):
    """Rewrite the circuits in the chip's own gates, on exactly our qubits."""
    ready = []
    for _, _, circuit in all_jobs():
        layout = [chain[ALLY], chain[BO], chain[EVE]][: circuit.num_qubits]
        manager = generate_preset_pass_manager(optimization_level=1, backend=backend, initial_layout=layout)
        ready.append(manager.run(circuit))
    return ready


def free_file(folder, stem):
    """real_2026-01-31.json, then real_2026-01-31_2.json: never overwrite."""
    path, n = folder / f"{stem}.json", 2
    while path.exists():
        path, n = folder / f"{stem}_{n}.json", n + 1
    return path


def fetch_and_save(job, cards):
    try:
        result = job.result()  # waits; the queue can take minutes or hours
    except KeyboardInterrupt:
        raise SystemExit(
            "\nStopped waiting. The job is still at IBM. Fetch it later with:\n" "python run_ibm.py --collect"
        )
    except (RuntimeJobFailureError, RuntimeJobMaxTimeoutError, RuntimeInvalidStateError) as why:
        WAITING.unlink(missing_ok=True)  # it will never finish, so do not wait for it
        raise SystemExit(
            f"IBM did not finish this job: {why}\nNothing was saved. " "To try again with a new job: python run_ibm.py"
        )
    except IBMError as why:  # the internet or IBM's website, not the job
        raise SystemExit(
            f"Lost contact with IBM: {why}\nThe job is still there. Fetch it later with:\npython run_ibm.py --collect"
        )
    made = job.creation_date.date().isoformat()
    DATA.mkdir(exist_ok=True)
    path = free_file(DATA, f"real_{made}")
    data = save(path, result, cards, is_real=True, backend=cards[0]["chip"], job=job.job_id(), date=made)
    WAITING.unlink(missing_ok=True)
    print_report(data)
    print(f"Saved {path.name}. Next: python make_header.py")
    print("Quantum seconds used:", job.metrics().get("usage", {}).get("quantum_seconds"))


def rehearse():
    """The same steps on a stored copy of a chip. Results are SIMULATED."""
    from qiskit_ibm_runtime.fake_provider import FakeOslo

    backend = FakeOslo()  # small and old, so quick to imitate and rather noisy
    chain = pick_chain(backend)
    cards = birth_cards(backend, chain)
    for card in cards:
        card["chip"] = "SIMULATED " + card["chip"]
    print("Rehearsal on this computer, nothing is sent. Qubits:", chain)
    result = SamplerV2(mode=backend).run(translate(backend, chain), shots=BATCH).result()
    BUILD.mkdir(exist_ok=True)
    data = save(
        BUILD / "rehearsal.json",
        result,
        cards,
        is_real=False,
        backend="simulated copy of ibm_oslo",
        job="none (rehearsal)",
        date=date.today().isoformat(),
    )
    print_report(data)


def main():
    parser = argparse.ArgumentParser(description="Fetch real results from IBM Quantum.")
    parser.add_argument("--backend", help="chip name, for example ibm_fez (default: least busy)")
    parser.add_argument("--collect", action="store_true", help="fetch the job you sent earlier")
    parser.add_argument("--rehearse", action="store_true", help="practise locally, no account")
    args = parser.parse_args()

    if args.rehearse:
        return rehearse()

    # Looks at the environment variables first, then at your saved account.
    service = QiskitRuntimeService()

    if args.collect:
        if not WAITING.exists():
            raise SystemExit("No job is waiting to be collected.")
        waiting = json.loads(WAITING.read_text())
        return fetch_and_save(service.job(waiting["job"]), waiting["cards"])
    if WAITING.exists():
        raise SystemExit(
            "A job is already waiting. Fetch it with: python run_ibm.py --collect\n"
            f"(If you no longer want it, delete build/{WAITING.name})"
        )

    backend = (
        service.backend(args.backend)
        if args.backend
        else service.least_busy(operational=True, simulator=False, min_num_qubits=3)
    )
    chain = pick_chain(backend)
    cards = birth_cards(backend, chain)
    circuits = translate(backend, chain)

    # IBM's rule of thumb: 2 s to load a job + 0.00035 s for each shot.
    shots = len(circuits) * BATCH
    estimate = 2 + 0.00035 * shots
    active = service.active_instance()
    plan = next((i["plan"] for i in service.instances() if i["crn"] == active), "unknown")

    print(f"\nChip: {backend.name}, plan: {plan}")
    for card in cards:
        print(
            "  {bot}: qubit {qubit}, T1 {t1_us} us, T2 {t2_us} us, " "readout error {readout_error:.2%}".format(**card)
        )
    print(f"Job: {len(circuits)} circuits x {BATCH} shots = {shots} shots")
    print(f"Estimated quantum time: about {estimate:.0f} s. IBM stops it at {TIME_LIMIT_S} s.")
    print("Quantum time you have left (s):", service.usage().get("usage_remaining_seconds", "unknown"))
    if plan != "open":
        print("WARNING: this is not the free Open plan. This job may COST MONEY.")
    if input('\nType "yes" to send it: ').strip().lower() != "yes":
        raise SystemExit("Nothing was sent.")

    sampler = SamplerV2(mode=backend)  # a chip as the mode = plain job mode
    sampler.options.max_execution_time = TIME_LIMIT_S
    job = sampler.run(circuits, shots=BATCH)
    BUILD.mkdir(exist_ok=True)
    WAITING.write_text(json.dumps({"job": job.job_id(), "cards": cards}, indent=1))
    print(
        f"Sent. Job id {job.job_id()}. Waiting; it is safe to press Ctrl+C and\n"
        "fetch the results later with: python run_ibm.py --collect"
    )
    fetch_and_save(job, cards)


if __name__ == "__main__":
    main()
