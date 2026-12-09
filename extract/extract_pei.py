"""Points d'eau incendie (PEI) publiés par les SDIS de Charente, Dordogne et Vienne -> data/raw/pei/.

Source : serveur WFS de PIGMA (GIP ATGeRi), sans compte. Publiés en accès libre ; licence à vérifier.
Les autres SDIS de la région, dont celui de la Gironde, ne publient pas les leurs : là, seul
OpenStreetMap donne les points d'eau.
Une couche par SDIS, déposée telle quelle (GeoJSON, longitude d'abord) : pei_<département>.geojson.
Le staging (stg_pei_sdis) ramène les types de chaque SDIS à ceux d'OpenStreetMap et écarte les points
prescrits ou indisponibles. Ils servent à la distance au point d'eau le plus proche, pas à la carte.

Usage : python extract/extract_pei.py
"""

import urllib.parse

from commun import deposer_contenu, telecharger_contenu

COUCHES = {
    "16": "SDIS_16:deci_hydrant_sdis16",
    "24": "SDIS_24:hydrants_sdis_24_public",
    "86": "sdis-vienne:hydrants_sdis_86_public",
}


def main():
    print("Points d'eau incendie des SDIS 16, 24 et 86 (PIGMA)")
    for departement, couche in COUCHES.items():
        parametres = {
            "service": "WFS",
            "version": "1.0.0",  # en 1.0.0, la longitude vient d'abord
            "request": "GetFeature",
            "typeName": couche,
            "outputFormat": "application/json",
            "srsName": "EPSG:4326",
        }
        url = "https://www.pigma.org/geoserver/ows?" + urllib.parse.urlencode(parametres)
        deposer_contenu("pei", f"pei_{departement}.geojson", telecharger_contenu(url), url)


if __name__ == "__main__":
    main()
