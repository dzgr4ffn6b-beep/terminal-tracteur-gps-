largeur_mm = 120;
profondeur_mm = 80;
hauteur_mm = 40;
epaisseur_mm = 2.5;
n_passes_cables = 10;
d_passe_cable_mm = 7;

module caisse() {
    difference() {
        cube([largeur_mm, profondeur_mm, hauteur_mm]);
        translate([epaisseur_mm, epaisseur_mm, epaisseur_mm])
            cube([
                largeur_mm - 2 * epaisseur_mm,
                profondeur_mm - 2 * epaisseur_mm,
                hauteur_mm,
            ]);
    }
}

module trous_passe_cables() {
    pas = (largeur_mm - 2 * epaisseur_mm - 16) / (n_passes_cables - 1);
    for (i = [0 : n_passes_cables - 1]) {
        translate([
            epaisseur_mm + 8 + i * pas,
            profondeur_mm - epaisseur_mm / 2,
            hauteur_mm / 2,
        ])
            rotate([90, 0, 0])
                cylinder(h = epaisseur_mm + 2, d = d_passe_cable_mm, $fn = 24);
    }
}

module trous_fixation() {
    for (dx = [epaisseur_mm + 5, largeur_mm - epaisseur_mm - 5],
         dy = [epaisseur_mm + 5, profondeur_mm - epaisseur_mm - 5]) {
        translate([dx, dy, -1])
            cylinder(h = epaisseur_mm + 2, d = 3, $fn = 24);
    }
}

difference() {
    caisse();
    trous_passe_cables();
    trous_fixation();
}
