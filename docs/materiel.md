# Liste de matériel (BOM)

Prix indicatifs à titre d'information, à vérifier au moment de l'achat.

## Cœur du terminal (en cabine)

| Élément | Exemple | Rôle | Prix indicatif |
|---|---|---|---|
| Ordinateur embarqué | Raspberry Pi 4 (4 Go) | fait tourner le terminal | ~60 € |
| Écran tactile | 10,1" HDMI 1280×800, luminosité élevée (lisible au soleil) | interface tactile | ~120–180 € |
| Alimentation 12 V → 5 V | convertisseur buck 12 V/5 V 5 A (ex. Mean Well) + fusible 5 A | alimente le Pi depuis la batterie 12 V du Fiat | ~15 € |
| Carte CAN | HAT MCP2515 + transceiver (ex. Waveshare 2-CH CAN HAT, oscillateur 8 MHz, INT sur GPIO25) | bus ISOBUS sur `can0` | ~25 € |
| Boîtier | boîtier étanche IP65 avec presse-étoupes | protection poussière/eau en cabine | ~30 € |
| Support | bras RAM mount ou équerre cabine | fixation de l'écran | ~20–40 € |

## GPS RTK

| Élément | Exemple | Rôle | Prix indicatif |
|---|---|---|---|
| Récepteur RTK | module u-blox ZED-F9P (ArduSimple/simpleRTK2B) + antenne hélicoïdale | position centimétrique (RTK) | ~200–250 € |
| Corrections RTK | abonnement/base NTRIP (ex. réseau Centipede) ou votre propre base | corrections envoyées au F9P | variable |
| Alternative économique | récepteur u-blox M8N USB | démarrage en précision ~2–3 m (sans RTK) | ~30 € |

Le récepteur se branche en USB (`/dev/ttyACM0`) ; les corrections RTCM passent par
NTRIP (voir `src/tracteur_terminal/rtk.py`) ou par liaison radio série vers le F9P.

## Bus ISOBUS côté tracteur (le Fiat 90 n'en a pas d'origine)

| Élément | Détail | Prix indicatif |
|---|---|---|
| Prise arrière femelle ISO 11783-2 (breakaway) | à monter à l'arrière, près des coupleurs hydrauliques | ~15–25 € |
| Prise mâle 9 broches + câble 4 paires torsadées | faisceau tracteur ↔ outil | ~20 € |
| Câblage alimentation | fils 2,5 mm² depuis la batterie : +30 (fusible 30 A), +15 après contact (fusible 10 A), masse châssis | ~15 € |
| Résistance de terminaison | 120 Ω entre CAN_H et CAN_L à l'extrémité du bus (si aucun TBC) | ~1 € |
| Câble cabine | dérivation CAN_H/CAN_L + alim ECU depuis la prise arrière vers la cabine | ~20 € |

Détail du brochage : [docs/cablage.md](cablage.md).

## Retrofit de l'outil (semoir Sulky en commande hydraulique manuelle)

| Élément | Détail | Prix indicatif |
|---|---|---|
| Carte relais 8 canaux 12 V opto-isolée | 1 relais par tronçon (6) + 1 pour la fonction tramline/marquage | ~20 € |
| Électrovannes 12 V 2/2 (NF) | 1 par tronçon sur l'alimentation du doseur, ou vannes d'isolement des descentes | ~15–25 € / pièce |
| Fusibles | 1 fusible 2 A par voie de relais | ~5 € |
| Diodes de roue libre | 1N4007 en parallèle de chaque électrovanne | ~2 € |
| Interrupteur inverseur cabine | « AUTO (terminal) / MANUEL (commande d'origine) » | ~10 € |
| Câbles, cosses, gaine | faisceau outil 12 V | ~20 € |

Schéma et consignes de sécurité : [docs/retrofit-sulky.md](retrofit-sulky.md).

## Pièces imprimables en 3D

Si tu as une imprimante 3D : boîtier du terminal, platine support d'écran, boîtier
relais, support d'antenne GPS et passe-câbles sont imprimables (modèles OpenSCAD
paramétriques dans `hardware/openscad/`, réglages et matériaux dans
[docs/impression-3d.md](impression-3d.md)). Économie ~60–90 € sur cette BOM.
Matériau : PETG mini, ASA recommandé en cabine (chaleur/UV) — jamais de PLA.

## Total indicatif

- Version économique (M8N, écran entrée/milieu de gamme) : **~300 €**
- Version RTK complète (F9P, écran lisible au soleil) : **~600 €**
