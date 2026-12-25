"""Checks for the quantum folder.  Run:  python test_quantum.py  (or: pytest)"""

import contextlib
import importlib.util
import io
import itertools
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from unittest.mock import MagicMock, patch

from qiskit_ibm_runtime.exceptions import IBMRuntimeError, RuntimeJobFailureError
from qiskit_ibm_runtime.fake_provider import FakeOslo

import run_ibm
import simulate
from circuits import GHZ_SETTINGS, PAIR_SETTINGS, all_jobs, collect, disagree, ghz_wins
from make_header import HEADER, make_header, newest_real

HERE = Path(__file__).parent
BUILD = HERE.parent / "build"  # git-ignored
SIMULATED = json.loads((HERE / "data" / "simulated.json").read_text(encoding="utf-8"))


def average_wins(data):
    return sum(ghz_wins(data, s) for s in GHZ_SETTINGS) / 4


def test_simulated_mind_meld():
    rate = average_wins(SIMULATED)
    print(f"  simulated Mind-Meld win rate {rate:.4f}")
    assert SIMULATED["is_real"] is False
    assert 0.90 < rate < 0.99


def test_simulated_spy_check():
    for group, low, high in [("pair", 0, 0.06), ("pair_spy", 0.20, 0.30)]:
        for setting in PAIR_SETTINGS:
            share = disagree(SIMULATED, group, setting)
            print(f"  {group:8} {setting}: Ally and Bo differ {share:.4f}")
            if setting in ("ZZ", "XX"):
                assert low <= share < high
            else:  # different bases: a coin flip
                assert 0.45 < share < 0.55


def test_without_noise():
    data = collect(simulate.run(noisy=False))
    print(
        f"  noise-free Mind-Meld win rate {average_wins(data):.4f}, "
        f"ZZ differ {disagree(data, 'pair', 'ZZ')}, XX differ {disagree(data, 'pair', 'XX')}"
    )
    assert average_wins(data) == 1.0
    assert disagree(data, "pair", "ZZ") == disagree(data, "pair", "XX") == 0
    for setting in ("ZZ", "XX"):
        assert 0.20 < disagree(data, "pair_spy", setting) < 0.30

    # Is every answer stored under the right bot? Parity cannot tell, but Eve's
    # note can: it always equals the answer of a bot that used her basis.
    for setting in PAIR_SETTINGS:
        shots = [int(s) for s in data["pair_spy"][setting]]
        for eve_basis, part in [("Z", shots[0::2]), ("X", shots[1::2])]:
            for bot in (0, 1):
                same = sum((s >> 2 & 1) == (s >> bot & 1) for s in part) / len(part)
                assert same == 1 if setting[bot] == eve_basis else 0.4 < same < 0.6


def test_translated_circuits_measure_the_right_qubits():
    """On a chip, each answer must come from the qubit on that bot's birth card."""
    chip = FakeOslo()
    chain = run_ibm.pick_chain(chip)
    for (_, setting, _), circuit in zip(all_jobs(), run_ibm.translate(chip, chain), strict=True):
        measured = {}
        for step in circuit.data:
            if step.operation.name == "measure":
                register, bit = circuit.find_bit(step.clbits[0]).registers[0]
                measured[register.name, bit] = circuit.find_bit(step.qubits[0]).index
        eve_note = measured.pop(("eve", 0), chain[1])  # she measures Bo's half
        assert eve_note == chain[1]
        assert measured == {("bots", i): chain[i] for i in range(len(setting))}
    print(f"  Ally, Bo, Eve measured on qubits {chain}")


def test_sending_a_job():
    """run_ibm.py with a stand-in for IBM. Nothing leaves this computer."""
    job = MagicMock()
    job.job_id.return_value = "test-job"
    job.creation_date = datetime(2026, 1, 31)
    job.metrics.return_value = {"usage": {"quantum_seconds": 11}}
    ibm = MagicMock()
    ibm.least_busy.return_value = FakeOslo()
    ibm.job.return_value = job
    ibm.active_instance.return_value = "crn-1"
    ibm.usage.return_value = {"usage_remaining_seconds": 600}
    sampler = MagicMock()
    sampler.return_value.run.return_value = job

    with tempfile.TemporaryDirectory() as folder:
        folder = Path(folder)
        waiting = folder / "waiting.json"

        def run(*options, typed="yes", plan="open"):
            """Returns everything run_ibm.py said."""
            ibm.instances.return_value = [{"crn": "crn-1", "plan": plan}]
            said = io.StringIO()
            with (
                patch.multiple(
                    run_ibm,
                    DATA=folder,
                    BUILD=folder,
                    WAITING=waiting,
                    QiskitRuntimeService=lambda: ibm,
                    SamplerV2=sampler,
                ),
                patch("builtins.input", return_value=typed),
                patch.object(sys, "argv", ["run_ibm.py", *options]),
                contextlib.redirect_stdout(said),
            ):
                try:
                    run_ibm.main()
                except SystemExit as stop:
                    print(stop)
            return said.getvalue()

        # Anything but yes sends nothing. A plan that is not free gives a warning.
        assert "COST MONEY" not in run(typed="no")
        assert "COST MONEY" in run(typed="", plan="pay-as-you-go")
        assert not sampler.return_value.run.called and not waiting.exists()

        # Ctrl+C while waiting: the job can be collected later, not sent twice.
        job.result.side_effect = KeyboardInterrupt
        assert "--collect" in run().splitlines()[-1]
        assert "already waiting" in run()
        assert sampler.return_value.run.call_count == 1
        assert sampler.return_value.options.max_execution_time == 60

        # The internet drops while waiting: the job is not lost either.
        job.result.side_effect = IBMRuntimeError("no connection")
        assert "--collect" in run("--collect").splitlines()[-1] and waiting.exists()

        # A job that failed at IBM must not block the next one.
        job.result.side_effect = RuntimeJobFailureError("chip went offline")
        assert "chip went offline" in run("--collect")
        assert not waiting.exists() and not list(folder.glob("real_*"))

        # And a job that works is saved as REAL, with its chip and job id.
        job.result.side_effect = None
        job.result.return_value = simulate.run(noisy=False)
        assert "Saved real_2026-01-31.json" in run()
        saved = json.loads((folder / "real_2026-01-31.json").read_text(encoding="utf-8"))
        assert saved["is_real"] is True and saved["job"] == "test-job"
        assert "#define QM_IS_REAL 1\n" in make_header(saved, "real_2026-01-31.json")
        assert not waiting.exists()


def test_newest_real_file():
    """By the date in the name. File times are all the same after a git clone."""
    names = [
        "real_2026-02-01.json",
        "real_2026-01-31_10.json",
        "real_2026-01-31_2.json",
        "real_2026-01-31.json",
    ]  # newest first
    with tempfile.TemporaryDirectory() as folder:
        assert newest_real(Path(folder)) is None
        for age, name in reversed(list(enumerate(names))):
            (Path(folder) / name).touch()
            os.utime(Path(folder) / name, (1e9 + age, 1e9 + age))  # misleading times
            assert newest_real(Path(folder)).name == name


def test_no_plan_beats_75_percent():
    """Try every plan. A plan fixes each player's answer to X and to Y, so
    there are 2^6 = 64. Rolling dice to choose a plan only averages these."""
    best = 0
    for plan in itertools.product([0, 1], repeat=6):
        answer = [dict(X=plan[0], Y=plan[1]), dict(X=plan[2], Y=plan[3]), dict(X=plan[4], Y=plan[5])]
        wins = sum((answer[0][q[0]] ^ answer[1][q[1]] ^ answer[2][q[2]]) == (q != "XXX") for q in GHZ_SETTINGS)
        best = max(best, wins / 4)
    print(f"  best of all 64 plans wins {best:.2f}")
    assert best == 0.75


def test_header_is_up_to_date():
    """The header on disk is exactly what make_header.py makes from its file."""
    text = HEADER.read_text(encoding="utf-8")
    file = re.search(r"from (\S+\.json)", text)[1]
    data = json.loads((HERE / "data" / file).read_text(encoding="utf-8"))
    assert text == make_header(data, file)
    assert f"#define QM_IS_REAL {int(data['is_real'])}\n" in text


def test_header_round_trip():
    """Compile the header with a C++ compiler, read every shot back through
    qmGhz and qmPair, and compare with the results file."""
    if shutil.which("g++"):
        compiler = ["g++"]
    elif importlib.util.find_spec("ziglang"):
        compiler = [sys.executable, "-m", "ziglang", "c++"]
    else:
        print("  SKIPPED: no C++ compiler (pip install ziglang gives you one)")
        return
    BUILD.mkdir(exist_ok=True)
    (BUILD / "round_trip.h").write_text(make_header(SIMULATED, "simulated.json"), encoding="utf-8")
    (BUILD / "round_trip.cpp").write_text(
        """
        #include "round_trip.h"
        #include <stdio.h>
        int main() {
          for (int s = 0; s < 4; s++) { for (int i = 0; i < QM_SHOTS; i++) putchar('0' + qmGhz(s, i)); puts(""); }
          for (int spy = 0; spy < 2; spy++) for (int a = 0; a < 2; a++) for (int b = 0; b < 2; b++) {
            for (int i = 0; i < QM_SHOTS; i++) putchar('0' + qmPair(spy, a, b, i)); puts(""); }
          printf("%d %s %s\\n", QM_IS_REAL, QM_CARDS[1].chip, qmGhz(2, QM_SHOTS + 5) == qmGhz(2, 5) ? "wraps" : "BAD");
        }""",
        encoding="utf-8",
    )
    exe = BUILD / "round_trip.exe"
    subprocess.run(
        [*compiler, "-Wall", "-Wextra", "-Werror", "-o", str(exe), str(BUILD / "round_trip.cpp")], check=True
    )
    got = subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout.split("\n")

    want = [SIMULATED["ghz"][s] for s in GHZ_SETTINGS]
    want += [
        "".join(str(int(d) & 3) for d in SIMULATED[g][s])  # the bots do not store Eve's note
        for g in ("pair", "pair_spy")
        for s in PAIR_SETTINGS
    ]
    assert got[:12] == want
    assert got[12] == "0 SIMULATED wraps"
    print(f"  {sum(map(len, want))} shots read back from C++, all equal")


if __name__ == "__main__":
    for name, test in list(globals().items()):
        if name.startswith("test_"):
            print(name)
            test()
    print("All tests passed.")
