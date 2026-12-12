//
// PRELIMINARY CONCEPT ONLY — NOT FOR FABRICATION OR PRINTER INSTALLATION.
//
// Parametric PCB carrier cassette K for architecture exploration.
// All dimensions are millimetres.
//
// The 70 x 50 mm example board outline is inherited from the earlier
// exploratory flipper design input; it is NOT an identified project PCB.
// The 1.6 mm board thickness and every fit/clearance/clip value below are
// illustrative inputs only. Replace them from a controlled PCB drawing and
// bench design review before producing manufacturing files.
//
// No Mars 5 Ultra build-plate adapter, vat interface, carriage interface,
// Z offset, dynamic clearance, load rating, or printer-relative transform
// is modelled here. The printer-side adapter deliberately remains abstract.

board_width_mm = 70.0;       // EXAMPLE ONLY; inherited concept envelope
board_height_mm = 50.0;      // EXAMPLE ONLY; inherited concept envelope
board_thickness_mm = 1.6;    // ILLUSTRATIVE ONLY; not actual board stack data

board_xy_clearance_mm = 0.35; // ASSUMPTION; cassette wall-to-board gap
edge_keepout_mm = 5.0;        // ASSUMPTION; requires actual copper/component drawing
frame_border_mm = 10.0;       // CONCEPT PARAMETER
frame_base_thickness_mm = 4.0;
frame_corner_radius_mm = 4.0;

support_overlap_mm = 6.0;     // ASSUMPTION; underside support shelf intrusion
support_pad_width_mm = 8.0;   // CONCEPT PARAMETER
support_pad_near_inset_mm = 7.0;

datum_contact_width_mm = 5.0; // CONCEPT PARAMETER; B/B/C fixed stop blocks
clip_lip_mm = 1.5;             // ASSUMPTION; clip overlap into edge keepout
clip_width_mm = 10.0;
clip_fastener_hole_d_mm = 3.2; // PLACEHOLDER ONLY; no fastener/thread selected
pusher_bore_d_mm = 3.2; // PLACEHOLDER ONLY; unthreaded coaxial adjuster-access bore
// Guideway clearances are ASSUMPTIONS, not tolerance specifications.
pusher_guide_clearance_mm = 0.20;
pusher_keyway_clearance_mm = 0.15;
pusher_face_aperture_clearance_mm = 0.20; // XY clearance around the contact face
pusher_face_aperture_clearance_z_mm = 0.05; // ASSUMPTION; independent vertical clearance
// Replaceable shoe profile dimensions are ASSUMPTIONS, not fit dimensions.
pusher_shoe_face_length_mm = 6.5;
pusher_shoe_face_thickness_mm = 0.9;
pusher_shoe_face_height_mm = 0.8;
pusher_shoe_body_length_mm = 7.5;
pusher_shoe_body_width_mm = 4.6;
pusher_shoe_body_height_mm = 1.2;
pusher_shoe_body_drop_mm = 0.60; // ASSUMPTION; guide body below PCB mid-thickness
pusher_guide_top_web_min_mm = 0.55; // ASSUMPTION; governing face-aperture roof guard, not a strength criterion
pusher_guide_floor_web_min_mm = 2.00; // ASSUMPTION; geometry guard, not a strength criterion
pusher_shoe_min_face_body_overlap_mm = 0.20; // ASSUMPTION; maintain a connected shoe
pusher_shoe_key_width_mm = 0.65;  // key rib height along Z
pusher_shoe_key_height_mm = 0.25; // projection beyond the +Y body side
pusher_shoe_body_overlap_mm = 0.2;
// Keep clip fastener stations away from the lateral pusher axes.
// Fractions are layout assumptions, checked below against the pusher bore envelope.
right_clip_station_y_mm = board_height_mm * 0.4;
far_clip_station_x_mm = -board_width_mm / 3;
clip_vertical_gap_mm = 0.25;   // ASSUMPTION; retention play, not clamp preload
clip_thickness_mm = 2.0;

export_part = 0; // 0=exploded preview, 1=frame, 2=retention clips, 3=pusher shoe profiles

$fn = 48;

inner_opening_x = board_width_mm + 2 * board_xy_clearance_mm;
inner_opening_y = board_height_mm + 2 * board_xy_clearance_mm;
outer_x = inner_opening_x + 2 * frame_border_mm;
outer_y = inner_opening_y + 2 * frame_border_mm;
board_support_z = frame_base_thickness_mm;
board_top_z = board_support_z + board_thickness_mm;
rail_top_z = board_top_z + clip_vertical_gap_mm;
// Blind guide-end wall reserved for the unthreaded adjuster-access placeholder.
pusher_guide_rear_wall_mm = frame_border_mm + pusher_shoe_body_overlap_mm
                            - pusher_shoe_body_length_mm - pusher_guide_clearance_mm;
pusher_board_mid_z = board_support_z + board_thickness_mm / 2;
pusher_guide_body_mid_z = pusher_board_mid_z - pusher_shoe_body_drop_mm;
pusher_guide_body_top_web_mm = rail_top_z
                                - (pusher_guide_body_mid_z
                                   + pusher_shoe_body_height_mm / 2
                                   + pusher_guide_clearance_mm);
pusher_face_aperture_top_web_mm = rail_top_z
                                  - (pusher_board_mid_z
                                     + pusher_shoe_face_height_mm / 2
                                     + pusher_face_aperture_clearance_z_mm);
pusher_guide_top_web_mm = min(pusher_guide_body_top_web_mm,
                              pusher_face_aperture_top_web_mm);
pusher_guide_floor_web_mm = pusher_guide_body_mid_z
                            - pusher_shoe_body_height_mm / 2
                            - pusher_guide_clearance_mm;
pusher_shoe_face_body_overlap_mm = pusher_guide_body_mid_z
                                   + pusher_shoe_body_height_mm / 2
                                   - (pusher_board_mid_z
                                      - pusher_shoe_face_height_mm / 2);
rail_height = rail_top_z;

assert(board_width_mm > 2 * edge_keepout_mm,
       "board_width_mm must leave a positive active area after edge keepout");
assert(board_height_mm > 2 * edge_keepout_mm,
       "board_height_mm must leave a positive active area after edge keepout");
assert(board_thickness_mm > 0, "board_thickness_mm must be positive");
assert(board_xy_clearance_mm >= 0, "board_xy_clearance_mm cannot be negative");
assert(frame_border_mm > clip_fastener_hole_d_mm,
       "frame_border_mm must exceed the placeholder clip-hole diameter");
assert(frame_base_thickness_mm > 0, "frame_base_thickness_mm must be positive");
assert(support_overlap_mm > 0 && support_pad_width_mm > 0,
       "support shelf dimensions must be positive");
assert(clip_lip_mm > 0 && clip_lip_mm <= edge_keepout_mm,
       "clip_lip_mm must remain within the declared edge keepout");
assert(pusher_bore_d_mm > 0, "pusher_bore_d_mm must be positive");
assert(pusher_shoe_face_length_mm > pusher_shoe_body_width_mm,
       "pusher shoe face should extend beyond the body width");
assert(pusher_shoe_face_thickness_mm > 0 && pusher_shoe_face_height_mm > 0,
       "pusher shoe face dimensions must be positive");
assert(pusher_shoe_face_height_mm <= board_thickness_mm,
       "pusher shoe face cannot exceed the illustrative board thickness");
assert(pusher_shoe_body_length_mm > 0 && pusher_shoe_body_width_mm > 0
       && pusher_shoe_body_height_mm > 0,
       "pusher shoe body dimensions must be positive");
assert(pusher_shoe_key_width_mm > 0 && pusher_shoe_key_height_mm > 0,
       "pusher shoe key dimensions must be positive");
assert(pusher_guide_clearance_mm > 0 && pusher_keyway_clearance_mm > 0
       && pusher_face_aperture_clearance_mm > 0
       && pusher_face_aperture_clearance_z_mm >= 0,
       "guide and XY clearances must be positive; face-aperture Z clearance cannot be negative");
assert(pusher_guide_rear_wall_mm > 0,
       "pusher guide must leave a positive rear wall for the unthreaded access bore");
assert(pusher_guide_top_web_mm >= pusher_guide_top_web_min_mm,
       "pusher guide roof ligament is below the illustrative minimum geometry guard");
assert(pusher_guide_floor_web_mm >= pusher_guide_floor_web_min_mm,
       "pusher guide floor ligament is below the illustrative minimum geometry guard");
assert(pusher_shoe_body_drop_mm >= 0,
       "pusher shoe body drop cannot be negative");
assert(pusher_shoe_face_body_overlap_mm >= pusher_shoe_min_face_body_overlap_mm,
       "pusher shoe face must overlap the lowered slider body by the minimum illustrative amount");
assert(pusher_shoe_key_width_mm + 2 * pusher_keyway_clearance_mm
       <= pusher_shoe_body_height_mm + 2 * pusher_guide_clearance_mm,
       "lateral keyway must fit within the guided shoe body's vertical envelope");
assert(pusher_shoe_body_overlap_mm > 0
       && pusher_shoe_body_overlap_mm < pusher_shoe_body_length_mm,
       "pusher shoe body overlap must be positive and shorter than the body");
assert(abs(right_clip_station_y_mm - board_height_mm / 4)
       > clip_width_mm / 2 + pusher_bore_d_mm / 2,
       "right-edge clip footprint overlaps a B-edge pusher axis");
assert(abs(far_clip_station_x_mm)
       > clip_width_mm / 2 + pusher_bore_d_mm / 2,
       "far-edge clip footprint overlaps the C-edge pusher axis");
assert(clip_vertical_gap_mm >= 0, "clip_vertical_gap_mm cannot be negative");
assert(clip_thickness_mm > 0, "clip_thickness_mm must be positive");

module rounded_rectangle_2d(width, depth, radius) {
  offset(r = radius)
    square([width - 2 * radius, depth - 2 * radius], center = true);
}

module pusher_guide_axis_x(edge_coordinate, edge_centre) {
  // Open-entry slider path in the cassette rail; it does not axially retain the shoe.
  z_mid = pusher_board_mid_z;
  guide_z_mid = pusher_guide_body_mid_z;
  body_start_x = edge_coordinate + board_xy_clearance_mm
                 - pusher_shoe_body_overlap_mm;
  body_end_x = body_start_x + pusher_shoe_body_length_mm;
  guide_start_x = body_start_x - pusher_guide_clearance_mm;
  guide_end_x = body_end_x + pusher_guide_clearance_mm;
  wall_outer_x = edge_coordinate + board_xy_clearance_mm + frame_border_mm;
  guide_length_x = guide_end_x - guide_start_x;

  union() {
    // Main rectangular slider passage.
    translate([guide_start_x,
               edge_centre - pusher_shoe_body_width_mm / 2
               - pusher_guide_clearance_mm,
               guide_z_mid - pusher_shoe_body_height_mm / 2
               - pusher_guide_clearance_mm])
      cube([guide_length_x,
            pusher_shoe_body_width_mm + 2 * pusher_guide_clearance_mm,
            pusher_shoe_body_height_mm + 2 * pusher_guide_clearance_mm]);

    // Asymmetric lateral keyway, matching the shoe rib on its +Y side.
    translate([guide_start_x,
               edge_centre + pusher_shoe_body_width_mm / 2
               - pusher_keyway_clearance_mm,
               guide_z_mid - pusher_shoe_key_width_mm / 2
               - pusher_keyway_clearance_mm])
      cube([guide_length_x,
            pusher_shoe_key_height_mm + 2 * pusher_keyway_clearance_mm,
            pusher_shoe_key_width_mm + 2 * pusher_keyway_clearance_mm]);

    // Wider opening at the board edge for the shallow contact face.
    translate([edge_coordinate + board_xy_clearance_mm - 0.1,
               edge_centre - pusher_shoe_face_length_mm / 2
               - pusher_face_aperture_clearance_mm,
               z_mid - pusher_shoe_face_height_mm / 2
               - pusher_face_aperture_clearance_z_mm])
      cube([pusher_shoe_face_thickness_mm
            + pusher_face_aperture_clearance_mm + 0.2,
            pusher_shoe_face_length_mm
            + 2 * pusher_face_aperture_clearance_mm,
            pusher_shoe_face_height_mm
            + 2 * pusher_face_aperture_clearance_z_mm]);

    // Unthreaded access through the blind end wall; 3.2 mm is a placeholder.
    translate([guide_end_x - 0.1, edge_centre, guide_z_mid])
      rotate([0, 90, 0])
        cylinder(d = pusher_bore_d_mm,
                 h = wall_outer_x - guide_end_x + 0.2);
  }
}

module frame_ring() {
  difference() {
    linear_extrude(height = rail_height)
      rounded_rectangle_2d(outer_x, outer_y, frame_corner_radius_mm);
    translate([0, 0, -0.1])
      linear_extrude(height = rail_height + 0.2)
        rounded_rectangle_2d(inner_opening_x, inner_opening_y,
                             min(frame_corner_radius_mm, 2.0));

    // Three vertical placeholder holes for removable edge-retention clips.
    // Hole diameter is illustrative and no screw/nut/thread system is chosen.
    for (y_pos = [-right_clip_station_y_mm, right_clip_station_y_mm])
      translate([board_width_mm / 2 + board_xy_clearance_mm
                 + frame_border_mm * 0.65,
                 y_pos, -0.1])
        cylinder(d = clip_fastener_hole_d_mm, h = rail_height + 0.2);

    translate([far_clip_station_x_mm,
               board_height_mm / 2 + board_xy_clearance_mm
               + frame_border_mm * 0.65, -0.1])
      cylinder(d = clip_fastener_hole_d_mm, h = rail_height + 0.2);

    // Two guided B shoes push toward the left datum from the right rail.
    for (y_pos = [-board_height_mm / 4, board_height_mm / 4])
      pusher_guide_axis_x(board_width_mm / 2, y_pos);

    // One guided C shoe pushes toward the near datum from the far rail.
    rotate([0, 0, 90])
      pusher_guide_axis_x(board_height_mm / 2, 0);
  }
}

module three_datum_support_shelves() {
  // Datum A: three separated underside support lands.
  // The shelves overlap the perimeter ring by 0.5 mm so they form one body.
  shelf_start_x = -board_width_mm / 2 - board_xy_clearance_mm - 0.5;
  shelf_length_x = board_xy_clearance_mm + support_overlap_mm + 0.5;
  shelf_start_y = -board_height_mm / 2 - board_xy_clearance_mm - 0.5;
  shelf_length_y = board_xy_clearance_mm + support_overlap_mm + 0.5;

  union() {
    // A1: near-left
    translate([shelf_start_x,
               -board_height_mm / 2 + support_pad_near_inset_mm
               - support_pad_width_mm / 2, 0])
      cube([shelf_length_x, support_pad_width_mm, frame_base_thickness_mm]);

    // A2: near-right
    translate([board_width_mm / 2 - support_overlap_mm,
               -board_height_mm / 2 + support_pad_near_inset_mm
               - support_pad_width_mm / 2, 0])
      cube([shelf_length_x, support_pad_width_mm, frame_base_thickness_mm]);

    // A3: far-centre
    translate([-support_pad_width_mm / 2,
               board_height_mm / 2 - support_overlap_mm, 0])
      cube([support_pad_width_mm, shelf_length_y, frame_base_thickness_mm]);
  }
}

module fixed_datum_stops() {
  // Datum B: two fixed edge contacts along the left board edge.
  // Datum C: one fixed end contact on the near board edge.
  // These are conceptual shoulders, not measured datum hardware.
  stop_height = board_thickness_mm + 0.3;
  stop_width = datum_contact_width_mm;
  inner_x = -board_width_mm / 2 - board_xy_clearance_mm;
  inner_y = -board_height_mm / 2 - board_xy_clearance_mm;

  union() {
    for (y_pos = [-board_height_mm / 4, board_height_mm / 4])
      translate([inner_x - 0.5,
                 y_pos - stop_width / 2,
                 frame_base_thickness_mm])
        cube([board_xy_clearance_mm + 0.5, stop_width, stop_height]);

    translate([-stop_width / 2,
               inner_y - 0.5,
               frame_base_thickness_mm])
      cube([stop_width, board_xy_clearance_mm + 0.5, stop_height]);
  }
}

module cassette_frame() {
  union() {
    frame_ring();
    three_datum_support_shelves();
    fixed_datum_stops();
  }
}

module right_edge_clip(y_pos) {
  difference() {
    translate([board_width_mm / 2 - clip_lip_mm,
               y_pos - clip_width_mm / 2,
               rail_top_z])
      cube([board_xy_clearance_mm + frame_border_mm + clip_lip_mm,
            clip_width_mm, clip_thickness_mm]);
    translate([board_width_mm / 2 + board_xy_clearance_mm
               + frame_border_mm * 0.65,
               y_pos, rail_top_z - 0.1])
      cylinder(d = clip_fastener_hole_d_mm, h = clip_thickness_mm + 0.2);
  }
}

module far_edge_clip() {
  difference() {
    translate([far_clip_station_x_mm - clip_width_mm / 2,
               board_height_mm / 2 - clip_lip_mm,
               rail_top_z])
      cube([clip_width_mm,
            board_xy_clearance_mm + frame_border_mm + clip_lip_mm,
            clip_thickness_mm]);
    translate([far_clip_station_x_mm,
               board_height_mm / 2 + board_xy_clearance_mm
               + frame_border_mm * 0.65,
               rail_top_z - 0.1])
      cylinder(d = clip_fastener_hole_d_mm, h = clip_thickness_mm + 0.2);
  }
}

module retention_clip_set() {
  right_edge_clip(-right_clip_station_y_mm);
  right_edge_clip(right_clip_station_y_mm);
  far_edge_clip();
}

module pusher_shoe_axis_x(edge_coordinate, edge_centre) {
  // Replaceable body/key profile matched to the frame open-entry guideway.
  // No adjuster screw or axial capture/retainer is modeled, so this part
  // remains exploded from K in the assembly preview.
  z_mid = pusher_board_mid_z;
  guide_z_mid = pusher_guide_body_mid_z;
  body_start_x = edge_coordinate + board_xy_clearance_mm - pusher_shoe_body_overlap_mm;

  union() {
    // Slider body and key sit below board mid-thickness; the contact face stays centred.
    translate([body_start_x,
               edge_centre - pusher_shoe_body_width_mm / 2,
               guide_z_mid - pusher_shoe_body_height_mm / 2])
      cube([pusher_shoe_body_length_mm,
            pusher_shoe_body_width_mm,
            pusher_shoe_body_height_mm]);

    // Side key rib controls rotation while preserving vertical roof clearance.
    translate([body_start_x + 0.4,
               edge_centre + pusher_shoe_body_width_mm / 2,
               guide_z_mid - pusher_shoe_key_width_mm / 2])
      cube([pusher_shoe_body_length_mm - 0.8,
            pusher_shoe_key_height_mm,
            pusher_shoe_key_width_mm]);

    // Broad, shallow board-edge face: no material/contact-force model.
    translate([edge_coordinate + pusher_shoe_face_thickness_mm / 2,
               edge_centre,
               z_mid - pusher_shoe_face_height_mm / 2])
      linear_extrude(height = pusher_shoe_face_height_mm)
        rounded_rectangle_2d(pusher_shoe_face_thickness_mm,
                             pusher_shoe_face_length_mm,
                             min(0.35, pusher_shoe_face_thickness_mm / 3));
  }
}

module pusher_shoe_set() {
  // Two B-edge shoes push toward the left datum; the C shoe pushes toward
  // the near datum. These are three independent parts, not an assembled fit.
  pusher_shoe_axis_x(board_width_mm / 2, -board_height_mm / 4);
  pusher_shoe_axis_x(board_width_mm / 2,  board_height_mm / 4);
  rotate([0, 0, 90])
    pusher_shoe_axis_x(board_height_mm / 2, 0);
}

module board_placeholder() {
  // Visualization only. The real PCB outline, thickness, copper keepouts,
  // edge plating, components and flatness must replace these example values.
  color([0.20, 0.24, 0.29, 0.72])
    translate([-board_width_mm / 2, -board_height_mm / 2, board_support_z])
      cube([board_width_mm, board_height_mm, board_thickness_mm]);
}

module assembly_preview() {
  color([0.75, 0.78, 0.82]) cassette_frame();
  board_placeholder();
  color([0.90, 0.62, 0.18]) retention_clip_set();
  // Exploded callout only: shoe profiles are offset clear of cassette K.
  translate([outer_x / 2 + 18, 0, 0])
    color([0.65, 0.67, 0.70]) pusher_shoe_set();
}

if (export_part == 0) {
  assembly_preview();
}
else if (export_part == 1) {
  cassette_frame();
}
else if (export_part == 2) {
  retention_clip_set();
}
else if (export_part == 3) {
  pusher_shoe_set();
}
else {
  assert(false, "Unsupported export_part: choose 0 (preview), 1 (frame), 2 (retention clips), or 3 (pusher shoes).");
}
