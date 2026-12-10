"""Extraction : référentiel des communes, Code officiel géographique (COG) de l'INSEE.

Contenu  : la liste officielle des communes, départements et régions, et leur historique.
Source   : jeu « Code officiel géographique » de l'INSEE sur data.gouv.fr, Licence Ouverte.
Sortie   : data/raw/cog/<millésime>/<fichier INSEE>.csv (fichiers tels que publiés).
Sert à   : la dimension territoire, à laquelle toutes les sources se rattachent
           (feu -> commune -> département -> région), et son historisation (SCD2).

Fichiers retenus (minimisation : le COG en publie 15, on en garde 5) :
  - v_commune_AAAA            communes au 1er janvier du millésime          -> dimension commune
  - v_commune_depuis_1943     chaque commune avec ses dates de validité     -> historisation (SCD2)
  - v_mvt_commune_AAAA        fusions, scissions, changements de nom...     -> rattacher un ancien code
                                                                               commune (ex. BDIFF 2016)
                                                                               à la commune actuelle
  - v_departement_AAAA        départements (code, nom, région)              -> comparaison départementale
  - v_region_AAAA             régions (code, nom)                           -> comparaison régionale
Écartés : outre-mer (pas de feux de forêt suivis par la Météo des forêts), pays étrangers,
          cantons, arrondissements, collectivités : aucune question ne les utilise.

Usage    : python extract/extract_communes.py         -> dernier millésime publié
           python extract/extract_communes.py 2025    -> un millésime précis
"""

import re
import sys

from commun import deposer_dans_raw, ressources_data_gouv

JEU = "code-officiel-geographique-1"
SOURCE = "cog"
FICHIERS_RETENUS = [
    "v_commune_{a}.csv",
    "v_commune_depuis_1943.csv",
    "v_mvt_commune_{a}.csv",
    "v_departement_{a}.csv",
    "v_region_{a}.csv",
]


def main(millesime_demande):
    # Les ressources s'intitulent « Millésime AAAA : ... » : on les range par millésime.
    par_millesime = {}
    for ressource in ressources_data_gouv(JEU):
        trouve = re.match(r"Millésime (\d{4}) :", ressource["title"])
        if trouve and ressource["format"] == "csv":
            nom = ressource["url"].rsplit("/", 1)[-1]
            par_millesime.setdefault(int(trouve.group(1)), {})[nom] = ressource["url"]

    if not par_millesime:
        sys.exit("Aucun millésime trouvé sur data.gouv.fr : le jeu a peut-être changé de structure.")

    millesime = millesime_demande or max(par_millesime)
    if millesime not in par_millesime:
        sys.exit(f"Millésime {millesime} absent. Disponibles : {sorted(par_millesime)}")

    disponibles = par_millesime[millesime]
    attendus = [modele.format(a=millesime) for modele in FICHIERS_RETENUS]
    absents = [nom for nom in attendus if nom not in disponibles]
    if absents:
        sys.exit(f"Fichiers absents du millésime {millesime} : {absents}")

    print(f"COG INSEE : millésime {millesime}")
    for nom in attendus:
        # Un dossier par millésime : un nouveau millésime n'écrase jamais l'ancien (couche raw).
        deposer_dans_raw(SOURCE, f"{millesime}/{nom}", disponibles[nom])


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
