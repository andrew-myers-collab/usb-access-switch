Title: Enclosure
Doc-ID: UAS-DOC-04
Revision: A
Status: draft
Reviewed-By: -
Reviewed-Date: -

## Purpose

Print a box and a lid that hold the button and the board.

## Safety

CAUTION: Remove sharp edges and loose print strings before use. A rough edge can hurt the user.

## Parts and tools

- Printed enclosure [P-008]
- Screw and standoff set [P-007]
- Strain relief [P-009]
- Button [P-003], board [P-001]
- 3D printer, small screwdriver, file or sandpaper

## Steps

1. Safety: Disconnect the USB cable from the board before you work on the enclosure.
2. Open enclosure/switch_box.scad in OpenSCAD.
3. Measure your button and board. Set the values in the top of the file and in enclosure/params.json to the same numbers.
4. Set part to "box". Render and export an STL. Set part to "lid". Render and export a second STL.
5. Print both parts. Use PETG or PLA.
6. File all sharp edges on the printed parts.
7. Fit the button in the lid hole.
8. Fit the board on the pads in the box. Use the screws and standoffs [P-007].
9. Pass the cable through the cable hole. Fit the strain relief [P-009].
10. Close the lid with four M3 screws.

## Check your work

- The board does not move in the box.
- The button does not move in the lid.
- You cannot pull the cable out with a normal pull.
- No edge is sharp.

## If it does not work

- If the board does not fit, increase board_length_mm or board_width_mm.
- If the button does not fit, change button_diameter_mm.
- If the cable does not pass, increase cable_hole_mm.

## References

- OpenSCAD user manual (openscad.org).
- enclosure/params.json holds the same values as the top of switch_box.scad.
