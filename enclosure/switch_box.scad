// Enclosure for the USB access switch. PROTOTYPE: not printed or fit-tested by the build job.
// Units are millimeters. Keep the values below the same as enclosure/params.json.
//   button_diameter_mm : body diameter of the large button (the lid hole is this size)
//   wall_mm            : wall and lid thickness
//   board_length_mm    : board length
//   board_width_mm     : board width
//   cable_hole_mm      : diameter of the USB cable hole
// Set part to "box" or "lid" and export each part as STL.

button_diameter_mm = 60;
wall_mm = 3;
board_length_mm = 52;
board_width_mm = 23;
cable_hole_mm = 7;

part = "box"; // "box" or "lid"

gap_mm = 1;         // free space around the board
inner_h_mm = 38;    // depth under the lid for the button body and its terminals
post_d_mm = 7;      // corner screw post diameter
$fn = 48;

inner_x = button_diameter_mm + board_length_mm + 3 * wall_mm + 2 * gap_mm;
inner_y = max(button_diameter_mm, board_width_mm) + 2 * wall_mm;
outer_x = inner_x + 2 * wall_mm;
outer_y = inner_y + 2 * wall_mm;
button_cx = wall_mm + button_diameter_mm / 2 + wall_mm;
board_x0 = 2 * wall_mm + button_diameter_mm + wall_mm + gap_mm;

module rounded(x, y, h, r = 3) {
    hull() for (a = [r, x - r], b = [r, y - r])
        translate([a, b, 0]) cylinder(r = r, h = h);
}

module corner_posts(h, d) {
    for (a = [wall_mm + d / 2, outer_x - wall_mm - d / 2],
         b = [wall_mm + d / 2, outer_y - wall_mm - d / 2])
        translate([a, b, 0]) cylinder(d = d, h = h);
}

module box() {
    difference() {
        union() {
            difference() {
                rounded(outer_x, outer_y, wall_mm + inner_h_mm);
                translate([wall_mm, wall_mm, wall_mm])
                    cube([inner_x, inner_y, inner_h_mm + 1]);
            }
            corner_posts(wall_mm + inner_h_mm, post_d_mm);
        }
        // pilot holes for M3 screws
        for (a = [wall_mm + post_d_mm / 2, outer_x - wall_mm - post_d_mm / 2],
             b = [wall_mm + post_d_mm / 2, outer_y - wall_mm - post_d_mm / 2])
            translate([a, b, wall_mm + inner_h_mm - 10]) cylinder(d = 2.5, h = 11);
        // cable hole in the end wall, centered on the board
        translate([outer_x - wall_mm - 1, outer_y / 2, wall_mm + 8])
            rotate([0, 90, 0]) cylinder(d = cable_hole_mm, h = wall_mm + 2);
    }
    // board pads
    for (a = [board_x0 + 4, board_x0 + board_length_mm - 4],
         b = [outer_y / 2 - board_width_mm / 2 + 3, outer_y / 2 + board_width_mm / 2 - 3])
        translate([a, b, wall_mm]) cylinder(d = 5, h = 3);
}

module lid() {
    difference() {
        rounded(outer_x, outer_y, wall_mm);
        translate([button_cx, outer_y / 2, -1]) cylinder(d = button_diameter_mm, h = wall_mm + 2);
        for (a = [wall_mm + post_d_mm / 2, outer_x - wall_mm - post_d_mm / 2],
             b = [wall_mm + post_d_mm / 2, outer_y - wall_mm - post_d_mm / 2])
            translate([a, b, -1]) cylinder(d = 3.4, h = wall_mm + 2);
    }
}

if (part == "box") box(); else lid();
