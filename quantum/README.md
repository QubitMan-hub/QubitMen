# quantum: where the bots' answers come from

The bots do not contain qubits. They replay measurement results that were made
earlier and stored in `firmware/qubitmen/quantum_data.h`. This folder makes
that file.

**The results that come with this project are SIMULATED.** They come from a small noise
model on a normal computer. You can replace them with real ones, measured on an
IBM quantum chip, with the steps below.

## What is real and what is not

| Part | As supplied (simulated) | After you refuel |
|---|---|---|
| Answers in both games | made by `simulate.py` | measured on a quantum chip, one stored shot per round |
| Birth cards (T1, T2, readout error) | numbers we invented, in a realistic range | the chip's own latest check-up numbers |
| Chip name and job id | "SIMULATED" | real |

Some things are not real even with real results:

- **It is a replay.** The three qubits were entangled inside one chip, on the
  day of the job. The bots are not entangled with each other.
- **The bots tell each other the questions.** They need all three questions to
  look up the right stored round. In a strict experiment the players could not
  talk. So the bots show what the chip did; they do not prove it again.
- **Spy Check is a demo, not security.** Eve's "listening" is a measurement in
  the middle of the circuit. When she sits between the others, the bots switch
  to the results from those circuits. She does not choose her basis live: half
  of the stored results were made with her measuring in Z, the other half in X.

## Refuel with real results

You need your own free IBM Quantum account. A refuel should take about 11
seconds of quantum time. The free Open plan gives up to 10 minutes in every 28
days ([IBM's plans page](https://quantum.cloud.ibm.com/docs/en/guides/plans-overview),
read in December 2026). Plans change, so check the page. IBM
may ask for a payment card when you sign up. It says that you pay nothing unless you
create a Pay-As-You-Go instance and send jobs with it
([IBM's questions and answers](https://quantum.cloud.ibm.com/docs/en/guides/faq)). So
create only an **Open** instance.

You need Python 3.11 or newer (we tested 3.14). Open a terminal in this
`quantum` folder and run all commands there.

**1. Install the tools**

    pip install -r requirements.txt

**2. Practise first (no account, nothing is sent)**

    python run_ibm.py --rehearse

This does the same steps on a stored copy of an old chip. It should end with a
short score report that starts with `SIMULATED`.

**3. Get your key**

1. Make an account at <https://quantum.cloud.ibm.com>.
2. Choose the **us-east** region and create an instance with the **Open** plan
   ([IBM's guide](https://quantum.cloud.ibm.com/docs/en/guides/instances)).
3. Create an API key on the dashboard and copy it.

**4. Save the key on your computer, once**

Start `python` and paste these lines. It asks for the key without showing it.
When it is done, type `exit()` to leave Python.

    from getpass import getpass
    from qiskit_ibm_runtime import QiskitRuntimeService
    QiskitRuntimeService.save_account(token=getpass("API key: "), plans_preference=["open"], set_as_default=True, overwrite=True)

`plans_preference=["open"]` means only free Open plan instances are used. IBM's
tool keeps the key in your home folder, not in this project. **Never put the key
in a file here: this project is public.** You can also use the environment
variables `QISKIT_IBM_TOKEN` and `QISKIT_IBM_INSTANCE`. If they are set, they are
used instead of the saved account, and the "only free plans" setting does not
count. The script warns you if the plan is not the free one.

**5. Send the job**

    python run_ibm.py

It picks a chip and three good qubits, and shows the plan, the estimated time
and the time you have left. Nothing is sent until you type `yes`. IBM is told to
stop the job if it uses more than 60 seconds.

The queue can take minutes or hours. You can press Ctrl+C and come back later:

    python run_ibm.py --collect

The results are saved as `data/real_<date>.json`. If IBM could not finish the
job, the script says why, and you can send a new one.

**6. Give the results to the bots**

    python make_header.py
    python test_quantum.py

`make_header.py` uses the newest real file (by the date in its name). The very
first test run can take a few minutes, because it sets up a C++ compiler. Then
upload the firmware to all three bots again. They must all have the same results. You
can do this without opening the bots: see *Update mode* in
[firmware/README.md](../firmware/README.md).

**What to expect:** good chips win about 93 to 97 percent of Mind-Meld rounds.
Yours may do worse on a bad day. If it does, keep it: that is the honest result.

## The files

| File | What it does |
|---|---|
| `circuits.py` | the circuits for both games, the results file, the scores |
| `simulate.py` | makes `data/simulated.json` with a small noise model |
| `run_ibm.py` | fetches real results from IBM Quantum |
| `make_header.py` | packs one results file into the bots' firmware |
| `test_quantum.py` | checks everything above |

In a results file, each setting is a row of 2048 digits, one per shot. Add up
Ally = 1, Bo = 2, Eve = 4 for each bot that answered 1. So `5` means Ally and
Eve answered 1 and Bo answered 0.

## The simulated numbers

- chance that a gate scrambles its qubits: 0.03% for one qubit, 0.5% for two
  (as "gate error", the way IBM counts it: 0.015% and 0.375%)
- readout error: Ally 0.8%, Bo 1.5%, Eve 2.5%
- T1 and T2 as on the birth cards. They only act during two-qubit gates, so the
  model is a little kinder than a real chip.

With these, the stored set wins 94.5% of Mind-Meld rounds. Without a spy, Ally
and Bo differ in 2.5 to 2.8% of the rounds with matching bases. With the spy it
is 26 to 28%: about 25% from Eve, the rest from noise.

## Published data

We looked briefly for a published set of real shot-by-shot GHZ or Bell results
that we could include. We did not find one where we could check both the licence
and the contents, so none is included.
