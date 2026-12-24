# The program for Ally, Bo and Eve

One program runs on all three bots. Each bot keeps its own name in its memory.

**Honest note.** The bots contain no qubits. They replay measurement results
that are stored in the program. If the screen says **SIMULATED**, the results
came from a calculation and not from a quantum chip. Spy Check is a demo of an
idea; it does not protect any real secret. The program was compiled and its
rules were tested on a computer. Until you build the bots, nobody has tried it
on real parts.

## What you need

- Three ESP32-C3 SuperMini boards, wired as in `qubitmen/pins.h`
- [Arduino IDE 2](https://www.arduino.cc/en/software) and a USB-C **data** cable
- In the IDE: Boards Manager, install **esp32 by Espressif** (made with version 3.3.12)
- In the IDE: Library Manager, install **U8g2** and **Adafruit NeoPixel**

## Load the program

1. Open `qubitmen/qubitmen.ino`.
2. Tools > Board > **ESP32C3 Dev Module**.
3. Tools > USB CDC On Boot > **Enabled**. Without this you see no text.
4. Tools > Partition Scheme > **Minimal SPIFFS (1.9MB APP with OTA)**.
   Do this the first time too: update mode needs it.
5. Tools > Port > choose the bot. Press Upload.
6. If it does not start: hold BOOT on the board, tap RESET, let go of BOOT, upload again.

Load the **same** program into all three. If the stored results differ, the bots
notice and refuse to play.

## Give the bot its name

Open Tools > Serial Monitor (115200, "New Line"), type one of these and press Enter:

    name ally
    name bo
    name eve

The bot starts again and remembers its name, also after new programs.

| Command     | What it does |
|-------------|--------------|
| `help`      | shows this list |
| `name bo`   | sets the name |
| `status`    | name, battery, sensors, stored results, problems |
| `calibrate` | learns the magnet sensors. Do it with **no** bot nearby |
| `test`      | tries every part, one by one |

## Bench test

Do this **before** you close the body.

1. Do not put the servo arm on yet. The servo goes to its middle at start.
   Switch on, wait three seconds, then push the arm on pointing straight ahead.
2. With the bot switched **off** and USB plugged in, type `test`. The bot saves the
   wish. **Unplug USB**, then switch the bot on: it tries screen, light, speaker,
   servo, head, belly (Eve: right side), magnets, battery and radio, and writes on
   its screen what to check. USB and battery power are never used together.
3. `PLEASE CHECK` means that part did not answer. Look at its wires first.
4. When all three are built, put each one alone on the table and type `calibrate`.

If the picture is upside down, set `SCREEN_UPSIDE_DOWN` to 1 in `pins.h`.
If the bots do not notice each other, look at the numbers in the magnet test and
change `NEAR_MV` and `AWAY_MV` in `parts.h`.

## What each touch does

Eve's second pad is on her **right side**: read "side" for "belly" when it is her.

| When | Tap head | Tap belly | Hold head 2 s | Hold belly 2 s |
|------|----------|-----------|---------------|----------------|
| Nothing going on | says "0", happy | says "1", happy | birth card | game menu |
| Game menu | Mind-Meld | Spy Check | - | - |
| Your question | answer **0** | answer **1** | - | - |
| Waiting, or bots playing | - | - | - | stop the game |
| Final score | back | back | - | - |

Sometimes a bot says the wrong number when you tap it, and then admits it. That
is on purpose. It happens as often as its qubit was read wrong (readout error).
It never changes an answer in a game.

The birth card shows the chip, the qubit, how long it holds its energy (T1) and
stays in step (T2), how often it is read wrong, the job and the date. A short T1
makes the bot sleepy sooner. A short T2 makes its mood change more often.

## The games

**Mind-Meld** needs all three. First three people play, one at each bot. Agree
on a plan, then no more talking. Turn the bots so that you see only your own
screen, and hide your hand when you answer: peeking makes the game easy. Each bot
shows X or Y; tap head for 0 or belly for 1. Count the ones in the three answers:

- question XXX: you win with an even number of ones
- questions XYY, YXY, YYX: you win with an odd number of ones

With a plan alone you win at most 75 percent on average. In a short game of 10
rounds you can be lucky and get more. Then the bots play 10 rounds from their
stored results, and the scores are compared.

To find the right stored answer, each bot is told the whole question. In the real
experiment each qubit is asked only its own letter.

**Spy Check** needs Ally and Bo. If Eve is switched on, her screen asks whether
she sits between them: tap her head for no, her side for yes. You tell her, because the
magnet sensors cannot tell Eve from another bot. Ally and Bo then compare
60 stored pairs. When both were asked the same question (Z or X) their answers
should agree. More than 11 percent wrong means: somebody listened, throw the key
away. By chance the alarm is wrong now and then. A real system would compare only
some of the bits and keep the others secret; here all are shown.

**Every result is used once.** Ally counts them. There are 2048 for each
question. When they run out, the bots say "Refuel me" and repeat old ones.

## Update mode: load new results without a cable

New results are part of the program, so you load a new program file.

1. In the Arduino IDE: Sketch > Export Compiled Binary. You need the file
   `qubitmen.ino.bin`, not the ones with `merged`, `bootloader` or `partitions`.
2. Switch the bot on. **Then**, within 5 seconds, put one hand on the head and
   one on the belly, and hold for a second. (Touch pads that are already touched
   when the power comes on may not feel it. If so, let go and touch again.)
3. The screen shows a Wi-Fi name and a password. The password is new every time.
4. Join that Wi-Fi with a phone or computer. Open `http://192.168.4.1`.
5. Choose the file and press **Load it**. The bot starts again by itself.
6. Do the same with the other two.

If a wrong or broken file is loaded, the old program stays. After 15 minutes the
bot leaves update mode. To leave earlier, switch it off and on.

## Battery

Below 3.55 V the bot gets sleepy and asks to be charged. Below 3.40 V it goes to
deep sleep to protect the battery. Charge it, then touch its head. A sleeping bot
still uses a little power, so switch it off if you put it away.

## Tests on a computer

    pip install ziglang
    python firmware/test/run_tests.py

This tests the rules, messages (also broken ones), the counting of results and
whole games between three pretend bots whose radio loses up to 30 percent of the
messages. It also draws every face into `build/faces/`.
