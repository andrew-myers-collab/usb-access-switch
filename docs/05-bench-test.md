Title: Bench test
Doc-ID: UAS-DOC-05
Revision: A
Status: draft
Reviewed-By: -
Reviewed-Date: -

## Purpose

Test the finished switch. A person must do this test before the switch goes to a user.

## Safety

WARNING: Stop the test if any part gets hot or smells of burning. Unplug the USB cable at once.

## Parts and tools

- The finished switch
- USB data cable [P-002]
- A computer with a text editor
- A timer

## Steps

1. Safety: Check that the enclosure has no sharp edge and that the cable has no damage.
2. Connect the switch to the computer. Open a text editor.
3. Press the button one time. Check that the key appears one time.
4. Press the button 200 times at a fast speed. Count the missed keys and the doubled keys.
5. If you see doubled keys, increase debounce_ms. If you see missed keys, decrease debounce_ms.
6. Press and hold the button. Check the mode behavior against the README table.
7. Unplug the cable during a press. Check that no key stays held on the computer.
8. Ask the user or a therapist to try the switch. Record the size, force, and position of the button.
9. Write the results in your own test record.

## Check your work

- No missed keys and no doubled keys in 200 presses.
- No stuck key after unplug.
- The user can press the button with a comfortable force.

## If it does not work

- If keys double, increase debounce_ms and test again.
- If the switch is too hard to press, use a larger or softer button.
- If the key stays held, read the reset rule in the README and check code.py.

## References

- 03-firmware-install.md for the config values.
- README.md for the mode table.
