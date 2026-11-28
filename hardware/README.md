# Matériel / câblage

Ce répertoire accueillera les schémas (KiCad) du faisceau cabine et du boîtier
relais. En attendant, toute la documentation de câblage est dans :

## Pièces imprimables en 3D (`openscad/`)

Modèles paramétriques OpenSCAD prêts à imprimer (PETG/ASA) :

- `openscad/boitier_terminal.scad` — boîtier du terminal (Pi + écran), fentes d'aération, trous de fixation Pi 4 (58 × 49 mm), couvercle vissé
- `openscad/support_ecran.scad` — platine VESA 75/100 + logement rotule RAM 1 pouce
- `openscad/boitier_relais.scad` — boîtier de la carte relais 8 canaux, perçages passe-câbles PG7 en façade
- `openscad/support_antenne.scad` — support d'antenne GPS avec logement d'aimant Ø 20 × 5 mm

Matériaux, réglages d'impression et consignes de sécurité : [docs/impression-3d.md](../docs/impression-3d.md).

- [docs/materiel.md](../docs/materiel.md) — liste de matériel (BOM)
- [docs/cablage.md](../docs/cablage.md) — prise arrière ISO 11783-2, CAN 250 kbit/s, SocketCAN
- [docs/retrofit-sulky.md](../docs/retrofit-sulky.md) — électrovannes 12 V, relais, sécurité

Récapitulatif des connexions physiques :

```
Batterie 12 V ──fusible 30 A──► +30 (broche 3 prise arrière)
Contact (borne 15) ──fusible 10 A──► ECU_PWR (broche 4)
Masse châssis ──► broches 1/2
CAN HAT (MCP2515) CAN_H/CAN_L ──paire torsadée──► broches 8/9 (+ 120 Ω en bout de bus si besoin)

GPIO du Pi ──► carte relais 12 V opto ──► fusible 2 A ──► électrovanne 12 V ──► masse
             (diode 1N4007 en parallèle de chaque électrovanne)
```
