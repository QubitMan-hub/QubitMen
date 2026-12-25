"""Builds and runs the computer tests. Needs: pip install ziglang

python firmware/test/run_tests.py
"""

import pathlib
import subprocess
import sys

here = pathlib.Path(__file__).resolve().parent
out = here.parent.parent / "build"
(out / "faces").mkdir(parents=True, exist_ok=True)

# The sketch asks for these libraries. On the computer they are all one pretend board.
pretend = out / "pretend"
for name in (
    "Adafruit_NeoPixel",
    "Arduino",
    "Preferences",
    "U8g2lib",
    "Update",
    "WebServer",
    "WiFi",
    "Wire",
    "driver/gpio",
    "esp_now",
    "esp_sleep",
    "esp_wifi",
):
    header = pretend / (name + ".h")
    header.parent.mkdir(parents=True, exist_ok=True)
    header.write_text(f'#include "{(here / "pretend_board.h").as_posix()}"\n')

for name, args in (("test_all", []), ("test_bot", []), ("draw_faces", [str(out / "faces")])):
    exe = out / (name + ".exe")
    subprocess.run(
        [
            sys.executable,
            "-m",
            "ziglang",
            "c++",
            "-std=c++17",
            "-O1",
            "-Wall",
            "-Wextra",
            "-fsanitize=undefined",
            f"-I{pretend}",
            str(here / (name + ".cpp")),
            "-o",
            str(exe),
        ],
        check=True,
    )
    print(name, flush=True)
    if name == "test_bot":  # one run per situation; without a number it says how many there are
        count = int(subprocess.run([str(exe)], capture_output=True, text=True, check=True).stdout)
        failed = any([subprocess.run([str(exe), str(i)]).returncode for i in range(count)])
    else:
        failed = subprocess.run([str(exe), *args]).returncode
    if failed:
        sys.exit(name + " failed")
print("Pictures of the eyes are in", out / "faces")
