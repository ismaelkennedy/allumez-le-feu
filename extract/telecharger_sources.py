"""Télécharge toutes les sources du projet, dans le bon ordre, en une commande.

Ce script ne télécharge rien lui-même : il lance les scripts d'extraction de extract/, qui
déposent chaque source telle quelle dans data/raw/<source>/ et la notent dans le journal
data/raw/_journal_chargement.csv. Relancer ne change rien si les sources n'ont pas changé.

Deux phases :
  1. avant `dbt build` : les sources, puis le temps de trajet (il a besoin des communes et d'OSM) ;
  2. après `dbt build` (--apres-dbt) : les contours et les images des feux, qui partent des feux de la base.

Une source en échec ne bloque pas les autres : le résumé final dit quoi relancer.

Usage :
  python extract/telecharger_sources.py --liste           # voir les sources
  python extract/telecharger_sources.py --essai           # voir ce qui serait lancé
  python extract/telecharger_sources.py                   # phase 1 (tout, ~10 min la première fois)
  python extract/telecharger_sources.py --sources calendrier,sdis
  python extract/telecharger_sources.py --debut 2006      # BDIFF, météo et SDIS depuis 2006
  dbt build
  python extract/telecharger_sources.py --apres-dbt       # phase 2 (contours, long)

--debut ne change que le téléchargement : le staging filtre encore à partir de 2016.
"""

import argparse
import subprocess
import sys
import time
from datetime import date
from pathlib import Path

DOSSIER = Path(__file__).resolve().parent
RACINE = DOSSIER.parent


def sources(debut, fin, annees_contours):
    """(clé, description, script, arguments, phase) dans l'ordre de lancement."""
    return [
        ("communes", "Référentiel des communes (COG INSEE)", "extract_communes.py", [], 1),
        ("bdiff", f"Feux de forêt BDIFF, France, {debut}-{fin}", "extract_bdiff.py", [debut, fin], 1),
        ("meteo_des_forets", "Niveau de danger Météo des forêts", "extract_meteo_des_forets.py", [], 1),
        ("meteo_quotidienne", f"Météo quotidienne Nouvelle-Aquitaine depuis {debut}",
         "extract_meteo_quotidienne.py", [debut], 1),
        ("geo_communes", "Centre et intercommunalité des communes", "extract_geo_communes.py", [], 1),
        ("osm", "Casernes et points d'eau (OpenStreetMap)", "extract_osm.py", [], 1),
        ("pei", "Points d'eau des SDIS 16, 24, 64 et 86 (PIGMA)", "extract_pei.py", [], 1),
        ("calendrier", "Vacances scolaires et jours fériés", "extract_calendrier.py", [], 1),
        ("sdis", f"Interventions des SDIS depuis {debut}", "extract_sdis_interventions.py", [debut], 1),
        ("boisement", "Taux de boisement communal (IGN)", "extract_boisement.py", [], 1),
        ("zones_exposees", "Zones exposées au feu de forêt (ARDFCI)", "extract_zones_exposees.py", [], 1),
        ("ifm", f"IFM Copernicus {debut}-{fin} (compte EWDS, files d'attente)", "extract_ifm.py", [debut, fin], 1),
        ("temps_trajet", "Temps de trajet caserne -> commune (OSRM, ~5 min)", "calculer_temps_trajet.py", [], 1),
        ("effis", f"Contours EFFIS {' '.join(map(str, annees_contours))}", "extract_effis.py", annees_contours, 2),
        ("contours", f"Contours Sentinel-2 {' '.join(map(str, annees_contours))} (long)",
         "calculer_contours_feux.py", annees_contours, 2),
        ("images_apres", "Image Sentinel-2 après chaque feu (après les contours)", "extract_images_apres.py", [], 2),
    ]


def main():
    parseur = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parseur.add_argument("--debut", type=int, default=2016, help="première année (défaut 2016)")
    parseur.add_argument("--fin", type=int, default=date.today().year - 1,
                         help="dernière année de la BDIFF (défaut : l'année dernière, la seule complète)")
    parseur.add_argument("--annees-contours", type=int, nargs="+", default=[2022, 2025],
                         help="années des contours de feux (défaut 2022 2025)")
    parseur.add_argument("--sources", default="", help="clés séparées par des virgules (défaut : toute la phase)")
    parseur.add_argument("--apres-dbt", action="store_true", help="phase 2 : contours, après `dbt build`")
    parseur.add_argument("--essai", action="store_true", help="afficher sans lancer")
    parseur.add_argument("--liste", action="store_true", help="lister les sources et quitter")
    arguments = parseur.parse_args()

    catalogue = sources(arguments.debut, arguments.fin, arguments.annees_contours)

    if arguments.liste:
        for cle, description, script, _, phase in catalogue:
            moment = "avant dbt build" if phase == 1 else "après dbt build"
            print(f"{cle:18} {description:55} {script:32} {moment}")
        return

    phase = 2 if arguments.apres_dbt else 1
    if arguments.sources:
        demandees = [s.strip() for s in arguments.sources.split(",") if s.strip()]
        inconnues = sorted(set(demandees) - {s[0] for s in catalogue})
        if inconnues:
            sys.exit(f"Sources inconnues : {inconnues}. Voir --liste")
        a_lancer = [s for s in catalogue if s[0] in demandees]
    else:
        a_lancer = [s for s in catalogue if s[4] == phase]

    echecs = []
    for cle, description, script, parametres, _ in a_lancer:
        commande = [sys.executable, str(DOSSIER / script), *map(str, parametres)]
        print(f"\n[{cle}] {description}", flush=True)
        if arguments.essai:
            print("   " + " ".join(commande[1:]))
            continue
        debut = time.monotonic()
        resultat = subprocess.run(commande, cwd=RACINE)
        duree = time.monotonic() - debut
        if resultat.returncode != 0:
            print(f"   ÉCHEC (code {resultat.returncode}, {duree:.0f} s)")
            echecs.append(cle)
        else:
            print(f"   ok ({duree:.0f} s)")

    if arguments.essai:
        return
    print("\nTerminé.")
    if echecs:
        print(f"Échecs : {', '.join(echecs)}. Relancer avec : --sources {','.join(echecs)}")
        sys.exit(1)
    if phase == 1 and not arguments.sources:
        print("Étape suivante : dbt build, puis python extract/telecharger_sources.py --apres-dbt")


if __name__ == "__main__":
    main()
