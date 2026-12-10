"""Zones exposées au feu de forêt (ARDFCI Aquitaine) -> data/raw/ardfci/.

Source : couche « Zones exposées au feu de forêt » de l'ARDFCI (association régionale de défense des forêts
contre l'incendie), service WFS de PIGMA (GIP ATGeRi), sans compte. Gironde, Dordogne, Landes et
Lot-et-Garonne. Chaque zone renvoie à l'arrêté préfectoral qui la définit (url_reglement).
Licence : non précisée sur PIGMA, à vérifier avant diffusion ; citer « ARDFCI Aquitaine, via PIGMA ».

Contenu : polygones des zones où s'appliquent les règles de prévention (obligations de débroussaillement,
emploi du feu). Données source de 2009, couche produite en 2024 (champs annnee_donnee_source et
annee_production_donnee).

Sert à : situer les feux et les communes par rapport aux zones réglementaires (carte, part des départs en
zone exposée). Pas encore lue par dbt.

La couche des Pyrénées-Atlantiques (feu_foret_zones_exposees_64_s) demande un compte PIGMA : non téléchargée.
Le serveur ajoute l'heure de la requête (timeStamp) et peut renuméroter les objets (id) à chaque appel :
on retire les deux et on trie les objets, pour que relancer ne change rien.

Usage : python extract/extract_zones_exposees.py
"""

import json
import urllib.parse

from commun import deposer_contenu, telecharger_contenu

COUCHE = "ardfci:feu_foret_zones_exposees_s"


def main():
    print("Zones exposées au feu de forêt (ARDFCI, PIGMA) : Gironde, Dordogne, Landes, Lot-et-Garonne")
    parametres = {
        "service": "WFS",
        "version": "1.0.0",  # en 1.0.0, la longitude vient d'abord
        "request": "GetFeature",
        "typeName": COUCHE,
        "outputFormat": "application/json",
        "srsName": "EPSG:4326",
    }
    url = "https://www.pigma.org/geoserver/ows?" + urllib.parse.urlencode(parametres)
    reponse = json.loads(telecharger_contenu(url))
    reponse.pop("timeStamp", None)
    for objet in reponse["features"]:
        objet.pop("id", None)
    reponse["features"].sort(key=lambda objet: json.dumps(objet, sort_keys=True))
    contenu = json.dumps(reponse, ensure_ascii=False).encode("utf-8")
    deposer_contenu("ardfci", "zones_exposees.geojson", contenu, url)


if __name__ == "__main__":
    main()
