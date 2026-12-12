// NON-FABRICATION REFERENCE GEOMETRY ONLY.
// Each export is in its own local frame. No printer-relative transforms are known.
// Marker thickness is a graphics aid, NOT a physical feature or tolerance.
printer_length_mm = 260.0;
printer_width_mm = 268.0;
printer_height_mm = 451.5;
lcd_active_x_mm = 153.36;
lcd_active_y_mm = 77.76;
build_volume_x_mm = 153.36;
build_volume_y_mm = 77.76;
build_volume_z_mm = 165.0;
marker_width_mm = 0.6; // Visualization-only wireframe strut width.
export_part = 0;       // 0=external envelope; 1=LCD active-area outline; 2=build-volume envelope.

module wire_box(size, edge) {
  union() {
    for (y = [0, size[1] - edge], z = [0, size[2] - edge])
      translate([0, y, z]) cube([size[0], edge, edge]);
    for (x = [0, size[0] - edge], z = [0, size[2] - edge])
      translate([x, 0, z]) cube([edge, size[1], edge]);
    for (x = [0, size[0] - edge], y = [0, size[1] - edge])
      translate([x, y, 0]) cube([edge, edge, size[2]]);
  }
}

module active_area_outline(width, height, edge) {
  union() {
    translate([-width/2, -height/2, 0]) cube([width, edge, edge]);
    translate([-width/2, height/2-edge, 0]) cube([width, edge, edge]);
    translate([-width/2, -height/2, 0]) cube([edge, height, edge]);
    translate([width/2-edge, -height/2, 0]) cube([edge, height, edge]);
  }
}

if (export_part == 0) {
  // Local E plotting frame; origin at one bounding-box corner only.
  // This is NOT a physical chassis datum and has no pose relative to the printer.
  // X/Y/Z follow the published dimension order as a local plotting convention.
  wire_box([printer_length_mm, printer_width_mm, printer_height_mm], marker_width_mm);
}
else if (export_part == 1) {
  // Local L0 plotting frame; origin at nominal raster-derived active-area centre.
  // This is NOT the measured physical L frame or the LCD glass outline.
  active_area_outline(lcd_active_x_mm, lcd_active_y_mm, marker_width_mm);
}
else if (export_part == 2) {
  // Local BV plotting frame: XY-centred at its base. NOT positioned relative to E or L0.
  translate([-build_volume_x_mm/2, -build_volume_y_mm/2, 0])
    wire_box([build_volume_x_mm, build_volume_y_mm, build_volume_z_mm], marker_width_mm);
}
else {
  assert(false, "Unsupported export_part: choose 0 (chassis envelope), 1 (LCD active area), or 2 (build volume).");
}
