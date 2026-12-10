"""Casernes de pompiers et points d'eau incendie de Nouvelle-Aquitaine (OpenStreetMap) -> data/raw/osm/.

Source : OpenStreetMap via l'API Overpass (licence ODbL, « © contributeurs OpenStreetMap »).
Données saisies par des bénévoles : elles peuvent être incomplètes. La liste officielle du SDIS
ferait foi si on l'obtient.

Éléments retenus :
  - casernes          : amenity=fire_station ;
  - points d'eau      : emergency = water_tank (citerne), suction_point (point d'aspiration),
                        fire_water_pond (réserve d'eau), fire_hydrant (poteau incendie).
La réponse JSON est déposée telle quelle ; le staging en tire categorie, type, nom, lat, lon.

Usage : python extract/extract_osm.py
"""

from urllib.parse import urlencode

import requests

from commun import deposer_contenu, telecharger_contenu

# Serveur principal, puis un miroir : Overpass est souvent saturé (erreurs 502/504).
SERVEURS = ["https://overpass-api.de/api/interpreter", "https://overpass.private.coffee/api/interpreter"]
REQUETE = """
[out:json][timeout:300];
area["ref:INSEE"="75"]["admin_level"="4"]->.na;
(
  nwr["amenity"="fire_station"](area.na);
  nwr["emergency"~"^(water_tank|suction_point|fire_water_pond|fire_hydrant)$"](area.na);
);
out center tags;
"""


def main():
    print("Casernes et points d'eau de Nouvelle-Aquitaine (Overpass, peut prendre une minute)")
    for url in SERVEURS:
        try:
            contenu = telecharger_contenu(url, donnees=urlencode({"data": REQUETE}))
        except requests.RequestException as erreur:
            print(f"  {url} indisponible ({erreur}), serveur suivant")
            continue
        deposer_contenu("osm", "secours_nouvelle_aquitaine.json", contenu, url)
        return
    raise SystemExit("Aucun serveur Overpass disponible : réessayer plus tard.")


if __name__ == "__main__":
    main()
