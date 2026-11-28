import tomllib

from .sections import Implement
from .tramline import TramlinePattern


def load_toml(path):
    with open(path, "rb") as f:
        return tomllib.load(f)


def load_tractor(path):
    data = load_toml(path)
    t = data.get("tracteur", {})
    g = data.get("gps", {})
    return {
        "nom": t.get("nom", "tracteur"),
        "voie_m": float(t.get("voie_m", 1.8)),
        "tension_batterie_v": float(t.get("tension_batterie_v", 12.0)),
        "origine_lat": float(g.get("origine_lat", 0.0)),
        "origine_lon": float(g.get("origine_lon", 0.0)),
        "hauteur_antenne_m": float(g.get("hauteur_antenne_m", 2.5)),
        "raw": data,
    }


def load_profile(path):
    data = load_toml(path)
    outil = data.get("outil", {})
    tram = data.get("tramline", {})
    retrofit = data.get("retrofit", {})
    implement = Implement(
        name=outil.get("nom", "outil"),
        width_m=float(outil.get("largeur_m", 0.0)),
        nb_sections=int(outil.get("nb_sections", 1)),
        hitch_distance_m=float(outil.get("distance_attelage_m", 3.0)),
        kind=outil.get("type", "outil"),
    )
    tramline = None
    if tram.get("active", False):
        tramline = TramlinePattern(
            interval_passes=int(tram.get("interval_passes", 0)),
            track_spacing_m=float(tram.get("espacement_voies_m", 0.0)),
            track_width_m=float(tram.get("largeur_voie_m", 0.0)),
            first_track_offset_m=float(tram.get("decalage_premiere_voie_m", 0.0)),
        )
    relays = [str(r) for r in retrofit.get("relais_sections", [])]
    return {
        "implement": implement,
        "tramline": tramline,
        "section_relays": {i: r for i, r in enumerate(relays)},
        "tramline_relay": retrofit.get("relais_tramline"),
        "raw": data,
    }
