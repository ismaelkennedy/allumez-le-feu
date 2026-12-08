"""Points d'eau incendie (PEI) publiés en accès libre par les SDIS de Charente, Dordogne et Vienne, dans data/pei/.

Source : serveur WFS de PIGMA (GIP ATGeRi), sans compte. Les autres SDIS de la région, dont celui de la Gironde, ne
publient pas les leurs : là, seul OpenStreetMap donne les points d'eau.
Ils servent seulement au calcul de la distance au point d'eau le plus proche (tableau de bord), pas à la carte : un point
déjà dans OpenStreetMap ne change donc rien. Types ramenés à ceux d'OpenStreetMap : poteaux et bouches incendie
(fire_hydrant), réserves et citernes (water_tank), points d'aspiration, plans d'eau, puisards et prises sur un réseau
d'irrigation (suction_point). Les points seulement prescrits (pas encore en service) et ceux indisponibles sont écartés.
Usage : python sources/telecharger_pei.py
"""

import json
import urllib.parse

import pandas as pd

from commun import DATA, telecharger

POTEAU, RESERVE, ASPIRATION = "fire_hydrant", "water_tank", "suction_point"
# Couche PIGMA : département, colonne du type, et type du SDIS → type OpenStreetMap. Un type absent est écarté.
COUCHES = {
    "SDIS_16:deci_hydrant_sdis16": ("16", "type_pei", {"PI": POTEAU, "BI": POTEAU, "CI": RESERVE, "PA": ASPIRATION}),
    "SDIS_24:hydrants_sdis_24_public": (
        "24",
        "type_pei",
        {  # « Point d'eau prescrit » écarté : sans date de mise en service
            "Poteau incendie": POTEAU,
            "Bouche incendie": POTEAU,
            "Réserves (PEI artificiels)": RESERVE,
            "PEI naturels": ASPIRATION,
            "Forages, puisards": ASPIRATION,
            "Réseau d'irrigation": ASPIRATION,
        },
    ),
    "sdis-vienne:hydrants_sdis_86_public": (
        "86",
        "type",
        {
            "Poteau Incendie": POTEAU,
            "Bouche Incendie": POTEAU,
            "CIterne souple": RESERVE,
            "Réserve Artificielle": RESERVE,
            "Point d'Aspiration": ASPIRATION,
        },
    ),
}

lignes = []
for couche, (departement, colonne, types) in COUCHES.items():
    parametres = {
        "service": "WFS",
        "version": "1.0.0",  # en 1.0.0, la longitude vient d'abord
        "request": "GetFeature",
        "typeName": couche,
        "outputFormat": "application/json",
        "srsName": "EPSG:4326",
    }
    reponse = telecharger("https://www.pigma.org/geoserver/ows?" + urllib.parse.urlencode(parametres))
    for point in json.loads(reponse)["features"]:
        proprietes = point["properties"]
        if point["geometry"] and proprietes[colonne] in types and proprietes.get("etat") != "INDISPONIBLE":
            lon, lat = point["geometry"]["coordinates"][:2]
            lignes.append({"departement": departement, "type": types[proprietes[colonne]], "lat": lat, "lon": lon})

pei = pd.DataFrame(lignes)
# Des coordonnées hors de la région trahiraient une autre projection ou des axes inversés.
assert pei["lon"].between(-2, 3).all() and pei["lat"].between(42.5, 47.5).all(), "coordonnées hors de la région"
(DATA / "pei").mkdir(parents=True, exist_ok=True)
pei.to_csv(DATA / "pei" / "pei_sdis.csv", index=False)
print("data/pei/pei_sdis.csv :", pei.groupby(["departement", "type"]).size().to_dict())
