"""Extraction : archives de la Météo des forêts (Météo-France).

Contenu  : niveau de danger feu de forêt, par département et par jour, pendant la saison estivale.
Source   : jeu « Archives de la Météo des forêts » sur data.gouv.fr, Licence Ouverte 2.0.
Sortie   : data/raw/meteo_des_forets/mdf_AAAA.csv.gz (un fichier par saison, tel que publié).
Sert à   : la question du seuil de déclenchement du dispositif renforcé (niveau de l'indice
           le jour d'un départ de feu) et la comparaison Gironde / région / France.

Usage    : python extract/extract_meteo_des_forets.py            -> toutes les saisons publiées
           python extract/extract_meteo_des_forets.py 2025 2026  -> seulement ces saisons
"""

import re
import sys

from commun import deposer_dans_raw, ressources_data_gouv

JEU = "archives-de-la-meteo-des-forets"
SOURCE = "meteo_des_forets"


def main(annees_demandees):
    # Les fichiers de données s'appellent « mdf.AAAA » sur data.gouv.fr. On ignore le reste du jeu
    # (PDF de présentation, échantillons, contours des départements) : ils ne servent aucune question.
    saisons = {}
    for ressource in ressources_data_gouv(JEU):
        trouve = re.fullmatch(r"mdf\.(\d{4})", ressource["title"])
        if trouve:
            saisons[int(trouve.group(1))] = ressource["url"]

    if not saisons:
        sys.exit("Aucune saison trouvée sur data.gouv.fr : le jeu a peut-être changé de structure.")

    annees = annees_demandees or sorted(saisons)
    manquantes = [a for a in annees if a not in saisons]
    if manquantes:
        sys.exit(f"Saisons non publiées : {manquantes}. Disponibles : {sorted(saisons)}")

    print(f"Météo des forêts : saisons {annees}")
    for annee in annees:
        deposer_dans_raw(SOURCE, f"mdf_{annee}.csv.gz", saisons[annee])


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
