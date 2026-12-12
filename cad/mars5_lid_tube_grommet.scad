// ELEGOO MARS 5 ULTRA - FRONT-LEFT UV HOOD RISER & DUAL TUBE PASS-THROUGH
// Rounded L-profile reconstructed to avoid the original zero-area offset result.
lid_wall_thick = 3.2; hood_corner_r = 14.0; leg_length = 36.0;
riser_lift_h = 6.8; lip_guard_h = 5.0; wall_thick = 2.2;
resin_tube_d = 4.3; vac_tube_d = 3.5;
export_part = 1; // 1=Front-Left Tube Riser (1x), 2=Plain Corner Riser (3x)
$fn = 48;

module rounded_square(size, radius) {
  offset(r = radius) offset(delta = -radius) square([size, size]);
}

module corner_profile(h) {
  outer_w = lid_wall_thick + wall_thick * 2;
  outer_r = hood_corner_r + wall_thick;
  linear_extrude(h)
    difference() {
      rounded_square(leg_length, outer_r);
      translate([outer_w, outer_w])
        rounded_square(leg_length - outer_w, hood_corner_r);
      translate([outer_w, outer_w]) square([leg_length + 10, leg_length + 10]);
    }
}

module acrylic_slot_cutter() {
  outer_w = lid_wall_thick;
  translate([wall_thick, wall_thick, riser_lift_h])
    linear_extrude(lip_guard_h + 2)
      difference() {
        rounded_square(leg_length + 5, hood_corner_r);
        translate([outer_w, outer_w]) square([leg_length + 10, leg_length + 10]);
      }
}

module front_left_tube_riser() {
  difference() {
    corner_profile(riser_lift_h + lip_guard_h);
    acrylic_slot_cutter();
    translate([-2, leg_length * 0.58, riser_lift_h * 0.52]) rotate([0, 90, 0]) cylinder(d = resin_tube_d, h = 20);
    translate([-2, leg_length * 0.58 - (resin_tube_d * 0.35), -1]) cube([20, resin_tube_d * 0.70, riser_lift_h * 0.52 + 1]);
    translate([-2, leg_length * 0.82, riser_lift_h * 0.52]) rotate([0, 90, 0]) cylinder(d = vac_tube_d, h = 20);
    translate([-2, leg_length * 0.82 - (vac_tube_d * 0.35), -1]) cube([20, vac_tube_d * 0.70, riser_lift_h * 0.52 + 1]);
  }
}

if (export_part == 1) {
  front_left_tube_riser();
}
else if (export_part == 2) {
  difference() {
    corner_profile(riser_lift_h + lip_guard_h);
    acrylic_slot_cutter();
  }
}
else {
  assert(false, "Unsupported export_part: choose 1 (front-left tube riser) or 2 (plain corner riser).");
}
