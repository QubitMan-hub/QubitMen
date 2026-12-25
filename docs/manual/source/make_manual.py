"""Makes the three booklets: docs/manual/ally.pdf, bo.pdf, eve.pdf.

First run hardware/cad/qubitmen.py: the pictures are drawn from the parts it writes to build/asm.
All three (a few minutes):  python docs/manual/source/make_manual.py
Only one:                   python docs/manual/source/make_manual.py eve
"""

import pathlib, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
bots = sys.argv[1:] or ["ally", "bo", "eve"]
if not list((HERE.parents[2] / "build/asm").glob("*.stl")):
    sys.exit("No parts in build/asm yet. Run this first: python hardware/cad/qubitmen.py")
jobs = [subprocess.Popen([sys.executable, str(HERE / "front.py"), b, str(HERE.parent / f"{b}.pdf")]) for b in bots]
sys.exit(max([j.wait() for j in jobs]))
