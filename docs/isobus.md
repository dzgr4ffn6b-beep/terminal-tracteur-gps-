# ISOBUS : état actuel et intégration

## Ce qui existe déjà dans ce dépôt

- `src/tracteur_terminal/isobus/adapter.py` : interface `IsobusAdapter`
  (`connect`, `ecus`, `send_section_states`, `send_working_set_master`, `send_rate`,
  `on_event`) que le cœur du terminal (`core.py`) appelle à chaque fix GPS.
- `src/tracteur_terminal/isobus/mock.py` : `MockIsobusAdapter`, un ECU fictif utilisé
  en développement et en `--simulation` (il journalise les états envoyés).
- `src/tracteur_terminal/isobus/canbus.py` : wrapper brut `CanBus` (python-can,
  socketcan, 250 kbit/s) pour envoyer/recevoir des trames CAN — point de départ
  d'un vrai client et outil de diagnostic (`candump can0` fait la même chose).

## Passage à un vrai bus ISO 11783-10 (VT + Task Controller)

ISOBUS = CAN 250 kbit/s + protocoles ISO 11783 (dérivés de SAE J1939) :

- **VT (Virtual Terminal, ISO 11783-10)** : le terminal affiche l'interface de l'outil.
- **TC (Task Controller)** : le terminal envoie l'état des tronçons (TC-SC,
  section control), la dose, le working set master, etc., et reçoit les mesures de
  l'outil.

La pile open-source de référence est **AgIsoStack++** (Open-Agriculture) : elle fournit
un client VT et un client TC fonctionnant sur socketcan (`can0`), compilable sur
Raspberry Pi. Deux pistes d'intégration :

1. **Pont processus** : lancer l'exemple VT/TC d'AgiStack++ en processus séparé et
   échanger états/commandes avec notre `TerminalCore` via un petit protocole local
   (socket Unix / stdin-stdout JSON). `IsobusAdapter` devient un client de ce pont.
2. **Lien direct** : compiler AgIsoStack++ comme bibliothèque C++ et l'appeler depuis
   un module Python (pybind11) implémentant `IsobusAdapter`.

Dans les deux cas, la logique métier (guidage, coupure, tramline) reste dans ce
dépôt, inchangée : seul l'adaptateur est remplacé (mock → réel).

## Cas particulier de ton Sulky

Ton semoir est en **commande hydraulique manuelle** : il n'a pas d'ECU ISOBUS.
Le terminal ne « parle » donc pas ISOBUS avec lui, il pilote directement les
électrovannes via les relais (voir `docs/retrofit-sulky.md`). Le bus ISOBUS sert :

- à lire l'**ECU tracteur (TECU)** quand il existe (vitesse, régime PDF, position
  relevage) ;
- à connecter de **futurs outils ISOBUS** (semoir électronique, pulvérisateur, etc.)
  qui se comportent alors comme un VT standard piloté par ce terminal.

## Diagnostic rapide

```bash
ip -details link show can0     # bitrate 250000, UP
candump can0                   # trames des ECU présents (adresses source J1939)
cansend can0 0CF004EE#...      # ex. requête (adapter selon besoin)
```
