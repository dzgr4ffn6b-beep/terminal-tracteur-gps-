# Retrofit du semoir Sulky (commande hydraulique manuelle → pilotée par le terminal)

Le Sulky est commandé manuellement en hydraulique : le terminal va piloter des
**électrovannes 12 V** qui ouvrent/ferment l'alimentation de chaque tronçon (doseur
ou descente), ce qui donne la **coupure de tronçons** et le **jalonnage (tramline)**.

## Principe

```
GPIO du Pi ──► relais 12 V (carte relais opto) ──► fusible 2 A ──► électrovanne 12 V ──► masse batterie
                                                        │
                                                   diode 1N4007 (roue libre, cathode vers +12 V)
```

- 1 relais par tronçon : `relais_sections` dans `profiles/semoir_sulky.toml`
  (6 tronçons → `gpio17, gpio27, gpio22, gpio23, gpio24, gpio25`).
- 1 relais dédié à la fonction tramline/marquage : `relais_tramline = "gpio5"`.
- **Interrupteur inverseur en cabine** : position AUTO = le terminal pilote ;
  position MANUEL = la commande hydraulique d'origine reprend la main (sécurité).

## Montage pas à pas

1. **Moteur coupé, batterie débranchée, hydraulique dépressurisée.**
2. Repérer sur le Sulky, pour chaque tronçon, la ligne hydraulique (ou le câble du
   doseur électrique) à couper : monter l'électrovanne 2/2 NF en série dessus.
3. Câbler chaque électrovanne : +12 V via son relais+fusible, − vers la masse batterie.
4. Souder une diode 1N4007 en parallèle de chaque électrovanne (roue libre contre les
   surtensions à la coupure).
5. Relier les entrées des relais aux GPIO du Pi (niveau 3,3 V → relais opto-isolé
   prévu pour Raspberry Pi ; ne jamais brancher du 12 V sur un GPIO).
6. Installer l'interrupteur AUTO/MANUEL en cabine sur l'alimentation des électrovannes.
7. **Tests à l'arrêt** : pour chaque tronçon, activer le relais depuis l'UI
   (page « Tronçons ») et vérifier au Sulky que la distribution de ce tronçon
   s'ouvre/se ferme bien, sans fuite. Vérifier aussi que l'arrêt d'urgence coupe tout.

## Jalonnage (tramline)

Le profil `semoir_sulky.toml` définit :

```toml
[tramline]
active = true
interval_passes = 8        # 1 passe sur 8 est une passe de jalonnage
espacement_voies_m = 24.0  # écartement des voies du pulvérisateur
largeur_voie_m = 0.75      # largeur de la zone à fermer autour de chaque voie
decalage_premiere_voie_m = 12.0  # position de la 1re voie / ligne AB (régler au champ)
```

Sur une passe de jalonnage, le contrôleur ferme automatiquement les tronçons qui
chevauchent une voie (voir `src/tracteur_terminal/tramline.py`). Le réglage fin de
`decalage_premiere_voie_m` se fait au premier chantier : définir la ligne AB sur le
centre de la 1re passe, puis ajuster pour que les voies tombent au bon endroit.

## Sécurité

- Fusible 2 A **par voie**, testé individuellement.
- Arrêt d'urgence logiciel (bouton rouge de l'UI) : toutes les sorties relais à OFF
  (`core.emergency_stop()`).
- Interrupteur manuel de reprise en main obligatoire en cabine.
- Ne jamais intervenir sur l'hydraulique sous pression.
