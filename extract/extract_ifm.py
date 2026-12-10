"""Indice forêt météo (IFM) journalier sur la Nouvelle-Aquitaine -> data/raw/copernicus/.

Source : « Fire danger indices historical data from the Copernicus Emergency Management Service »
(jeu cems-fire-historical-v1, ECMWF / Copernicus), service EWDS. Réanalyse ERA5, maille de 0,25° (~25 km).
Licence Copernicus : libre avec citation « Copernicus Emergency Management Service, ECMWF ».
Variable : fwinx = Fire Weather Index, l'indice canadien dont l'IFM de Météo-France est la version française.

Sert à : comparer les feux « à météo égale » (docs/kpi/kpi.md) sur toutes les années de la BDIFF, alors que la
Météo des forêts n'existe que depuis juin 2024. C'est un indice purement météorologique, à la maille de
~25 km : un IFM de zone, pas de commune.

Compte nécessaire : compte gratuit sur ewds.climate.copernicus.eu, licence du jeu acceptée, clé dans
~/.cdsapirc (hors du projet, jamais versionnée). Chaque demande attend quelques minutes dans la file
de Copernicus : on demande une année par requête, 3 à la fois.

Deux fichiers par année :
  - fwi_AAAA.nc  : le NetCDF tel que livré (couche raw) ;
  - fwi_AAAA.csv : le même contenu à plat (date, lat, lon, ifm), que DuckDB sait lire. Longitudes
    ramenées de [0, 360] à [-180, 180].
Une année déjà téléchargée n'est pas redemandée (une année passée ne change plus) ; --force pour tout
redemander. L'année en cours n'est jamais complète : elle est redemandée à chaque lancement.

Usage : python extract/extract_ifm.py [année de début, 2016 par défaut] [année de fin, l'an dernier par défaut]
        python extract/extract_ifm.py 2016 2025 --force
"""

import io
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

from commun import RAW, deposer_contenu

JEU = "cems-fire-historical-v1"
URL = f"https://ewds.climate.copernicus.eu/datasets/{JEU}"
# Nouvelle-Aquitaine avec une marge d'une maille : nord, ouest, sud, est (degrés).
ZONE = [47.4, -2.1, 42.5, 2.9]
DOSSIER = RAW / "copernicus"


def demande(annee, type_jeu):
    return {
        "product_type": "reanalysis",
        "variable": ["fire_weather_index"],
        "dataset_type": type_jeu,
        "system_version": ["4_1"],
        "year": [str(annee)],
        "month": [f"{m:02d}" for m in range(1, 13)],
        "day": [f"{j:02d}" for j in range(1, 32)],
        "grid": "0.25/0.25",
        "area": ZONE,
        "data_format": "netcdf",
    }


def en_csv(chemin_nc):
    """Le NetCDF à plat : une ligne par jour et par maille, IFM arrondi à 0,1."""
    import xarray as xr

    with xr.open_dataset(chemin_nc) as jeu:
        table = jeu["fwinx"].to_dataframe().reset_index()
    table = table.dropna(subset=["fwinx"])
    table["lon"] = ((table["longitude"] + 180) % 360) - 180
    table = table.rename(columns={"valid_time": "date", "latitude": "lat", "fwinx": "ifm"})
    table["date"] = table["date"].dt.date
    table["ifm"] = table["ifm"].round(1)
    table = table[["date", "lat", "lon", "ifm"]].sort_values(["date", "lat", "lon"])
    tampon = io.StringIO()
    table.to_csv(tampon, index=False)
    return tampon.getvalue().encode("utf-8")


def telecharger_annee(annee):
    import cdsapi

    client = cdsapi.Client(quiet=True)
    with tempfile.TemporaryDirectory() as dossier_temporaire:
        chemin = Path(dossier_temporaire) / f"fwi_{annee}.nc"
        # Jeu consolidé d'abord ; les mois les plus récents n'existent parfois qu'en version intermédiaire.
        for type_jeu in ("consolidated_dataset", "intermediate_dataset"):
            try:
                client.retrieve(JEU, demande(annee, type_jeu), str(chemin))
                break
            except Exception as erreur:  # le message de l'API dit pourquoi : on l'affiche et on essaie l'autre
                print(f"  {annee} ({type_jeu}) : {erreur}")
        else:
            return f"{annee} : échec"
        deposer_contenu("copernicus", f"fwi_{annee}.nc", chemin.read_bytes(), URL)
        deposer_contenu("copernicus", f"fwi_{annee}.csv", en_csv(chemin), URL)
    return f"{annee} : ok"


def main():
    arguments = [a for a in sys.argv[1:] if not a.startswith("--")]
    force = "--force" in sys.argv
    debut = int(arguments[0]) if arguments else 2016
    fin = int(arguments[1]) if len(arguments) > 1 else date.today().year - 1

    annees = [
        annee for annee in range(debut, fin + 1)
        if force or annee >= date.today().year or not (DOSSIER / f"fwi_{annee}.csv").exists()
    ]
    print(f"IFM Copernicus {debut}-{fin} : {len(annees)} année(s) à demander {annees}")
    if not annees:
        return
    with ThreadPoolExecutor(3) as pool:
        resultats = list(pool.map(telecharger_annee, annees))
    print("\n".join(resultats))
    if any("échec" in r for r in resultats):
        sys.exit(1)


if __name__ == "__main__":
    main()
