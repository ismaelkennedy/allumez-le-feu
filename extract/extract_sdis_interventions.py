"""Interventions des services d'incendie et de secours (SDIS) -> data/raw/sdis/.

Source : jeu « Interventions réalisées par les services d'incendie et de secours »
(ministère de l'Intérieur, DGSCGC), data.gouv.fr, Licence Ouverte.
Un fichier CSV par année (2008 à la dernière année publiée), une ligne par SDIS (département).

Sert à : contrôler le volume de la BDIFF (colonne « Feux de végétations ») et donner le contexte
départemental. Ne donne ni heure, ni engins, ni détail par feu (voir docs/modele/catalogue.md).

Pièges laissés au staging : encodage Windows-1252, séparateur des milliers variable
(espace en 2016, « ? » en 2024), titres de ressources à la casse variable.

Usage : python extract/extract_sdis_interventions.py [année de début, 2016 par défaut]
"""

import re
import sys

from commun import deposer_dans_raw, ressources_data_gouv

JEU = "interventions-realisees-par-les-services-d-incendie-et-de-secours"
# Titre du type « interventions-SIS-2024 » ou « Interventions-SIS-2016 »
TITRE = re.compile(r"interventions-sis-(\d{4})", re.IGNORECASE)


def main():
    debut = int(sys.argv[1]) if len(sys.argv) > 1 else 2016
    print(f"Interventions des SDIS depuis {debut}")

    retenues = {}
    for ressource in ressources_data_gouv(JEU):
        titre = TITRE.fullmatch(ressource["title"].strip())
        if titre and int(titre[1]) >= debut:
            retenues[int(titre[1])] = ressource["url"]

    if not retenues:
        raise SystemExit("Aucun fichier trouvé : le producteur a peut-être changé le nom de ses ressources.")

    for annee, url in sorted(retenues.items()):
        # Nom fixé par l'année : certaines URL se terminent par « interventions.csv » sans année.
        deposer_dans_raw("sdis", f"interventions_{annee}.csv", url)


if __name__ == "__main__":
    main()
