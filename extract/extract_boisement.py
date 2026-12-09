"""Taux de boisement de chaque commune de Nouvelle-Aquitaine -> data/raw/ign/.

Source : couche « taux_boisement_communal » de l'Observatoire des forêts (IGN), service WFS
de la Géoplateforme (data.geopf.fr), Licence Ouverte 2.0. Citer « IGN, Observatoire des forêts ».

Contenu : par commune, surface de la commune et surface de forêt (ha), taux de boisement (%),
intercommunalité. C'est la BD Forêt V2 déjà agrégée par commune : légère (une ligne par commune)
au lieu de dizaines de milliers de polygones.

Sert à : définir les communes de massif (indicateur I7 de la fiche KPI). Le massif est construit
dans dbt : commune très boisée + secteur géographique (voir docs/modele/fiche_kpi_v3.md).

Limite : photos aériennes de 2009 en Gironde (champ annee_pva). Suffisant pour dire OÙ sont les
massifs, pas pour mesurer la forêt actuelle après les feux de 2022. Les colonnes par essence
(feuillus, coniferes, mixtes) contiennent des valeurs négatives : non utilisées.

Un fichier par département, sans la géométrie (inutile : le lien se fait par code commune).
Le serveur ajoute l'heure de la requête (timeStamp) à chaque réponse : on la retire, sinon le
fichier paraîtrait modifié à chaque lancement (idempotence).

Usage : python extract/extract_boisement.py
"""

import json
from urllib.parse import urlencode

from commun import DEPARTEMENTS_NA, deposer_contenu, telecharger_contenu

WFS = "https://data.geopf.fr/wfs/ows"
COUCHE = "ObsForets.Ressources.TxBoisement:taux_boisement_communal"
CHAMPS = "dpt,insee_commune,nom_commune,surface_commune,surface_foret,taux_boisement,nom_epci,annee_pva"


def url_departement(departement):
    parametres = {
        "service": "WFS",
        "version": "2.0.0",
        "request": "GetFeature",
        "typeNames": COUCHE,
        "outputFormat": "application/json",
        "propertyName": CHAMPS,
        "cql_filter": f"dpt='{departement}'",
        "sortBy": "insee_commune",  # ordre stable d'un lancement à l'autre
        "count": 5000,  # garde-fou : un département compte au plus quelques centaines de communes
    }
    return f"{WFS}?{urlencode(parametres)}"


def main():
    print(f"Taux de boisement communal (IGN), départements {', '.join(DEPARTEMENTS_NA)}")
    for departement in DEPARTEMENTS_NA:
        url = url_departement(departement)
        reponse = json.loads(telecharger_contenu(url))
        reponse.pop("timeStamp", None)
        contenu = json.dumps(reponse, ensure_ascii=False).encode("utf-8")
        deposer_contenu("ign", f"taux_boisement_{departement}.json", contenu, url)


if __name__ == "__main__":
    main()
