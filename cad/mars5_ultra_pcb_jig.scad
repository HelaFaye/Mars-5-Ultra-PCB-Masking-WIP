// ELEGOO MARS 5 ULTRA - VAT-MOUNT PCB REGISTRATION & DISPENSE FRAME
vat_outer_x       = 236.0;   // ASSUMPTION: verify with calipers
vat_outer_y       = 166.7;   // ASSUMPTION: verify with calipers
thumbscrew_dist_x = 212.0;   // ASSUMPTION: center-to-center distance between vat slots
thumbscrew_slot_d = 6.5;     // ASSUMPTION: thumbscrew shaft diameter + clearance

lcd_x = 153.36;              // 8520 px * 0.018 mm (nominal sampling geometry)
lcd_y = 77.76;               // 4320 px * 0.018 mm

frame_thickness = 4.0;
stop_lip_height = 2.2;
stop_lip_width  = 4.0;
corner_relief_r = 1.2;
tube_od = 4.1;
nozzle_angle = 25;
export_part = 0;             // 0=Full (FDM), 1=Left Half, 2=Right Half
$fn = 48;

module nozzle_boss() {
  translate([-lcd_x/2 - 14, -lcd_y/2 - 12, frame_thickness])
    rotate([0, 0, 35]) rotate([0, nozzle_angle, 0])
      cylinder(d = tube_od + 5.0, h = 14, center = true);
}

module full_frame() {
  difference() {
    union() {
      hull() {
        for (sx = [-1, 1], sy = [-1, 1])
          translate([sx * (vat_outer_x/2 - 6), sy * (vat_outer_y/2 - 6), 0])
            cylinder(r = 6, h = frame_thickness);
      }
      translate([-lcd_x/2 - stop_lip_width, -lcd_y/2 - stop_lip_width, frame_thickness])
        cube([lcd_x * 0.65, stop_lip_width, stop_lip_height]);
      translate([-lcd_x/2 - stop_lip_width, -lcd_y/2 - stop_lip_width, frame_thickness])
        cube([stop_lip_width, lcd_y * 0.75, stop_lip_height]);
      intersection() {
        nozzle_boss();
        translate([-vat_outer_x, -vat_outer_y, 0])
          cube([vat_outer_x * 2, vat_outer_y * 2, 40]);
      }
    }
    translate([-lcd_x/2, -lcd_y/2, -1])
      cube([lcd_x, lcd_y, frame_thickness + stop_lip_height + 2]);
    translate([-lcd_x/2, -lcd_y/2, -1])
      cylinder(r = corner_relief_r, h = frame_thickness + stop_lip_height + 2);
    translate([-lcd_x/2 - 14, -lcd_y/2 - 12, frame_thickness])
      rotate([0, 0, 35]) rotate([0, nozzle_angle, 0])
        cylinder(d = tube_od, h = 24, center = true);
    translate([-lcd_x/2 - 14, -lcd_y/2 - 12, frame_thickness + 3.5])
      rotate([0, 0, 35]) rotate([0, nozzle_angle, 0])
        cube([24, tube_od * 0.72, 8], center = true);
    for (sx = [-1, 1]) {
      translate([sx * (thumbscrew_dist_x / 2), 0, -1]) {
        cylinder(d = thumbscrew_slot_d, h = frame_thickness + 2);
        translate([sx > 0 ? 0 : -15, -thumbscrew_slot_d/2, 0])
          cube([15, thumbscrew_slot_d, frame_thickness + 2]);
      }
    }
  }
}

module dovetail_cutter(clearance = 0) {
  for (sy = [-1, 1])
    translate([0, sy * (lcd_y/2 + 22), -1])
      linear_extrude(frame_thickness + 2)
        offset(delta = clearance)
          polygon([[-6, -4], [6, -7], [6, 7], [-6, 4]]);
}

if (export_part == 0) full_frame();
else if (export_part == 1) {
  union() {
    intersection() {
      full_frame();
      translate([-vat_outer_x, -vat_outer_y, -5])
        cube([vat_outer_x, vat_outer_y * 2, 30]);
    }
    dovetail_cutter(0);
  }
}
else if (export_part == 2) {
  difference() {
    intersection() {
      full_frame();
      translate([0, -vat_outer_y, -5])
        cube([vat_outer_x, vat_outer_y * 2, 30]);
    }
    dovetail_cutter(0.25);
  }
}
else {
  assert(false, "Unsupported export_part: choose 0 (full frame), 1 (left half), or 2 (right half).");
}
