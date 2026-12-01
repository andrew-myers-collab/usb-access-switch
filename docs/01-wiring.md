Title: Wiring
Doc-ID: UAS-DOC-01
Revision: A
Status: draft
Reviewed-By: -
Reviewed-Date: -

## Purpose

Connect a normally-open button or switch jack to the board. The board reads the button on one pin.

## Safety

WARNING: Use only the USB port for power. A short between the 5 V pin and ground can damage the board or the computer port.

## Parts and tools

- Board [P-001]
- Large push button [P-003] or switch jack [P-004]
- Hookup wire [P-005]
- Heat-shrink tube [P-006]
- Wire stripper, soldering iron, heat gun

## Steps

1. Safety: Unplug the USB cable from the board before you touch the wires.
2. Cut two pieces of hookup wire, each 15 cm long.
3. Strip 5 mm from each end of each wire.
4. Solder one wire to a contact of the normally-open button or to the tip of the jack.
5. Solder the other wire to the second contact of the button or to the sleeve of the jack.
6. Cover each solder joint with heat-shrink tube.
7. Connect the wire from the tip or first contact to pin D5 on the board.
8. Connect the other wire to a ground pin (GND) on the board.
9. Look at the board. Make sure no wire touches the 5 V pin.

## Check your work

- The button has only two wires. One wire goes to D5. One wire goes to GND.
- No bare wire touches the 5 V pin.
- Press the button. Nothing gets warm.

## If it does not work

- If the key is always pressed, check that the contact is normally open.
- If the key never works, check that the wire is on D5 and on GND.
- If you use a different pin, change the PIN line in code.py.

## References

- The board uses its internal pull-up on D5. The button pulls the pin to GND when you press it. This is "active low".
- USB 2.0 bus power is 5 V nominal. The board has 100 mA before it is configured.

Wiring diagram:

    board D5  ----+----- button contact 1
                  |
    board GND ----+----- button contact 2 (the other contact)

    board 5 V pin: leave unconnected
