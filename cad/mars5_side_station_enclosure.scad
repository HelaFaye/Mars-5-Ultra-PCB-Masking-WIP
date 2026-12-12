// ELEGOO MARS 5 ULTRA - LEFT-SIDE EXTERIOR PUMP & CONTROLLER ENCLOSURE
// The source produces multiple separate bodies; define their mechanical attachment before printing as one assembly.
box_w = 118.0; box_d = 82.0; box_h = 96.0; wall = 2.6;
nema_bolt_sp = 31.0; nema_pilot_d = 23.0; nema_cx = 30.0; nema_cz = 64.0;
vac_pump_d = 27.5;
export_part = 1; // 1=Main Box, 2=Snap-Fit Lid
$fn = 48;

module main_box() {
  difference() {
    union() {
      cube([box_w, box_d, box_h]);
      translate([-32.0, box_d/2, 0])
        difference() {
          cylinder(d = 64.0, h = 52.0);
          translate([0, 0, wall]) cylinder(d = 58.5, h = 52.0);
          translate([16, -40, -1]) cube([40, 80, 60]);
        }
    }
    translate([wall, wall, wall]) cube([56.0, box_d - wall*2, box_h]);
    translate([wall + 56.0 + wall, wall, wall])
      cube([box_w - 56.0 - wall*3, box_d - wall*2, box_h]);
    translate([wall + 55.0, box_d - 22.0, wall + 8.0])
      cube([wall + 4.0, 16.0, 22.0]);
    translate([nema_cx, -1, nema_cz]) rotate([-90, 0, 0]) {
      cylinder(d = nema_pilot_d, h = wall + 2);
      for (sx = [-1, 1], sy = [-1, 1])
        translate([sx * nema_bolt_sp/2, sy * nema_bolt_sp/2, 0])
          cylinder(d = 3.4, h = wall + 2);
    }
    translate([nema_cx, -1, 20.0]) rotate([-90, 0, 0]) cylinder(d = 12.0, h = wall + 2);
    translate([box_w - 18.0, box_d - wall - 1, 20.0]) rotate([-90, 0, 0])
      cylinder(d = 8.2, h = wall + 2);
    translate([box_w - 38.0, box_d - wall - 1, 48.0]) cube([11.0, wall + 2, 5.5]);
    for (ty = [12.0, box_d - 27.0])
      translate([box_w - 0.6, ty, 8.0]) cube([1.0, 15.0, box_h - 16.0]);
  }
  for (py = [22.0, 56.0])
    translate([wall + 6.0, py, wall])
      difference() {
        cube([44.0, 5.0, 16.0]);
        translate([22.0, -1, 16.0]) rotate([-90, 0, 0]) cylinder(d = vac_pump_d, h = 7.0);
      }
}

module top_lid() {
  lip_tol = 0.25;
  difference() {
    union() {
      cube([box_w, box_d, wall]);
      translate([wall + lip_tol, wall + lip_tol, -4.0])
        cube([box_w - (wall + lip_tol)*2, box_d - (wall + lip_tol)*2, 4.0]);
    }
    translate([wall*2 + lip_tol, wall*2 + lip_tol, -5.0])
      cube([box_w - (wall*2 + lip_tol)*2, box_d - (wall*2 + lip_tol)*2, 6.0]);
    for (i = [0 : 4]) {
      bx = wall + 58.0 + 11.0 + (i % 2) * 24.0;
      by = 18.0 + floor(i / 2) * 22.0;
      translate([bx, by, -5.0]) cylinder(d = 6.6, h = 10.0);
    }
    translate([28.0, box_d - 18.0, -5.0]) cylinder(d = 4.5, h = 10.0);
  }
}

if (export_part == 1) {
  main_box();
}
else if (export_part == 2) {
  top_lid();
}
else {
  assert(false, "Unsupported export_part: choose 1 (main box) or 2 (snap-fit lid).");
}
