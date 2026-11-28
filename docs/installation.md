# Installation sur Raspberry Pi (dans le tracteur)

## 1. Système

- Flasher **Raspberry Pi OS Lite 64-bit (Bookworm)** sur carte SD.
- Activer SPI et le HAT CAN dans `/boot/firmware/config.txt` :

  ```
  dtparam=spi=on
  dtoverlay=mcp2515-can0,oscillator=8000000,interrupt=25
  ```

- Redémarrer, vérifier `ip link show can0`, puis monter le bus à 250 kbit/s :

  ```bash
  sudo bash deploy/setup-can.sh can0
  ```

- Installer les paquets :

  ```bash
  sudo apt update
  sudo apt install -y python3-pip python3-venv can-utils git i2c-tools
  ```

## 2. Application

```bash
cd ~
git clone https://github.com/dzgr4ffn6b-beep/terminal-tracteur-gps-.git
cd terminal-tracteur-gps-
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements.txt        # PySide6, pyserial, python-can, gpiozero
pip install -e .                        # installe le package (src/)
```

Vérifier sans matériel :

```bash
PYTHONPATH=src python3 -m unittest discover -s tests -v
PYTHONPATH=src python3 -m tracteur_terminal.ui.main --simulation
```

## 3. Démarrage automatique (service systemd)

```bash
sudo cp deploy/terminal-tracteur.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable --now terminal-tracteur.service
```

Le service lance l'UI en plein écran (`QT_QPA_PLATFORM=eglfs`). Selon votre écran
tactile, `linuxfb` ou un environnement Wayland/X minimal (ex. `labwc`) peuvent être
préférables — ajuster la variable `QT_QPA_PLATFORM` dans le service.

Monter `can0` au boot : ajouter dans le service (ou un second service) :

```
ExecStartPre=/sbin/ip link set can0 type can bitrate 250000
ExecStartPre=/sbin/ip link set can0 up
```

## 4. GPS

- Récepteur u-blox (F9P ou M8N) sur USB → apparaît en `/dev/ttyACM0`.
- Règle udev pour un nom stable, `/etc/udev/rules.d/99-gps.rules` :

  ```
  SUBSYSTEM=="tty", ATTRS{idVendor}=="1546", SYMLINK+="gps0", MODE="0666"
  ```

- Corrections RTK par NTRIP : configurer hôte/port/mountpoint/identifiants
  (voir `src/tracteur_terminal/rtk.py`, ex. réseau Centipede). Les trames RTCM
  reçues sont à réinjecter vers le récepteur (port série RXD du F9P).

## 5. Profils

Modifier `profiles/` selon votre matériel réel :

- `tracteur_fiat90.toml` : origine GPS locale, voie, etc.
- `semoir_sulky.toml` : largeur, nombre de tronçons, `relais_sections` (GPIO BCM),
  paramètres de tramline.
- `herse_12m.toml` : herse 12 m, 6 tronçons de 2 m.

Lancer avec un autre outil : `--outil herse_12m.toml`.

## 6. Mise à jour

```bash
cd ~/terminal-tracteur-gps-
git pull
. .venv/bin/activate
pip install -r requirements.txt
sudo systemctl restart terminal-tracteur.service
```
