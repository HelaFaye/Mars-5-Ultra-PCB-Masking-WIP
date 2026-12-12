// EXPLORATORY ONLY: INCOMPLETE CARRIAGE SERVO EDGE-GRIPPER CONCEPT.
// This file is not a qualified or working flipper assembly. Keep servo actuation disabled.
bolt_span_x = 110.0; bolt_span_y = 54.0;
platen_w = 56.0; pcb_w = 70.0; pcb_d = 50.0;
jaw_park_z = 5.5; arm_drop = 48.0; z_park_mm = 165.0;
servo_pocket_w = 23.2; servo_pocket_d = 12.6;
export_part = 3; // 1=Yoke Bracket, 2=Edge-Gripper Fork, 3=Both bodies (not assembled)
$fn = 48;
pad_offset_x = -(bolt_span_x / 2) + 6.0;
pad_offset_y = -(bolt_span_y / 2) + 4.0;
pivot_x = pad_offset_x + pcb_w / 2 + 12.0;
pivot_y = pad_offset_y;

module servo_yoke_bracket() {
  difference() {
    union() {
      translate([bolt_span_x/2 - 10, -bolt_span_y/2 - 8, 6.0])
        cube([20.0, bolt_span_y + 16.0, 6.0]);
      translate([pivot_x - 8, pivot_y - 11, -arm_drop + 8])
        cube([16.0, 22.0, arm_drop + 6.0]);
    }
    for (sy = [-1, 1])
      translate([bolt_span_x/2, sy * bolt_span_y/2, 5.0])
        cylinder(d = 3.4, h = 8.0);
    translate([pivot_x - 10, pivot_y - servo_pocket_d/2, -arm_drop + 10])
      cube([24.0, servo_pocket_d, servo_pocket_w]);
  }
}

module edge_gripper_fork() {
  span_x = pcb_w + 8.0;
  difference() {
    union() {
      translate([pad_offset_x - span_x/2, pad_offset_y - 9.0, jaw_park_z])
        cube([span_x, 18.0, 5.5]);
      for (sx = [-1, 1])
        translate([pad_offset_x + sx * (pcb_w/2 + 1.5) - 2.5, pad_offset_y - 7.0, jaw_park_z - 3.2])
          cube([5.0, 14.0, 7.0]);
    }
    translate([pad_offset_x - servo_pocket_w/2, pad_offset_y - servo_pocket_d/2, jaw_park_z + 1.0])
      cube([servo_pocket_w, servo_pocket_d, 10.0]);
  }
}

if (export_part == 1) {
  servo_yoke_bracket();
}
else if (export_part == 2) {
  edge_gripper_fork();
}
else if (export_part == 3) {
  servo_yoke_bracket();
  edge_gripper_fork();
}
else {
  assert(false, "Unsupported export_part: choose 1 (yoke), 2 (fork), or 3 (both exploratory bodies).");
}
