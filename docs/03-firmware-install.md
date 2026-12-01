Title: Firmware install
Doc-ID: UAS-DOC-03
Revision: A
Status: draft
Reviewed-By: -
Reviewed-Date: -

## Purpose

Put CircuitPython and the switch firmware on the board.

## Safety

CAUTION: Use only a data-capable USB cable. Do not unplug the board while the drive copies files.

## Parts and tools

- Board [P-001]
- USB data cable [P-002]
- A computer with a text editor

## Steps

1. Safety: Make sure nothing is wired to the 5 V pin of the board.
2. Download the current stable CircuitPython release for your board from the CircuitPython website. Write the version in the README.
3. Connect the board to the computer with the cable [P-002]. Put the board in boot loader mode as the board maker describes.
4. Copy the CircuitPython file to the boot drive. The board restarts. A drive named CIRCUITPY appears.
5. Install the Adafruit HID library: copy the adafruit_hid folder to the lib folder on CIRCUITPY, or run circup install adafruit_hid.
6. Copy firmware/switchcore.py, firmware/code.py, and firmware/config.json to the top folder of CIRCUITPY.
7. Run python tools/checkconfig.py on your config.json. Fix each finding.
8. Open a text editor on the computer. Click in the text area.
9. Press the button. The key you chose appears in the editor.

## Check your work

- The key appears one time for each press.
- The key does not repeat unless you set repeat_ms.
- When you unplug the board during a press, no key stays held on the computer.

## If it does not work

- If CIRCUITPY does not appear, try a different cable.
- If the board shows an error, read the serial console output.
- If no key appears, check the wiring in 01-wiring.md.

## References

- CircuitPython documentation, usb_hid module (docs.circuitpython.org, stable).
- Adafruit HID library for CircuitPython.
- USB-IF HID Usage Tables for USB (usb.org/hid): latest on usb.org, version to be confirmed by the reviewer.
