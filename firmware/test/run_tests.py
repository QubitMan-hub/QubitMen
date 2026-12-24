"""Builds and runs the computer tests. Needs: pip install ziglang

    python firmware/test/run_tests.py

Uses firmware/qubitmen/quantum_data.h. Give another folder that holds a
quantum_data.h as an argument to test with that one instead.
"""
import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
out = here.parent.parent / "build"
(out / "faces").mkdir(parents=True, exist_ok=True)
extra = [f"-I{sys.argv[1]}"] if len(sys.argv) > 1 else []

for name, args in (("test_all", []), ("draw_faces", [str(out / "faces")])):
    exe = out / (name + ".exe")
    subprocess.run([sys.executable, "-m", "ziglang", "c++", "-std=c++17", "-O1", "-Wall", "-Wextra",
                    "-fsanitize=undefined", *extra, str(here / (name + ".cpp")), "-o", str(exe)], check=True)
    print(name, flush=True)
    if subprocess.run([str(exe), *args]).returncode:
        sys.exit(name + " failed")
print("Pictures of the eyes are in", out / "faces")
