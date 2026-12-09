"""Contours des feux tracés par EFFIS en Nouvelle-Aquitaine, rattachés aux feux de la BDIFF.

Deux temps :
  1. téléchargement des contours EFFIS de chaque année, tels quels -> data/raw/effis/effis_<année>.geojson ;
  2. rattachement de tous les contours téléchargés aux feux de la base -> data/raw/effis/contours_feux.geojson
     (lu directement par la carte, hors dbt), avec l'id_feu de chaque feu.

EFFIS (European Forest Fire Information System, Copernicus) trace les surfaces brûlées sur les images
Sentinel-2, à 20 m : surtout les feux de plus de 30 ha, et de plus en plus de petits feux depuis 2018.
Ces contours servent quand le nôtre (calculer_contours_feux.py) n'est pas fiable.

Rattachement : un contour va à un feu BDIFF de 1 ha ou plus si son centre est à moins de 5 km du centre
de la commune, sa date à 3 jours près et sa surface à un facteur 2 près. S'il y a plusieurs candidats,
la surface la plus proche gagne.

Licence : CC BY 4.0, © Union européenne, EFFIS (https://forest-fire.emergency.copernicus.eu/about-effis/data-license).
À lancer après extract_geo_communes.py et `dbt build` (les feux viennent de intermediate.int_feux_communes).

Usage : python extract/extract_effis.py [années, 2025 par défaut]
"""

import json
import sys
import urllib.parse

import numpy as np
import pandas as pd

from commun import RACINE, RAW, deposer_contenu, lire_base, telecharger_contenu

URL = "https://maps.effis.emergency.copernicus.eu/effis"
DISTANCE = 5  # km
JOURS = 3


def centre(geometrie):
    """Centre approché d'un polygone GeoJSON : moyenne des sommets de ses contours extérieurs."""
    polygones = geometrie["coordinates"] if geometrie["type"] == "MultiPolygon" else [geometrie["coordinates"]]
    return np.concatenate([np.array(p[0]) for p in polygones]).mean(axis=0)


def apparier(feux, contours):
    """Paires (feu, contour) : un contour par feu et un feu par contour, la surface la plus proche d'abord.

    feux : id_feu, lon, lat, jour, ha. contours : i, lon_effis, lat_effis, date, ha_effis.
    Appariement glouton : un feu dont le meilleur contour est pris par un autre n'en reçoit pas ;
    à revoir si des feux voisins du même jour se disputent souvent les contours.
    """
    paires = feux.merge(contours[contours["ha_effis"] > 0], how="cross")
    km = 111 * np.hypot(
        paires["lat"] - paires["lat_effis"], (paires["lon"] - paires["lon_effis"]) * np.cos(np.radians(paires["lat"]))
    )
    ecart = np.log(paires["ha_effis"] / paires["ha"]).abs()
    proches = (km <= DISTANCE) & ((paires["date"] - paires["jour"]).abs() <= pd.Timedelta(days=JOURS))
    paires = paires[proches & (ecart <= np.log(2))].assign(ecart=ecart)
    return paires.sort_values("ecart").drop_duplicates("id_feu").drop_duplicates("i")


# Un feu de 10 ha : le contour de 12 ha à 1 km gagne ; celui de 30 ha (facteur 3) et celui à 20 km sont écartés.
_feu = pd.DataFrame({"id_feu": ["x"], "lon": [0.0], "lat": [45.0], "jour": [pd.Timestamp("2025-07-01")], "ha": [10.0]})
_contours = pd.DataFrame(
    {"i": [0, 1, 2], "lon_effis": [0.01, 0.01, 0.25], "lat_effis": [45.0] * 3,
     "date": [pd.Timestamp("2025-07-02")] * 3, "ha_effis": [12.0, 30.0, 10.0]}
)
assert apparier(_feu, _contours)["i"].tolist() == [0]


def telecharger_annee(annee):
    """Dépose les contours EFFIS de l'année dans data/raw/effis/, si le service les publie."""
    parametres = {
        "service": "WFS",
        "request": "GetFeature",
        "version": "1.1.0",
        "typename": f"ms:modis.ba.poly.{annee}",  # nom historique : les contours récents viennent de Sentinel-2
        "bbox": "42.7,-1.9,47.3,2.7,EPSG:4326",  # sud, ouest, nord, est : en WFS 1.1, la latitude vient d'abord
        "outputformat": "geojson",
    }
    url = f"{URL}?{urllib.parse.urlencode(parametres)}"
    contenu = telecharger_contenu(url)
    try:
        json.loads(contenu)["features"]
    except (ValueError, KeyError):
        # Le service renvoie une erreur XML (code 200) quand la couche de l'année n'existe pas.
        print(f"  {annee} : pas de contours EFFIS publiés, année ignorée")
        return
    deposer_contenu("effis", f"effis_{annee}.geojson", contenu, url)


def contours_telecharges():
    """Tous les contours EFFIS déjà déposés dans data/raw/effis/, toutes années confondues."""
    entites = []
    for fichier in sorted((RAW / "effis").glob("effis_*.geojson")):
        entites += json.loads(fichier.read_text(encoding="utf-8"))["features"]
    return entites


def feux_candidats():
    """Feux de Nouvelle-Aquitaine de 1 ha ou plus, au centre de leur commune actuelle."""
    feux = lire_base(
        """
        select id_feu, code_commune, nom_commune, date_heure_alerte, surface_parcourue_ha as ha
        from intermediate.int_feux_communes
        where code_region = '75' and surface_parcourue_ha >= 1
        """
    )
    communes = json.loads((RAW / "geo" / "communes.json").read_text(encoding="utf-8"))
    centres = pd.DataFrame(
        [{"code_commune": c["code"], "lon": c["centre"]["coordinates"][0], "lat": c["centre"]["coordinates"][1]}
         for c in communes if c.get("centre")]
    )
    return feux.merge(centres, on="code_commune").assign(jour=lambda f: f["date_heure_alerte"].dt.normalize())


def main():
    annees = [int(a) for a in sys.argv[1:]] or [2025]
    for annee in annees:
        print(f"Contours EFFIS {annee}")
        telecharger_annee(annee)

    effis = contours_telecharges()
    contours = pd.DataFrame(
        {
            "i": range(len(effis)),
            "lon_effis": [centre(e["geometry"])[0] for e in effis],
            "lat_effis": [centre(e["geometry"])[1] for e in effis],
            "date": pd.to_datetime([e["properties"]["FIREDATE"][:10] for e in effis]),
            "ha_effis": [float(e["properties"]["AREA_HA"]) for e in effis],
        }
    )
    feux = feux_candidats()
    # Les feux des années sans contour téléchargé ne peuvent pas être rattachés : on ne les compte pas.
    feux = feux[feux["jour"].dt.year.isin(contours["date"].dt.year.unique())]

    paires = apparier(feux, contours)
    entites = [
        {
            "type": "Feature",
            "geometry": effis[p["i"]]["geometry"],
            "properties": {
                "id_feu": p["id_feu"],
                "code_commune": p["code_commune"],
                "nom_commune": p["nom_commune"],
                "date_heure_alerte": f"{p['date_heure_alerte']:%Y-%m-%d %H:%M}",
                "ha_bdiff": round(p["ha"], 2),
                "ha_effis": p["ha_effis"],
                "commune_effis": effis[p["i"]]["properties"]["COMMUNE"],
                "date_effis": effis[p["i"]]["properties"]["FIREDATE"],
            },
        }
        for _, p in paires.iterrows()
    ]
    sortie = RAW / "effis" / "contours_feux.geojson"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    collection = {"type": "FeatureCollection", "features": entites}
    sortie.write_text(json.dumps(collection, ensure_ascii=False), encoding="utf-8")
    print(f"{sortie.relative_to(RACINE)} : {len(entites)} feux BDIFF sur {len(feux)} ont un contour EFFIS "
          f"({len(effis)} contours lus)")


if __name__ == "__main__":
    main()
