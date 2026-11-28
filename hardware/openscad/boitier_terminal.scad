largeur_ext_mm = 260;
profondeur_ext_mm = 180;
hauteur_ext_mm = 60;
epaisseur_mm = 3;
jeu_fixation_mm = 10;
entraxex_pi_mm = 58;
entrazey_pi_mm = 49;
d_trou_pi_mm = 2.5;
nb_fentes = 10;
largeur_fente_mm = 8;
epaisseur_fente_mm = 4;
hauteur_fente_mm = 24;
d_trou_vis_mm = 3;

module coque() {
    difference() {
        cube([largeur_ext_mm, profondeur_ext_mm, hauteur_ext_mm]);
        translate([epaisseur_mm, epaisseur_mm, epaisseur_mm])
            cube([
                largeur_ext_mm - 2 * epaisseur_mm,
                profondeur_ext_mm - 2 * epaisseur_mm,
                hauteur_ext_mm - epaisseur_mm,
            ]);
    }
}

module fentes_dessus() {
    pas = (largeur_ext_mm - 2 * epaisseur_mm - 20) / (nb_fentes - 1);
    for (i = [0 : nb_fentes - 1]) {
        translate([
            epaisseur_mm + 10 + i * pas,
            profondeur_ext_mm / 2 - epaisseur_fente_mm / 2,
            hauteur_ext_mm - epaisseur_mm - 1,
        ])
            cube([largeur_fente_mm, epaisseur_fente_mm, epaisseur_mm + 2]);
    }
}

module trous_pi() {
    for (dx = [0, entraxex_pi_mm], dy = [0, entrazey_pi_mm]) {
        translate([
            epaisseur_mm + jeu_fixation_mm + dx,
            epaisseur_mm + jeu_fixation_mm + dy,
            -1,
        ])
            cylinder(h = epaisseur_mm + 2, d = d_trou_pi_mm, $fn = 24);
    }
}

module sortie_cable() {
    translate([largeur_ext_mm / 2 - 15, profondeur_ext_mm - epaisseur_mm - 1, epaisseur_mm + 5])
        cube([30, epaisseur_mm + 2, 14]);
}

module couvercle() {
    difference() {
        cube([largeur_ext_mm, profondeur_ext_mm, epaisseur_mm]);
        for (dx = [epaisseur_mm + 5, largeur_ext_mm - epaisseur_mm - 5],
             dy = [epaisseur_mm + 5, profondeur_ext_mm - epaisseur_mm - 5]) {
            translate([dx, dy, -1])
                cylinder(h = epaisseur_mm + 2, d = d_trou_vis_mm, $fn = 24);
        }
    }
}

difference() {
    coque();
    fentes_dessus();
    trous_pi();
    sortie_cable();
}

translate([0, 0, hauteur_ext_mm + 4])
    couvercle();
