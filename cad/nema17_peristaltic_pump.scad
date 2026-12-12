// NEMA 17 3-ROLLER PERISTALTIC PUMP HEAD (2mm ID x 4mm OD SILICONE TUBE)
tube_id = 2.0;
tube_od = 4.0;
pinch_gap = 1.75;
bearing_od = 22.0;
bearing_id = 8.0;
bearing_h = 7.0;
rotor_orbit_r = 15.5;
rotor_hub_d = 15.0;
rotor_arm_center_d = 14.0;
rotor_bearing_pad_extra_d = 4.0;
stator_floor_h = 3.0;
stator_center_bore_d = 23.2;
tube_channel_clearance = 0.3;
rotor_plate_h = 2.5;
rotor_pin_extra_h = 0.4;
bearing_pin_diametral_clearance = 0.15;
front_cover_h = 2.8;
front_cover_center_bore_d = 18.0;
housing_outer_w = 64.0;
housing_h = bearing_h + 7.0;
tube_channel_center_z = stator_floor_h + bearing_h / 2.0;
rotor_hub_h = bearing_h + rotor_plate_h;
nema_bolt_sp = 31.0;
shaft_d = 5.2;
shaft_flat_d = 4.65;
export_part = 1; // 1=Stator Housing, 2=Rotor Carrier, 3=Front Cover
$fn = 64;
stator_inner_r = rotor_orbit_r + (bearing_od / 2.0) + pinch_gap;

module d_shaft_bore(h) {
  intersection() {
    cylinder(d = shaft_d, h = h);
    translate([-shaft_d, -shaft_d/2, -0.1])
      cube([shaft_d * 2, shaft_flat_d, h + 0.2]);
  }
}

module stator_housing() {
  difference() {
    hull() {
      for (sx = [-1, 1], sy = [-1, 1])
        translate([sx * (housing_outer_w/2 - 5), sy * (housing_outer_w/2 - 5), 0])
          cylinder(r = 5, h = housing_h);
    }
    translate([0, 0, stator_floor_h]) cylinder(r = stator_inner_r, h = housing_h);
    translate([0, 0, -1]) cylinder(d = stator_center_bore_d, h = stator_floor_h + 2.0);
    for (sx = [-1, 1]) {
      translate([sx * (stator_inner_r - tube_od/2), -housing_outer_w/2 - 1, tube_channel_center_z])
        rotate([-90, 0, 0]) cylinder(d = tube_od + tube_channel_clearance, h = housing_outer_w/2 + 2);
      translate([sx * (stator_inner_r - tube_od/2) - (tube_od*0.42), -housing_outer_w/2 - 1, tube_channel_center_z])
        cube([tube_od * 0.84, housing_outer_w/2 + 2, housing_h]);
    }
    for (sx = [-1, 1], sy = [-1, 1]) {
      translate([sx * nema_bolt_sp/2, sy * nema_bolt_sp/2, -1]) cylinder(d = 3.4, h = housing_h + 2);
      translate([sx * nema_bolt_sp/2, sy * nema_bolt_sp/2, 4.0]) cylinder(d = 6.2, h = housing_h);
      translate([sx * (housing_outer_w/2 - 4.5), sy * (housing_outer_w/2 - 4.5), stator_floor_h])
        cylinder(d = 2.8, h = housing_h);
    }
  }
}

module rotor_carrier() {
  hub_h = rotor_hub_h;
  plate_h = rotor_plate_h;
  difference() {
    union() {
      cylinder(d = rotor_hub_d, h = hub_h);
      for (i = [0 : 2]) {
        rotate([0, 0, i * 120]) hull() {
          cylinder(d = rotor_arm_center_d, h = plate_h);
          translate([rotor_orbit_r, 0, 0]) cylinder(d = bearing_id + rotor_bearing_pad_extra_d, h = plate_h);
        }
        rotate([0, 0, i * 120]) translate([rotor_orbit_r, 0, plate_h])
          cylinder(d = bearing_id - bearing_pin_diametral_clearance, h = bearing_h + rotor_pin_extra_h);
      }
    }
    translate([0, 0, -1]) d_shaft_bore(hub_h + 2);
  }
}

module front_cover() {
  cover_h = front_cover_h;
  difference() {
    hull() {
      for (sx = [-1, 1], sy = [-1, 1])
        translate([sx * (housing_outer_w/2 - 5), sy * (housing_outer_w/2 - 5), 0])
          cylinder(r = 5, h = cover_h);
    }
    translate([0, 0, -1]) cylinder(d = front_cover_center_bore_d, h = cover_h + 2);
    for (sx = [-1, 1], sy = [-1, 1])
      translate([sx * (housing_outer_w/2 - 4.5), sy * (housing_outer_w/2 - 4.5), -1])
        cylinder(d = 3.4, h = cover_h + 2);
  }
}

if (export_part == 1) {
  stator_housing();
}
else if (export_part == 2) {
  rotor_carrier();
}
else if (export_part == 3) {
  front_cover();
}
else {
  assert(false, "Unsupported export_part: choose 1 (stator), 2 (rotor), or 3 (front cover).");
}
