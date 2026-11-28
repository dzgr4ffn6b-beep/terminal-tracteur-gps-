# Câblage : prise arrière ISO 11783-2 et bus CAN

Les Fiat série 90 n'ont pas de bus ISOBUS d'origine : il faut créer la **prise
arrière 9 broches** (connecteur « breakaway » ISO 11783-2) et tirer un câble jusqu'à
la cabine.

## Brochage de la prise arrière (réceptacle côté tracteur, vue de la face d'accouplement)

| Broche | Fonction | Fil conseillé |
|---|---|---|
| 1 | GND châssis (masse) | marron |
| 2 | ECU_GND (masse calculateur) | marron/noir |
| 3 | PWR — + batterie permanent (borne 30), fusible 30 A | rouge 2,5 mm² |
| 4 | ECU_PWR — + après contact (borne 15), fusible 10 A | rouge/blanc 2,5 mm² |
| 5 | TBC_DIS | non câblé |
| 6 | TBC_PWR | non câblé (ou TBC selon montage) |
| 7 | TBC_RTN | non câblé |
| 8 | CAN_H | blanc (paire torsadée) |
| 9 | CAN_L | bleu (paire torsadée) |

Règles :

- CAN_H/CAN_L sur **paire torsadée** dédiée, blindage à la masse côté tracteur (broche 1).
- **Terminaison 120 Ω** entre CAN_H et CAN_L à chaque extrémité du bus si aucun
  circuit de terminaison (TBC) n'est présent. Ne jamais mettre deux terminaisons
  actives au milieu du bus.
- Alimentation : tirer +30 et masse directement depuis la batterie avec fusibles au
  plus près de la batterie ; +15 (borne 15) depuis le contacteur de démarrage.
- La prise mâle côté outil reprend les mêmes broches (miroir mécanique du connecteur).

## Câble cabine

Depuis la prise arrière, tirer vers la cabine : CAN_H, CAN_L, ECU_PWR (borne 4),
ECU_GND (broche 2) — le terminal se branche là (ou sur la prise « en cabine » si le
tracteur en a une, même brochage pour ces broches). Le Raspberry Pi est alimenté
séparément par son convertisseur 12 V → 5 V.

## Configuration SocketCAN (Raspberry Pi OS Bookworm)

Dans `/boot/firmware/config.txt` (carte MCP2515 sur SPI0, CE0, oscillateur 8 MHz,
interruption GPIO25) :

```
dtparam=spi=on
dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
```

Redémarrer, puis monter l'interface à **250 kbit/s** (débit ISOBUS) :

```bash
sudo ip link set can0 down
sudo ip link set can0 type can bitrate 250000
sudo ip link set can0 up
```

Automatiser avec `deploy/setup-can.sh can0` (appelé au boot via un service ou
`rc.local`).

Règle udev pour verrouiller le nom et les droits (optionnel), `/etc/udev/rules.d/99-can.rules` :

```
SUBSYSTEM=="net", ACTION=="add", ATTR{address}=="*", NAME="can0", GROUP="netdev", MODE="0660"
```

## Vérifications

```bash
ip -details link show can0          # doit indiquer bitrate 250000, state UP
sudo apt install can-utils
candump can0                          # doit afficher les trames quand un outil ISOBUS parle
cansend can0 18EEFF00#...             # test d'émission (adapter l'ID à votre besoin)
```

## Câblage carte CAN ↔ prise

| Carte CAN (MCP2515 HAT) | Prise / bus |
|---|---|
| CAN_H | broche 8 |
| CAN_L | broche 9 |
| GND | broches 1/2 |
| VCC 5 V | alimentation du Pi (pas de la prise ISOBUS) |
