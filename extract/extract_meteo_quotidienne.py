"""Météo quotidienne Météo-France des 12 départements de Nouvelle-Aquitaine -> data/raw/meteo_quotidienne/.

Source : jeu « Données climatologiques de base - quotidiennes » (data.gouv.fr, Licence Ouverte 2.0).
Deux fichiers par département et par période :
  - RR-T-Vent          : pluie, température (dont TX, la température maximale) et vent ;
  - autres-parametres  : humidité (dont UN, l'humidité relative minimale), ensoleillement, orages.
Le département est donné par les 2 premiers chiffres du numéro de station (NUM_POSTE).

Les périodes publiées se chevauchent mal avec nos années (ex. « 1950-2024 » et « 2025-2026 ») :
on prend tous les fichiers dont la période touche [année de début, aujourd'hui].
Le tri des années se fait dans le staging.

Usage : python extract/extract_meteo_quotidienne.py [année de début, 2016 par défaut]
"""

import re
import sys
from datetime import date

from commun import DEPARTEMENTS_NA, deposer_dans_raw, ressources_data_gouv

JEU = "donnees-climatologiques-de-base-quotidiennes"
# Titre du type « QUOT_departement_33_periode_1950-2024_RR-T-Vent »
TITRE = re.compile(r"QUOT_departement_(\w+)_periode_(\d{4})-(\d{4})_(RR-T-Vent|autres-parametres)")


def main():
    debut = int(sys.argv[1]) if len(sys.argv) > 1 else 2016
    fin = date.today().year
    print(f"Météo quotidienne {debut}-{fin}, départements {', '.join(DEPARTEMENTS_NA)}")

    retenues = []
    for ressource in ressources_data_gouv(JEU):
        titre = TITRE.fullmatch(ressource["title"])
        if titre and titre[1] in DEPARTEMENTS_NA and int(titre[2]) <= fin and int(titre[3]) >= debut:
            retenues.append(ressource)

    if not retenues:
        raise SystemExit("Aucun fichier trouvé : le producteur a peut-être changé le nom de ses ressources.")

    for ressource in sorted(retenues, key=lambda r: r["title"]):
        nom_fichier = ressource["url"].rsplit("/", 1)[1]  # ex. Q_33_previous-1950-2024_RR-T-Vent.csv.gz
        deposer_dans_raw("meteo_quotidienne", nom_fichier, ressource["url"])


if __name__ == "__main__":
    main()
