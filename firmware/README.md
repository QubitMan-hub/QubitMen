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

**Never use USB and the battery together.** The brain board's USB socket is on top
of the rack: pull out the back of the body to reach it. Before you plug in USB,
unplug the battery and set the switch to OFF.

1. Open `qubitmen/qubitmen.ino`.
2. Tools > Board > **ESP32C3 Dev Module**.
3. Tools > USB CDC On Boot > **Enabled**. Without this the program does not
   compile (the errors name `isPlugged` and `setTxTimeoutMs`).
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
| `test`      | tries every part, one by one, at the next start from the battery |

## Bench test

Do this with the back still pulled out. The building steps are in the
[booklets](../docs/BUILD.md). **Leave the servo arm OFF until the body is
closed.** The booklet shows how to put it on in the middle.

First from USB, with the battery **unplugged** and the switch **OFF**:

1. Plug in USB. The screen, touch pads, light and magnet sensors work now. The
   servo and the speaker do not: they only get power from the battery. The
   screen says `No battery` now and then. All of that is right.
2. Type `calibrate`, with no other bot and no loose magnets nearby. The magnet
   sensors must already be glued in their places. If it answers `NOT saved: a
   magnet sensor does not answer`, the face is not plugged in or a sensor wire is
   loose.
3. Type `test`. The bot saves the wish.

Then from the battery:

4. **Unplug USB.** Only then plug in the battery and switch on. The saved test
   runs by itself, once.
5. Do what the screen says. It tries the screen, light, speaker, servo (watch its
   small shaft), head, belly (Eve: right side), magnets, battery and radio. For
   the magnets, wait until the screen asks. The arrow shows the side. Hold a loose
   magnet there, or push another bot against it until the sides **touch**. One side
   is tested at a time. If the wrong side answers, the two sensors are swapped. Eve
   has no magnet sensors and skips this.
6. At the end the screen says `All good`, or `Check these` and the names of the
   parts. Look at their wires first. Light, speaker and servo cannot answer:
   there you must look and listen.

To run the test again: switch off, unplug the battery, and start again at step 1.

If the bot runs from the battery but says `No battery`, or the saved test does not
start, check the two 100 k resistors and the wire to GPIO0. Until that works, the
bot cannot see when the battery is empty, and cannot protect it.

If the picture is upside down, set `SCREEN_UPSIDE_DOWN` to 1 in `pins.h`.
If the bots do not notice each other, go back to USB (battery unplugged, switch
OFF). Type `status` with and without another bot next to it, and compare the
magnet number with the rest number. We expect 50 to 90 mV of difference with the
sides touching (calculated, not measured); the bot reacts from 40 mV. Then change
`NEAR_MV` and `AWAY_MV` in `parts.h`. Switch each bot on while it stands alone.
If a bot says `Two of me!`, two bots have the same name: give one a new name. A bot
that was never named calls itself Ally.

Two sets of bots in the same room disturb each other. For one of the sets, change
`RADIO_CHANNEL` in `radio.h` from 6 to 1 or 11, and load that program into all three
of its bots. (Not tried on real bots yet.)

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
on a plan before you start, then no more talking: the bots wait at most 2
minutes for each step. Turn the bots so that you see only your own screen, and
hide your hand when you answer: peeking makes the game easy. Each bot shows X or
Y; tap head for 0 or belly for 1. Count the ones in the three answers:

- question XXX: you win with an even number of ones
- questions XYY, YXY, YYX: you win with an odd number of ones

With a plan alone you win at most 75 percent on average. In a short game of 10
rounds you can be lucky and get more. Then the bots play 10 rounds from their
stored results, and the scores are compared.

To find the right stored answer, each bot is told the whole question. In the real
experiment each qubit is asked only its own letter.

**Spy Check** needs Ally and Bo. If Eve is switched on, her screen asks whether
she sits between them: tap her head for no, her side for yes. You tell her, because the
magnet sensors cannot tell Eve from another bot. Ally and Bo then play
60 stored pairs. In about half of them both were asked the same question (Z or X).
Only those are compared, and their answers should agree. More than 11 percent wrong means: somebody listened, throw the key
away. By chance the alarm is wrong now and then. A real system would compare only
some of the bits and keep the others secret; here all are shown.

**Every result is used once.** Ally counts them, and sets them aside 16 at a
time to spare the memory chip. So switching off can skip up to 15 for each
question. There are 2048 for each question. When they run out, the bots say
"Refuel me" and repeat old ones.

## Update mode: load new results without a cable

New results are part of the program, so you load a new program file.

1. In the Arduino IDE: Sketch > Export Compiled Binary. You need the file
   `qubitmen.ino.bin`, not the ones with `merged`, `bootloader` or `partitions`.
2. Switch the bot on. **Then**, within 5 seconds, put one hand on the head and
   one on the belly, and hold for a second. (Touch pads that are already touched
   when the power comes on may not feel it. If so, let go and touch again.)
3. The screen shows a Wi-Fi name and a password. The password is new every time.
4. Join that Wi-Fi with a phone or computer. Open `http://192.168.4.1`.
5. Choose the file and press **Load it**. This takes a while. If it worked, the
   bot starts again by itself. If not, the screen says `failed, try again`.
6. Do the same with the other two.

If a wrong or broken file is loaded, the old program stays. After 15 minutes the
bot leaves update mode. To leave earlier, switch it off and on.

## Battery

Below 3.55 V the bot gets sleepy and asks to be charged. Below 3.40 V it goes to
deep sleep. Then switch it off soon: the servo, light, sensors and booster still
use a little power. Charge it switched **off**, then switch it on again. (If you
left it switched on, a touch on its head wakes it.)

## Tests on a computer

    pip install ziglang
    python firmware/test/run_tests.py

This tests the rules, messages (also broken ones), the counting of results and
whole games between three pretend bots whose radio loses up to 30 percent of the
messages. Then it runs the whole program on a pretend board: the bench test with
broken parts, update mode, and whether every text fits on the screen. It also
draws every face into `build/faces/`.
