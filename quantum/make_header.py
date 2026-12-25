"""Pack one results file into firmware/qubitmen/quantum_data.h for the bots.

python make_header.py                          newest real_*.json,
                                               or simulated.json if there is none
python make_header.py data/simulated.json      a file you choose
"""

import json
import sys
from pathlib import Path

from circuits import GHZ_SETTINGS, NAMES, PAIR_SETTINGS

HERE = Path(__file__).parent
HEADER = HERE.parent / "firmware" / "qubitmen" / "quantum_data.h"

TEMPLATE = """\
// Made by quantum/make_header.py from {file}. Do not edit by hand.
// {honesty}
#pragma once
#include <stdint.h>
#ifdef ARDUINO
#include <Arduino.h>
#endif
#ifndef PROGMEM  // on a normal computer
#define PROGMEM
#endif
#ifndef pgm_read_byte
#define pgm_read_byte(p) (*(const uint8_t*)(p))
#endif

#define QM_IS_REAL {is_real}
#define QM_SOURCE "{source}"
#define QM_BACKEND "{backend}"
#define QM_JOB "{job}"
#define QM_DATE "{date}"
#define QM_SHOTS {shots}

// Birth cards: Ally, Bo, Eve
struct QmCard {{ const char* chip; int qubit; float t1_us; float t2_us; float readout_error; }};
static const QmCard QM_CARDS[3] = {{
{cards}
}};

// Mind-Meld, 3 bits per shot. Order: 0=XXX 1=XYY 2=YXY 3=YYX
static const uint8_t QM_GHZ[4][{ghz_bytes}] PROGMEM = {{
{ghz}
}};

// Spy Check, 2 bits per shot. [0=no spy, 1=spy][basisA*2 + basisB], Z=0 X=1
static const uint8_t QM_PAIR[2][4][{pair_bytes}] PROGMEM = {{
{pair}
}};

// Answers of one shot: bit0 Ally, bit1 Bo, bit2 Eve.
// A shot number past the end starts again at 0, which repeats old results.
inline uint8_t qmGhz(uint8_t setting, uint16_t shot) {{
  uint16_t bit = (shot % QM_SHOTS) * 3;
  const uint8_t* p = &QM_GHZ[setting & 3][bit >> 3];
  uint16_t two = pgm_read_byte(p) | (pgm_read_byte(p + 1) << 8);  // may straddle two bytes
  return (two >> (bit & 7)) & 7;
}}

// Answers of one shot: bit0 Ally, bit1 Bo.
inline uint8_t qmPair(uint8_t spy, uint8_t basisA, uint8_t basisB, uint16_t shot) {{
  shot %= QM_SHOTS;
  uint8_t four = pgm_read_byte(&QM_PAIR[spy & 1][(basisA & 1) * 2 + (basisB & 1)][shot >> 2]);
  return (four >> ((shot & 3) * 2)) & 3;
}}
"""


def pack(shots, width):
    """Pack a digit string, lowest bits first, with `width` bits per shot."""
    number = 0
    for i, shot in enumerate(shots):
        number |= (int(shot) & (1 << width) - 1) << i * width
    # One spare byte at the end, because qmGhz always reads two bytes.
    return number.to_bytes(len(shots) * width // 8 + 1, "little")


def c_array(data):
    lines = [",".join(map(str, data[i : i + 32])) for i in range(0, len(data), 32)]
    return "{\n" + ",\n".join(lines) + "}"


def make_header(data, file):
    shots = data["shots"]
    if not 0 < shots <= 21845 or shots % 8:  # 3 bits x 21845 still fits in 16 bits
        raise ValueError("shots must be a multiple of 8, and at most 21840")
    for group, settings in [("ghz", GHZ_SETTINGS), ("pair", PAIR_SETTINGS), ("pair_spy", PAIR_SETTINGS)]:
        for setting in settings:
            if len(data[group][setting]) != shots:
                raise ValueError(f"{group} {setting} does not have {shots} shots")
    if [card["bot"] for card in data["cards"]] != NAMES:
        raise ValueError("cards must be in the order Ally, Bo, Eve")

    real = data["is_real"] is True
    ghz = [pack(data["ghz"][s], 3) for s in GHZ_SETTINGS]
    pair = [[pack(data[g][s], 2) for s in PAIR_SETTINGS] for g in ("pair", "pair_spy")]
    return TEMPLATE.format(
        file=file,
        honesty=(
            "REAL results, measured on a quantum chip."
            if real
            else "SIMULATED results. These did not come from a quantum chip."
        ),
        is_real=int(real),
        source="REAL" if real else "SIMULATED",
        backend=data["backend"],
        job=data["job"],
        date=data["date"],
        shots=shots,
        cards=",\n".join(
            '  {{"{}", {}, {:.1f}f, {:.1f}f, {:.5f}f}}'.format(
                c["chip"], c["qubit"], c["t1_us"], c["t2_us"], c["readout_error"]
            )
            for c in data["cards"]
        ),
        ghz_bytes=len(ghz[0]),
        ghz=",\n".join(map(c_array, ghz)),
        pair_bytes=len(pair[0][0]),
        pair=",\n".join("{" + ",\n".join(map(c_array, spy)) + "}" for spy in pair),
    )


def newest_real(folder):
    """The newest real_<date>.json or real_<date>_<number>.json, or None.

    Goes by the name, because a git clone gives every file the same time.
    """

    def date_then_number(path):
        _, day, number = (path.stem + "_1").split("_")[:3]
        return day, int(number)

    return max(folder.glob("real_*.json"), key=date_then_number, default=None)


if __name__ == "__main__":
    if len(sys.argv) > 1:
        source = Path(sys.argv[1])
    else:
        source = newest_real(HERE / "data") or HERE / "data" / "simulated.json"
    data = json.loads(source.read_text(encoding="utf-8"))
    HEADER.parent.mkdir(parents=True, exist_ok=True)
    HEADER.write_text(make_header(data, source.name), encoding="utf-8", newline="\n")
    print(
        f"{source.name} ({data['source']}) -> firmware/qubitmen/{HEADER.name}, "
        f"{HEADER.stat().st_size} bytes of text"
    )
