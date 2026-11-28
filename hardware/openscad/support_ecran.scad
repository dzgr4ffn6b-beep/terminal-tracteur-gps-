plate_mm = 100;
epaisseur_mm = 6;
esa_vesa_mm = 75;
d_trou_vesa_mm = 4.5;
d_rotule_mm = 26;

module platine() {
    difference() {
        cube([plate_mm, plate_mm, epaisseur_mm]);
        for (dx = [(plate_mm - esa_vesa_mm) / 2, (plate_mm + esa_vesa_mm) / 2],
             dy = [(plate_mm - esa_vesa_mm) / 2, (plate_mm + esa_vesa_mm) / 2]) {
            translate([dx, dy, -1])
                cylinder(h = epaisseur_mm + 2, d = d_trou_vesa_mm, $fn = 24);
        }
        translate([plate_mm / 2, plate_mm / 2, -1])
            cylinder(h = epaisseur_mm + 2, d = d_rotule_mm, $fn = 48);
    }
}

platine();
