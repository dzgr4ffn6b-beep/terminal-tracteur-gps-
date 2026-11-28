# Architecture logicielle

## Flux de données

```
[GPS USB/UART] ──NMEA──► NmeaParser (gps.py) ──► Fix
                                                          │
                                          TerminalCore.on_fix (core.py)
                                                          │
              ┌───────────────────────────────────────────┼────────────────────────┐
              ▼                                           ▼                        ▼
   latlon_to_local (geo.py)                    Guidance (guidance.py)      CoverageGrid (coverage.py)
   repère local en mètres (x=Est, y=Nord)      ligne AB, XTE, n° passe    zones déjà travaillées
              │                                           │                        ▲
              └──────────────► SectionController (sections.py) ◄──────────────────────┘
                                   états ON/OFF par tronçon :
                                   - master ON/OFF
                                   - tronçon coupé manuellement
                                   - recouvrement (fraction travaillée >= seuil)
                                   - passe de jalonnage (tramline.py)
                                                          │
                              ┌───────────────────────┴───────────────────────┐
                              ▼                                               ▼
                IsobusAdapter.send_section_states          SectionRetrofit.apply
                (isobus/adapter.py, mock en dev)           (retrofit.py → relais GPIO)
                              │                                               │
                              └──────────────► Backend (ui/backend.py) ◄──────┘
                                                       │ signaux Qt
                                                       ▼
                                              UI tactile QML (ui/qml/Main.qml)
```

## Conventions

- Coordonnées locales : origine = `origine_lat`/`origine_lon` du profil tracteur,
  `x` = Est (m), `y` = Nord (m).
- Cap (`heading`) : degrés compas, 0 = Nord, sens horaire. Vecteur direction :
  `(sin h, cos h)`.
- Position de l'outil : derrière le tracteur de `distance_attelage_m` selon le cap.
- Tronçon ON = travail actif (semis ouvert). La coupure intervient quand la fraction
  de la zone du tronçon déjà travaillée dépasse `overlap_threshold` (0,9 par défaut).

## Modes de fonctionnement

1. **Simulation** (`--simulation`) : GPS et relais simulés, pour développer sur PC.
2. **Retrofit direct** : le terminal pilote les électrovannes de l'outil via les
   relais (cas du Sulky en hydraulique manuelle). C'est le mode utile aujourd'hui.
3. **ISOBUS** : quand un outil ISOBUS (ou un ECU) est présent sur le bus, les états
   de tronçons sont aussi envoyés via l'adaptateur ISOBUS (voir `docs/isobus.md`).

## Fichiers clés

| Fichier | Rôle |
|---|---|
| `src/tracteur_terminal/core.py` | boucle principale : `on_fix(fix)` → états des tronçons |
| `src/tracteur_terminal/sections.py` | géométrie de l'outil et décision ON/OFF par tronçon |
| `src/tracteur_terminal/tramline.py` | passes de jalonnage et tronçons à fermer |
| `src/tracteur_terminal/coverage.py` | grille 1 m (configurable) des zones travaillées |
| `src/tracteur_terminal/guidance.py` | ligne AB, XTE, estimation du n° de passe |
| `src/tracteur_terminal/isobus/adapter.py` | interface à implémenter pour un vrai bus ISOBUS |
