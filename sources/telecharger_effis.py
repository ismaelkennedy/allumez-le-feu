"""Contours des feux tracés par EFFIS en Nouvelle-Aquitaine, rattachés aux feux de la BDIFF, dans data/effis/.

EFFIS (European Forest Fire Information System, Copernicus) trace les surfaces brûlées sur les images Sentinel-2,
à 20 m : surtout les feux de plus de 30 ha, et de plus en plus de petits feux depuis 2018. Ces contours servent
quand le nôtre (calculer_contours_feux.py) n'est pas fiable.
Chaque contour est rattaché à un feu BDIFF de 1 ha ou plus : centre du contour à moins de 5 km du centre de la
commune, date à 3 jours près, surface à un facteur 2 près. S'il y a plusieurs candidats, la surface la plus proche gagne.
Licence : CC BY 4.0, © Union européenne, EFFIS (https://forest-fire.emergency.copernicus.eu/about-effis/data-license).
À lancer après telecharger_geo.py, avec l'export BDIFF dans data/Incendies.csv.
Usage : python sources/telecharger_effis.py [année, 2025 par défaut]
"""

import json
import sys
import urllib.parse

import numpy as np
import pandas as pd

from commun import DATA, RACINE, telecharger

ANNEE = int(sys.argv[1]) if len(sys.argv) > 1 else 2025
DISTANCE = 5  # km
JOURS = 3


def centre(geometrie):
    """Centre approché d'un polygone GeoJSON : moyenne des sommets de ses contours extérieurs."""
    polygones = geometrie["coordinates"] if geometrie["type"] == "MultiPolygon" else [geometrie["coordinates"]]
    return np.concatenate([np.array(p[0]) for p in polygones]).mean(axis=0)


def apparier(feux, contours):
    """Paires (feu, contour) : un contour par feu et un feu par contour, la surface la plus proche d'abord.

    feux : Numéro, lon, lat, jour, ha. contours : i, lon_effis, lat_effis, date, ha_effis.
    shortcut: appariement glouton, un feu dont le meilleur contour est pris par un autre n'en reçoit pas ;
    à revoir si des feux voisins du même jour se disputent souvent les contours.
    """
    paires = feux.merge(contours[contours["ha_effis"] > 0], how="cross")
    km = 111 * np.hypot(
        paires["lat"] - paires["lat_effis"], (paires["lon"] - paires["lon_effis"]) * np.cos(np.radians(paires["lat"]))
    )
    ecart = np.log(paires["ha_effis"] / paires["ha"]).abs()
    proches = (km <= DISTANCE) & ((paires["date"] - paires["jour"]).abs() <= pd.Timedelta(days=JOURS))
    paires = paires[proches & (ecart <= np.log(2))].assign(ecart=ecart)
    return paires.sort_values("ecart").drop_duplicates("Numéro").drop_duplicates("i")


# Un feu de 10 ha : le contour de 12 ha à 1 km gagne ; celui de 30 ha (facteur 3) et celui à 20 km sont écartés.
_feu = pd.DataFrame({"Numéro": [1], "lon": [0.0], "lat": [45.0], "jour": [pd.Timestamp("2025-07-01")], "ha": [10.0]})
_contours = pd.DataFrame(
    {"i": [0, 1, 2], "lon_effis": [0.01, 0.01, 0.25], "lat_effis": [45.0] * 3,
     "date": [pd.Timestamp("2025-07-02")] * 3, "ha_effis": [12.0, 30.0, 10.0]}
)
assert apparier(_feu, _contours)["i"].tolist() == [0]

parametres = {
    "service": "WFS",
    "request": "GetFeature",
    "version": "1.1.0",
    "typename": f"ms:modis.ba.poly.{ANNEE}",  # nom historique : les contours récents viennent de Sentinel-2
    "bbox": "42.7,-1.9,47.3,2.7,EPSG:4326",  # sud, ouest, nord, est : en WFS 1.1, la latitude vient d'abord
    "outputformat": "geojson",
}
effis = json.loads(telecharger("https://maps.effis.emergency.copernicus.eu/effis?" + urllib.parse.urlencode(parametres)))
effis = effis["features"]
contours = pd.DataFrame(
    {
        "i": range(len(effis)),
        "lon_effis": [centre(e["geometry"])[0] for e in effis],
        "lat_effis": [centre(e["geometry"])[1] for e in effis],
        "date": pd.to_datetime([e["properties"]["FIREDATE"][:10] for e in effis]),
        "ha_effis": [float(e["properties"]["AREA_HA"]) for e in effis],
    }
)

feux = pd.read_csv(
    DATA / "Incendies.csv", sep=";", skiprows=2, dtype={"Code INSEE": str}, parse_dates=["Date de première alerte"]
)
communes = pd.read_csv(RACINE / "main" / "geo" / "communes-nouvelle-aquitaine.csv", dtype={"Code INSEE": str})
feux = feux.merge(communes, on="Code INSEE").assign(ha=lambda f: f["Surface parcourue (m2)"] / 10_000)
feux = feux[feux["ha"] >= 1].assign(jour=lambda f: f["Date de première alerte"].dt.normalize())

paires = apparier(feux, contours)
entites = [
    {
        "type": "Feature",
        "geometry": effis[p["i"]]["geometry"],
        "properties": {
            "Numéro": int(p["Numéro"]),
            "Nom de la commune": p["Nom de la commune"],
            "Date de première alerte": f"{p['Date de première alerte']:%Y-%m-%d %H:%M}",
            "ha_bdiff": round(p["ha"], 2),
            "ha_effis": p["ha_effis"],
            "commune_effis": effis[p["i"]]["properties"]["COMMUNE"],
            "date_effis": effis[p["i"]]["properties"]["FIREDATE"],
        },
    }
    for _, p in paires.iterrows()
]
sortie = DATA / "effis" / "contours_feux.geojson"
sortie.parent.mkdir(parents=True, exist_ok=True)
sortie.write_text(json.dumps({"type": "FeatureCollection", "features": entites}, ensure_ascii=False), encoding="utf-8")
print(f"data/effis/contours_feux.geojson : {len(entites)} feux BDIFF sur {len(feux)} ont un contour EFFIS ({len(effis)} contours lus)")
