"""Pipeline complet en une commande : extraction -> chargement dans la base (schéma raw) -> dbt build -> contours.

Usage (depuis la racine du dépôt, environnement activé) :
  python pipeline.py                        télécharge les sources, les charge, construit et teste la base
  python pipeline.py --sans-telechargement  repart des fichiers déjà dans data/raw/ : chargement et dbt build seuls
  python pipeline.py --contours             ajoute les contours Sentinel-2 et les images après feu (long)
  python pipeline.py --annees 2022 2025     années des contours (EFFIS, Sentinel-2) ; 2022 et 2025 par défaut

Chaque étape est un script qu'on peut aussi lancer seul (README.md). Les scripts sont idempotents :
relancer le pipeline ne réécrit que ce qui a changé chez le producteur. Arrêt à la première étape en échec.
"""

import argparse
import subprocess
import sys
from pathlib import Path

RACINE = Path(__file__).resolve().parent

EXTRACTION = [
    ["extract/extract_communes.py"],
    ["extract/extract_bdiff.py"],
    ["extract/extract_meteo_des_forets.py"],
    ["extract/extract_meteo_quotidienne.py"],
    ["extract/extract_geo_communes.py"],
    ["extract/extract_osm.py"],
    ["extract/extract_pei.py"],
    ["extract/extract_calendrier.py"],             # vacances scolaires et jours fériés
    ["extract/extract_sdis_interventions.py"],     # contrôle de volume SDIS / BDIFF
    ["extract/extract_boisement.py"],              # taux de boisement (massifs, pas encore dans dbt)
    ["extract/extract_zones_exposees.py"],         # zones exposées ARDFCI (pas encore dans dbt)
    ["extract/calculer_temps_trajet.py"],  # a besoin des communes (geo) et des casernes (OSM)
]
CONSTRUCTION = [
    ["extract/charger_raw.py"],
    ["-c", "from dbt.cli.main import cli; cli()", "build"],  # dbt build, avec le Python de l'environnement
]


def lancer(etape):
    print(f"\n=== python {' '.join(etape)}", flush=True)
    if subprocess.run([sys.executable, *etape], cwd=RACINE).returncode:
        sys.exit(f"Échec de l'étape : python {' '.join(etape)}")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--sans-telechargement", action="store_true", help="repartir des fichiers de data/raw/")
    parser.add_argument("--contours", action="store_true", help="calculer aussi les contours Sentinel-2 (long)")
    parser.add_argument("--annees", nargs="+", default=["2022", "2025"], help="années des contours des feux")
    options = parser.parse_args()

    # Partent des feux de la base, donc après dbt build.
    apres_base = []
    if not options.sans_telechargement:
        apres_base.append(["extract/extract_effis.py", *options.annees])
    if options.contours:
        apres_base.append(["extract/calculer_contours_feux.py", *options.annees])  # une dizaine de secondes par feu
        apres_base.append(["extract/extract_images_apres.py"])

    etapes = ([] if options.sans_telechargement else EXTRACTION) + CONSTRUCTION + apres_base
    if apres_base:
        etapes += CONSTRUCTION  # les contours reviennent dans la base : position des feux (int_feux_position)
    for etape in etapes:
        lancer(etape)
    print("\nPipeline terminé. Lancer l'app : streamlit run main/app.py")


if __name__ == "__main__":
    main()
