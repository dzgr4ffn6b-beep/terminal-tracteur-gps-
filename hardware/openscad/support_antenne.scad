base_d_mm = 80;
base_h_mm = 8;
aimant_d_mm = 20;
aimant_h_mm = 5;
mat_d_mm = 12;
mat_h_mm = 60;
d_cable_mm = 4;

module support() {
    difference() {
        union() {
            cylinder(h = base_h_mm, d = base_d_mm, $fn = 64);
            translate([0, 0, base_h_mm])
                cylinder(h = mat_h_mm, d = mat_d_mm, $fn = 32);
        }
        translate([0, 0, base_h_mm - aimant_h_mm])
            cylinder(h = aimant_h_mm + 1, d = aimant_d_mm + 0.4, $fn = 32);
        translate([0, 0, -1])
            cylinder(h = base_h_mm + mat_h_mm + 2, d = d_cable_mm, $fn = 24);
    }
}

support();
