//
// PRELIMINARY CONCEPT ONLY — NOT FOR FABRICATION OR PROCESS USE.
//
// External manual bench support / catch tray for cassette K.
// The cradle is independent of the printer. It has no hinge, axle, motor,
// clamp, vat contact, printer datum, liquid-drain or chemical-material claim.
// Lift K out, invert it manually on the bench, then reseat it on the same
// three support pads. Never invert K while it is trapped in this tray.
//
// Dimensions below mirror the current example cassette envelope only.
// They are assumptions and must be revisited with real K geometry/hardware.
//
cassette_outer_x_mm = 90.7; // MIRRORED EXAMPLE ONLY from 70 x 50 board cassette
cassette_outer_y_mm = 70.7; // MIRRORED EXAMPLE ONLY
cassette_max_height_mm = 7.85; // MIRRORED EXAMPLE ONLY including clip envelope
cassette_frame_border_mm = 10.0; // MIRRORED CONCEPT PARAMETER
cassette_clip_downstand_mm = 2.0; // DERIVED from illustrative 2 mm clip thickness

tray_side_clearance_mm = 15.0; // ASSUMPTION around cassette envelope; not screw-head clearance
tray_wall_thickness_mm = 2.5;   // ASSUMPTION
tray_wall_height_mm = 8.0;      // ASSUMPTION; low rim leaves K edges accessible
tray_base_thickness_mm = 3.0;   // ASSUMPTION
tray_corner_radius_mm = 5.0;    // ASSUMPTION

support_pad_x_mm = 7.0;        // ASSUMPTION
support_pad_y_mm = 8.0;        // ASSUMPTION
support_rise_mm = 4.0;         // ASSUMPTION above tray floor
support_edge_inset_mm = cassette_frame_border_mm / 2;

export_part = 0; // 0=visual preview, 1=single-piece catch tray with three raised seats

$fn = 48;

tray_inner_x_mm = cassette_outer_x_mm + 2 * tray_side_clearance_mm;
tray_inner_y_mm = cassette_outer_y_mm + 2 * tray_side_clearance_mm;
tray_outer_x_mm = tray_inner_x_mm + 2 * tray_wall_thickness_mm;
tray_outer_y_mm = tray_inner_y_mm + 2 * tray_wall_thickness_mm;
tray_total_height_mm = tray_base_thickness_mm + tray_wall_height_mm;
seat_top_z_mm = tray_base_thickness_mm + support_rise_mm;

// Three support points sit on assumed perimeter-frame lands:
// two along the left rail and one along the near rail.
// Their locations intentionally avoid the current top-edge clip stations.
// They are not precision datums or anti-slip locks.
left_seat_x_mm = -cassette_outer_x_mm / 2 + support_edge_inset_mm;
left_seat_y_mm = cassette_outer_y_mm / 4;
near_seat_x_mm = cassette_outer_x_mm / 2 - 2 * cassette_frame_border_mm;
near_seat_y_mm = -cassette_outer_y_mm / 2 + support_edge_inset_mm;

assert(cassette_outer_x_mm > 0 && cassette_outer_y_mm > 0,
       "cassette envelope dimensions must be positive");
assert(cassette_max_height_mm > 0, "cassette_max_height_mm must be positive");
assert(tray_side_clearance_mm > 0, "tray clearance must be positive");
assert(tray_wall_thickness_mm > 0 && tray_wall_height_mm > 0,
       "tray wall dimensions must be positive");
assert(tray_base_thickness_mm > 0 && support_rise_mm > 0,
       "tray floor and support rise must be positive");
assert(support_pad_x_mm > 0 && support_pad_y_mm > 0,
       "support pad dimensions must be positive");
assert(tray_inner_x_mm > cassette_outer_x_mm
       && tray_inner_y_mm > cassette_outer_y_mm,
       "tray opening must exceed the cassette envelope");

// K's top retention clips point downward when the whole cassette is inverted.
// They must remain clear of the tray floor in that orientation.
inverted_clip_floor_clearance_mm = support_rise_mm - cassette_clip_downstand_mm;
assert(inverted_clip_floor_clearance_mm > 0,
       "inverted cassette clips would contact the tray floor");

// Confirm all three support patches stay inside the assumed outer frame outline.
assert(abs(left_seat_x_mm) + support_pad_x_mm / 2 <= cassette_outer_x_mm / 2,
       "left support pad exceeds the assumed cassette outline");
assert(abs(left_seat_y_mm) + support_pad_y_mm / 2 <= cassette_outer_y_mm / 2,
       "left support pad exceeds the assumed cassette outline");
assert(abs(near_seat_x_mm) + support_pad_x_mm / 2 <= cassette_outer_x_mm / 2,
       "near support pad exceeds the assumed cassette outline");
assert(abs(near_seat_y_mm) + support_pad_y_mm / 2 <= cassette_outer_y_mm / 2,
       "near support pad exceeds the assumed cassette outline");

module rounded_rectangle_2d(width, depth, radius) {
  offset(r = radius)
    square([width - 2 * radius, depth - 2 * radius], center = true);
}

module tray_floor() {
  linear_extrude(height = tray_base_thickness_mm)
    rounded_rectangle_2d(tray_outer_x_mm, tray_outer_y_mm,
                         tray_corner_radius_mm);
}

module tray_walls() {
  difference() {
    linear_extrude(height = tray_total_height_mm)
      rounded_rectangle_2d(tray_outer_x_mm, tray_outer_y_mm,
                           tray_corner_radius_mm);
    translate([0, 0, tray_base_thickness_mm - 0.01])
      linear_extrude(height = tray_wall_height_mm + 0.02)
        rounded_rectangle_2d(tray_inner_x_mm, tray_inner_y_mm,
                             max(0.5, tray_corner_radius_mm - tray_wall_thickness_mm));
  }
}

module support_pads() {
  for (y_pos = [-left_seat_y_mm, left_seat_y_mm])
    translate([left_seat_x_mm - support_pad_x_mm / 2,
               y_pos - support_pad_y_mm / 2,
               tray_base_thickness_mm])
      cube([support_pad_x_mm, support_pad_y_mm, support_rise_mm]);

  translate([near_seat_x_mm - support_pad_x_mm / 2,
             near_seat_y_mm - support_pad_y_mm / 2,
             tray_base_thickness_mm])
    cube([support_pad_x_mm, support_pad_y_mm, support_rise_mm]);
}

module catch_tray() {
  union() {
    tray_floor();
    tray_walls();
    support_pads();
  }
}

module cassette_envelope_preview() {
  // Visualization only: not a detailed or fitted reproduction of K.
  translate([-cassette_outer_x_mm / 2,
             -cassette_outer_y_mm / 2,
             seat_top_z_mm])
    color([0.62, 0.66, 0.72, 0.28])
      cube([cassette_outer_x_mm, cassette_outer_y_mm, cassette_max_height_mm]);

  // Illustrative PCB body inside the envelope, located on the example support plane.
  translate([-35.0, -25.0, seat_top_z_mm + 4.0])
    color([0.18, 0.28, 0.38, 0.40])
      cube([70.0, 50.0, 1.6]);
}

if (export_part == 0) {
  catch_tray();
  cassette_envelope_preview();
}
else if (export_part == 1) {
  catch_tray();
}
else {
  assert(false, "Unsupported export_part: choose 0 (preview) or 1 (catch tray).");
}
