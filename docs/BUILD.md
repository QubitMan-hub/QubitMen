# Building a QubitMan

All three are built the same way. Start with **Eve**: she is the tightest, so if she closes, the others will too. Plan one afternoon for the first one.

**Measure the motor before the feet are printed.** Push the double arm onto the motor. Measure from the motor's flat case (the side the shaft comes out of) to the outside of the arm. Put that number in `HORN` in `hardware/cad/qubitmen.py` (it is 9.3 now) and make the feet again. If the feet are already printed, put a shim of 9.3 minus your number under the arm.

![Exploded view of Ally](../images/exploded.png)

**Tools:** soldering iron, multimeter, small cross-head screwdriver, tweezers, super glue, foam tape (1 mm), thin double-sided tape (0.2 mm), electrical tape.

**Read [WIRING.md](WIRING.md) first**, above all the safety part.

## 1. Prepare the boards

1. Change the charger's resistor to 3.0 k.
2. Set the booster to 5.00 V and lock it.
3. Plug the brain board into your computer, load the software and name it (`name eve`). See [firmware/README.md](../firmware/README.md).
4. Cut perfboard to **26 x 27 mm**. Solder the brain board on it, flat and without header pins, with the diodes, resistors and transistor beside it. The finished board must be **under 7 mm** thick, because it slides into an 8 mm bay.
5. Solder 12 cm wires to every place on this board that goes to another part. You cannot reach them well later.

## 2. Fill the rack (the back cover)

![The rack from both sides](../images/inside.png)

Work in this order. The battery comes much later.

1. **Switch**: from the inside, two M2x8 screws and nuts through the oval recess.
2. **Speaker**: glue it into the ring behind the small holes.
3. **Capacitor**: tape it on its side behind the motor space.
4. **Motor**: shaft pointing **down**. First scrape the front edge of its opening flat with a knife. Push the plug and cable up through the opening. Fold the cable flat against the end of the motor, push the motor up while holding it to the left, then slide it 1 mm to the right. The cable leaves through the window on the right. Fix the ears with the two screws from the motor's bag. Use a thin screwdriver (5 mm or less).
5. **Charger**: lower it onto the top shelf, slide the USB socket back into its opening, and push the **charger wedge** between the board and the stop. Tug-test it with a real cable.
6. **Booster**: foam tape, on the outside of the right side plate.
7. **Main board**: slides into the bay under the charger from the front, USB socket facing you. Tape holds it.
8. Join the rack's wires. Use the meter's beeper: there must be **no beep** between 5 V and GND, 3.3 V and GND, or B+ and B-.

## 3. Fill the shell

1. Pull out the supports. Run a finger around the visor seat, light tube and screw posts.
2. **Magnets**: check the direction table in WIRING.md, then glue.
3. **Magnet sensors** (Ally right, Bo both): slide each into a holder, flat side towards the magnet, and glue the holder onto the magnet pad.
4. **Visor**: glue it into its seat from the front, tiny drops only. If you use dark film, stick it on first.
5. **Screen**: from behind, glass into the visor's pocket, wires at the top. Hold it with the small clips: toe on the board's edge, a bit of foam under the toe, **M2x6 screw only** (a longer one pushes the visor off). **Snug, not tight.** Glass cracks.
   - If the screen came with pins, cut them to 2 mm, solder the wires flat, and tape over the joints. In Eve, long pins would pierce the battery.
6. **Lens and light**: lens from the inside with the notch down, then the light board against it, a dot of glue. The three wires leave through the gap in the side of the tube. Cover the back of the light board with electrical tape.
7. **Touch pads**: pad side flat against the thin spots (head and belly; on Eve, head and right side) with thin tape. No air gap, or they will not feel your finger.

## 4. Join and test

Lay the shell on its face with the rack behind it, and join the shell's wires to the main board's wires.

1. **From USB, no battery yet.** Plug USB into the brain board: the bay is still open in front. Screen, touch pads, light and magnet sensors work now. The motor and speaker do not, and that is correct. Type `calibrate` with no other bot nearby, then type `test`. The bot remembers it.
2. **Unplug USB.** Now the battery: thin double-sided tape (not foam) into its tray, wires at the top. Put thin double-sided tape on the back of the tray too, then screw it to the front of the rack with two **M2x8** screws. Solder the battery wires last, one at a time.
3. Switch the bot on. It tries every part in turn, the motor and speaker too. Follow the words on its screen.
4. With the meter, check 5.0 V and 3.3 V while it runs.

To reach the brain board's USB socket again later, switch off, undo the two tray screws and let the tray hang on its wires.

## 5. Close it

1. Fold the wires flat above the charger and beside the rack. Keep them away from the light tube and the screw posts.
2. Slide the rack in. The key under it fills the slot in the floor. It should go in with light pressure; if not, something is in the way.
3. Four M2x8 screws. Stop as soon as they are snug.

## 6. The foot

1. Push the double arm onto the motor's shaft from below. No glue yet. Switch the bot on so the motor goes to the middle, then switch off.
2. If the arm does not point exactly left-right, pull it off and push it on again one tooth further.
3. Put a little glue in the foot's pocket, away from the round hole, and press the foot onto the arm, facing forward. Let it set.
4. Put the small motor screw in through the hole underneath. The body should turn easily and rock less than 2 mm. If it scrapes, the arm sits too deep: see `HORN` at the top of this page.
5. Stick on the four **felt pads**. Not rubber: felt lets the bots slide together, and lets them slide instead of tipping when poked.

## If something is wrong

| What you see | Try |
|---|---|
| Restarts when it moves | charge it; check the 470 uF capacitor; use a stronger switch |
| No picture | VCC and GND swapped? loose SDA/SCL? |
| Head touch does nothing | air gap behind the pad; press it flat |
| Buzzing motor | the foot scrapes, or the arm is not centred |
| Does not notice its neighbour | `calibrate` again, alone on the desk |
