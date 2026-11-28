# Impression 3D des pièces du terminal

La plupart des pièces plastiques du projet sont imprimables. Les modèles paramétriques
sont dans `hardware/openscad/` (fichiers OpenSCAD en texte : ajuster les cotes à ton
matériel avant d'exporter en STL).

## Pièces imprimables

| Pièce | Fichier | Matériau conseillé | Filament estimé | Remarques |
|---|---|---|---|---|
| Boîtier du terminal (Pi + écran) | `hardware/openscad/boitier_terminal.scad` | PETG, ASA mieux | ~250 g | fentes d'aération intégrées, trous de fixation Pi 4 (entraxe 58 × 49 mm), couvercle vissé |
| Platine support d'écran | `hardware/openscad/support_ecran.scad` | PETG / ASA | ~120 g | VESA 75/100 mm + logement rotule RAM 1 pouce |
| Boîtier carte relais 8 canaux | `hardware/openscad/boitier_relais.scad` | PETG | ~150 g | perçages passe-câbles Ø 7 mm (PG7) sur la façade |
| Support antenne GPS (toit cabine) | `hardware/openscad/support_antenne.scad` | ASA (extérieur, UV) | ~80 g | logement aimant Ø 20 × 5 mm + trou de passage de câble |
| Passe-câbles, clips, entretoises | à modéliser selon besoin | PETG | — | — |

## Réglages d'impression

- Couche 0,2 mm ; 3 parois ; remplissage 30–40 % ; brim conseillé pour l'ASA.
- Tolérances : les trous de vis (M3/M4) et le logement d'aimant comportent déjà
  +0,2 à +0,4 mm de jeu ; ajuster si ton imprimante est très juste.
- **Chaleur en cabine** : derrière une vitre au soleil, l'habitacle dépasse
  facilement 50–60 °C. **Jamais de PLA** (ramollit vers 55–60 °C) : utiliser
  **PETG** au minimum, **ASA** recommandé (chaleur + UV). Le PETG suffit pour
  les pièces à l'ombre (boîtier relais sous le tableau de bord).

## Sécurité

Les pièces imprimées servent uniquement au **boîtier, aux fixations et au
cheminement des câbles**. Ne jamais utiliser de plastique imprimé sur une ligne
**hydraulique sous pression** (raccords, distributeurs, électrovannes) : rester
sur laiton/acier pour tout ce qui tient la pression.

## Économie réalisée

En imprimant boîtier, support d'écran, boîtier relais, support d'antenne et
passe-câbles : environ **60–90 €** économisés sur la BOM
(voir [docs/materiel.md](materiel.md)).
