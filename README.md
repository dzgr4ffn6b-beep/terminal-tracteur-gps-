# terminal-tracteur-gps-

Terminal tactile **DIY** pour tracteurs agricoles (ex. **Fiat série 90**) :

- **Guidage GPS** : ligne AB, erreur transversale (XTE), estimation du numéro de passe, récepteur RTK (u-blox F9P + corrections NTRIP) pour une précision centimétrique.
- **Coupure de tronçons automatique** : selon la zone déjà travaillée (recouvrement) — utile pour la **herse (dragueuse) de 12 m** en 6 tronçons.
- **Jalonnage (tramline)** : fermeture automatique des tronçons du **semoir Sulky** sur les passes de jalonnage (ex. 1 passe sur 8, voies espacées de 24 m).
- **Bus ISOBUS** : interface VT + Task Controller (ISO 11783-10) sur `can0` à 250 kbit/s pour les outils ISOBUS, plus un **retrofit par relais/électrovannes** pour commander directement un outil non ISOBUS comme le Sulky en hydraulique manuelle.

## ⚠️ Sécurité

Ce projet pilote des fonctions hydrauliques et de semis sur du matériel agricole.
Testez toujours à l'arrêt, moteur coupé, hydraulique dépressurisé, avant tout essai
au champ. Prévoyez un **interrupteur manuel de reprise en main** en cabine et un arrêt
d'urgence qui coupe toutes les sorties. Les prix et montages indiqués sont indicatifs :
validez-les sur votre machine.

## Architecture rapide

```
GPS (NMEA/RTCM) ──► NmeaParser ──► Fix ──► TerminalCore.on_fix()
                                                  │  (coordonnées locales m, cap)
                                                  ▼
                              Guidance (ligne AB, XTE, n° de passe)
                                                  │
                              SectionController (états des tronçons :
                              recouvrement + tramline + manuel + master)
                                                  │
                              ┌───────────────────┴───────────────────┐
                              ▼                                       ▼
                    IsobusAdapter (VT/TC, mock en dev)      SectionRetrofit → relais GPIO → électrovannes
                              │                                       │
                              └──────────────► UI tactile Qt/QML (PySide6) ◄┘
```

Le cœur (`geo`, `guidance`, `coverage`, `sections`, `tramline`, `gps`) est en Python
pur, testé unitairement **sans aucun matériel**.

## Démarrage rapide (simulation, sans matériel)

```bash
pip install PySide6
PYTHONPATH=src python3 -m tracteur_terminal.ui.main --simulation
```

Un GPS simulé fait avancer le tracteur sur des passes parallèles : la carte montre la
zone travaillée, la barre de tronçons change de couleur, et le jalonnage se déclenche
toutes les 8 passes.

## Tests

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
```

## Structure du dépôt

```
profiles/                 profils TOML : tracteur Fiat 90, semoir Sulky, herse 12 m
src/tracteur_terminal/    package Python
  geo.py                  coordonnées locales (m), XTE, caps
  guidance.py             ligne AB, numéro de passe
  coverage.py             grille des zones déjà travaillées
  sections.py             outil, tronçons, contrôleur de coupure
  tramline.py             motif de jalonnage (passes et voies)
  gps.py                  parsing NMEA (GGA/RMC/VTG/GSA)
  rtk.py                  client NTRIP (corrections RTK)
  hardware.py             canaux de sortie (GPIO sysfs, simulation)
  retrofit.py             pilotage des relais par tronçon
  isobus/                 adaptateur ISOBUS (interface + mock + CAN brut)
  core.py                 orchestration : fix GPS → états des tronçons
  sim.py                  source GPS simulée
  ui/                     UI tactile PySide6/QML + backend
tests/                    tests unitaires (stdlib unittest)
docs/                     architecture, matériel, câblage, retrofit, installation, ISOBUS
deploy/                   service systemd + script de montée de can0
hardware/                 notes de câblage (schémas à venir)
```

## Documentation détaillée

- [Architecture logicielle](docs/architecture.md)
- [Liste de matériel (BOM)](docs/materiel.md)
- [Câblage : prise arrière ISO 11783-2, CAN 250 kbit/s](docs/cablage.md)
- [Retrofit du semoir Sulky (commande hydraulique → électrovannes)](docs/retrofit-sulky.md)
- [Installation sur Raspberry Pi](docs/installation.md)
- [ISOBUS : état actuel et intégration d'une vraie pile ISO 11783-10](docs/isobus.md)
- [Impression 3D des pièces (boîtier, supports, boîtier relais) — modèles OpenSCAD](docs/impression-3d.md)

## Feuille de route

- [ ] Adaptateur ISOBUS réel (VT + Task Controller) via AgIsoStack++ sur socketcan
- [ ] Guidage courbe (A+B courbe) et contours de parcelle
- [ ] Enregistrement des cartes de travail (GeoJSON) et dose/ha par tronçon
- [ ] Schémas KiCad du faisceau cabine et du boîtier relais
