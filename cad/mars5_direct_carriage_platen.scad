// ELEGOO MARS 5 ULTRA - DIRECT-BOLT VACUUM PLATEN FOR UPPER LEVELING CARRIAGE
bolt_span_x      = 110.0;   // ASSUMPTION: center-to-center X spacing of 4 leveling screws
bolt_span_y      = 54.0;    // ASSUMPTION: center-to-center Y spacing of 4 leveling screws
screw_hole_d     = 3.4;     // Assumed M4 clearance/tap pilot; confirm actual fastener
spring_pocket_d  = 9.5;     // Recess on top face for 4 factory springs / lockout spacers
platen_w         = 56.0;
platen_d         = 40.0;
carrier_thick    = 7.0;
pad_standoff_h   = 6.0;
suction_cup_d    = 20.5;
suction_pocket_h = 3.5;
vac_tube_od      = 3.3;
vac_port_mode    = "top_vertical";
spring_lockout   = false;  // Explicit CAD opt-in only after measured load-path and tramming review.
lockout_spacer_h = 12.0;    // Assumption: verify height and tramming on actual carriage
export_part      = 1;       // 1=Vacuum Platen, 2=4x rigid lockout spacers
$fn = 48;

pad_offset_x = -(bolt_span_x / 2) + 6.0;
pad_offset_y = -(bolt_span_y / 2) + 4.0;
vac_boss_x   = pad_offset_x + 18.0;
vac_boss_y   = -(bolt_span_y / 2) - 11.5;

module platen_body() {
  difference() {
    union() {
      hull() {
        for (sx = [-1, 1], sy = [-1, 1])
          translate([sx * (bolt_span_x/2), sy * (bolt_span_y/2), pad_standoff_h])
            cylinder(d = 18.0, h = carrier_thick);
        translate([pad_offset_x - platen_w/2, pad_offset_y - platen_d/2, pad_standoff_h])
          cube([platen_w, platen_d, carrier_thick]);
      }
      translate([pad_offset_x, pad_offset_y, 0])
        hull() {
          for (sx = [-1, 1], sy = [-1, 1])
            translate([sx * (platen_w/2 - 3), sy * (platen_d/2 - 3), 0])
              cylinder(r = 3, h = pad_standoff_h + 0.5);
        }
      hull() {
        translate([vac_boss_x, vac_boss_y, pad_standoff_h])
          cylinder(d = vac_tube_od + 5.6, h = carrier_thick);
        translate([pad_offset_x + 10.0, pad_offset_y, pad_standoff_h])
          cylinder(d = vac_tube_od + 6.0, h = carrier_thick);
      }
      translate([vac_boss_x, vac_boss_y, pad_standoff_h + carrier_thick - 0.5])
        cylinder(d = vac_tube_od + 5.2, h = 9.0);
    }
    for (sx = [-1, 1], sy = [-1, 1]) {
      translate([sx * (bolt_span_x/2), sy * (bolt_span_y/2), pad_standoff_h - 0.1]) {
        cylinder(d = screw_hole_d, h = carrier_thick + 1.0);
        translate([0, 0, carrier_thick - 1.4])
          cylinder(d = spring_pocket_d, h = 1.6);
      }
    }
    translate([pad_offset_x, pad_offset_y, -0.1])
      cylinder(d = suction_cup_d, h = suction_pocket_h + 0.1);
    translate([pad_offset_x, pad_offset_y, -0.1])
      cylinder(d = vac_tube_od, h = pad_standoff_h + carrier_thick * 0.45);
    hull() {
      translate([pad_offset_x, pad_offset_y, pad_standoff_h + carrier_thick * 0.40])
        sphere(d = vac_tube_od);
      translate([vac_boss_x, vac_boss_y, pad_standoff_h + carrier_thick * 0.40])
        sphere(d = vac_tube_od);
    }
    translate([vac_boss_x, vac_boss_y, pad_standoff_h + carrier_thick * 0.40])
      cylinder(d = vac_tube_od, h = carrier_thick * 0.60 + 10.0);
  }
}

module lockout_spacers() {
  // Four independent sleeves at nominal post centres. Dimensions are unmeasured assumptions.
  for (sx = [-1, 1], sy = [-1, 1])
    translate([sx * bolt_span_x/2, sy * bolt_span_y/2, 0])
      difference() {
        cylinder(d = 9.2, h = lockout_spacer_h);
        translate([0, 0, -0.5]) cylinder(d = 4.2, h = lockout_spacer_h + 1.0);
      }
}

if (export_part == 1) {
  platen_body();
}
else if (export_part == 2) {
  assert(spring_lockout == true,
    "Rigid spring lockout spacers are disabled; set spring_lockout=true only after documented load-path and tramming review.");
  lockout_spacers();
}
else {
  assert(false, "Unsupported export_part: choose 1 (vacuum platen) or 2 (explicit lockout-spacer opt-in).");
}
