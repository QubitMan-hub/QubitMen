# Building the bots, from start to finish

You need no files or tools other than the ones linked here. **Nobody has built these yet**: the design was checked on a computer only. So order in steps, build one bot first, and expect to change small things.

## What you need to know and have

- You can solder, or you are ready to practise first. The joints on the brain board are the large kind with wires through holes. The touch pads and magnet sensors are smaller.
- Someone with a 3D printer: any 220 x 220 mm bed, 0.4 mm nozzle, PLA.
- The tools on page 3 of each booklet: soldering iron, multimeter, small screwdrivers, cutter, pliers, tweezers, glue, tape.
- A computer with a USB socket, to load the program.

## Which bots?

| You want | Build |
|---|---|
| One desk robot with moods, touch and a birth card | any one |
| Spy Check | Ally and Bo; Eve is the spy |
| Mind-Meld | all three |

If this is your first bot, start with **Ally or Bo**. Eve is the smallest and the tightest.

## The steps

**1. Download everything.** On the page of the [latest release](https://github.com/QubitMan-hub/QubitMen/releases/latest), under *Assets*, press *Source code (zip)*, and unpack it. Use this one folder until your bot is finished, so that the files and the booklet belong together.

**2. Buy the few parts that decide the fit.** One motor, one charger, one rocker switch, two magnets, the M2 x 6 screws and the screen of the bot you build first (1.3 inch for Ally, 0.96 inch for Bo and Eve), from the [parts list](BOM.md). Copies of the same part differ between shops.

**3. Print the fit test** and try the screws, magnets, switch, motor arm and your USB-C cable in it. [PRINTING.md](PRINTING.md) says what a good fit feels like and what to change if it is not.

**Measure the screen and the charger with a ruler**, because the fit test has no place for them. The green or blue board of the screen should be 35.4 x 33.5 mm (Ally) or 27.3 x 27.8 mm (Bo and Eve), the charger at most 17.5 x 29 mm. Half a millimetre more or less is fine. If it is more than that, buy another one before you print a body.

**4. Order the circuit board and the other parts.** The board is made by a factory from one zip file: see [hardware/brain_board](../hardware/brain_board). Factories make at least five, enough for all three bots. Everything else is in the [parts list](BOM.md), with a table of parts that are easy to buy wrong.

**5. Print the bodies.** First read pages 2 to 6 of your booklet (step 6). [PRINTING.md](PRINTING.md) lists the files for each bot. Print the feet last.

**6. Build, with the booklet of your bot.** One step at a time, with a picture and the parts for each step.

| Bot | Booklet |
|---|---|
| Ally, tall and white | [ally.pdf](manual/ally.pdf) |
| Bo, wide and blue-grey | [bo.pdf](manual/bo.pdf) |
| Eve, small and orange | [eve.pdf](manual/eve.pdf) |

Pages 2 to 6 show the signs, tools, safety and parts. If you print the booklet, print it at 100%, because some wires are drawn in real size. The booklet also tells you when to load the program; the details are in [firmware/README.md](../firmware/README.md).

**7. Play.** All bots need the same program and the same stored results.

**8. Optional: real quantum results.** The stored results are simulated. You can replace them with measurements from a real chip, with a free IBM Quantum account: [quantum/README.md](../quantum/README.md).

## Safety

- The battery is a lithium one and is live from the first second. Never let its two wires touch, and never solder with it plugged in.
- **Change the charging resistor** as the booklet shows (chapter 3, step 1). Without that, the charger is too strong for this battery.
- Never use the brain's USB and the battery at the same time.
- Charge only with the bot switched off and with somebody at home.
- Swallowed magnets are dangerous. Keep them away from small children and pets.

## If something does not work

The last pages of each booklet list what you may see and what to try. All connections are in one table in [WIRING.md](WIRING.md). If you are still stuck, or if something in the booklet is wrong, please [open an issue](https://github.com/QubitMan-hub/QubitMen/issues). It helps the next builder.
