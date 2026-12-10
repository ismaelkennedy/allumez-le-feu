"""Chargement : copie les fichiers de data/raw/ dans le schéma raw de la base (data/warehouse/feux.duckdb).

Une table par source, telle quelle : tout en texte, mêmes colonnes, plus _loaded_at (date du chargement).
Les modèles dbt partent de ces tables (models/staging/_sources.yml).
Chaque lancement remplace toutes les tables en une seule transaction : en cas d'erreur, la base garde
le chargement précédent.

Seule entorse au « tel quel » : la météo quotidienne est publiée depuis 1950, on ne charge que les jours
depuis 2016, comme stg_meteo_quotidienne (sinon 11 millions de lignes et 480 Mo de plus, inutilisés).

Les contours des feux (EFFIS, Sentinel-2) partent des feux de la base : ils n'existent qu'après un premier
`dbt build`. Absents, leurs tables sont créées vides ; pipeline.py recharge la base une fois les contours calculés.
Les images après feu restent des fichiers, lus directement par la carte.

À lancer après les scripts extract_*.py et calculer_temps_trajet.py, avant `dbt build`.
Usage : python extract/charger_raw.py
"""

import os

import duckdb
import yaml

from commun import BASE, RACINE

COG = yaml.safe_load((RACINE / "dbt_project.yml").read_text(encoding="utf-8"))["vars"]["millesime_cog"]
COLONNES_BDIFF = ", ".join(f"'c{i:02}'" for i in range(1, 25))
METEO = "delim = ';', all_varchar = true, union_by_name = true, filename = true"

# Table du schéma raw -> lecture des fichiers (chemins depuis la racine du dépôt).
TABLES = {
    # 2 ou 3 lignes d'informations avant les titres selon l'export : colonnes nommées c01 à c24,
    # stg_bdiff_incendies ne garde que les lignes qui commencent par une année.
    "bdiff_incendies": (
        "read_csv('data/raw/bdiff/incendies_france_*.csv', header = false, all_varchar = true, delim = ';', "
        "quote = '\"', escape = '\"', null_padding = true, strict_mode = false, filename = true, "
        f"names = [{COLONNES_BDIFF}])"
    ),
    # Le format change selon la saison : union_by_name aligne les colonnes.
    "meteo_des_forets_bulletins": (
        "read_csv('data/raw/meteo_des_forets/mdf_*.csv.gz', union_by_name = true, all_varchar = true, filename = true)"
    ),
    "cog_communes": f"read_csv('data/raw/cog/{COG}/v_commune_{COG}.csv', all_varchar = true)",
    "cog_communes_depuis_1943": f"read_csv('data/raw/cog/{COG}/v_commune_depuis_1943.csv', all_varchar = true)",
    "cog_mouvements": f"read_csv('data/raw/cog/{COG}/v_mvt_commune_{COG}.csv', all_varchar = true)",
    "cog_departements": f"read_csv('data/raw/cog/{COG}/v_departement_{COG}.csv', all_varchar = true)",
    "cog_regions": f"read_csv('data/raw/cog/{COG}/v_region_{COG}.csv', all_varchar = true)",
    "meteo_quotidienne_temperatures": (
        f"read_csv('data/raw/meteo_quotidienne/Q_*_RR-T-Vent.csv.gz', {METEO}) where \"AAAAMMJJ\" >= '20160101'"
    ),
    "meteo_quotidienne_autres_parametres": (
        f"read_csv('data/raw/meteo_quotidienne/Q_*_autres-parametres.csv.gz', {METEO}) where \"AAAAMMJJ\" >= '20160101'"
    ),
    # Documents JSON gardés en texte : les balises varient d'un objet à l'autre, le staging en tire ce qui sert.
    "osm_secours": "read_text('data/raw/osm/secours_nouvelle_aquitaine.json')",
    "pei_sdis": "read_text('data/raw/pei/pei_*.geojson')",
    "geo_communes": "read_json('data/raw/geo/communes.json', maximum_object_size = 100000000)",
    "osrm_temps_trajet": "read_csv('data/raw/osrm/temps_trajet_communes.csv', all_varchar = true)",
    # Calendrier : un jour par ligne (vacances) ; objet JSON { date : nom } gardé en texte (jours fériés).
    "calendrier_vacances": "read_csv('data/raw/calendrier/vacances_scolaires_zones.csv', all_varchar = true)",
    "calendrier_jours_feries": "read_text('data/raw/calendrier/jours_feries_metropole.json')",
    # Interventions des SDIS : Windows-1252, séparateurs de milliers variables, nettoyés dans le staging.
    "sdis_interventions": (
        "read_csv('data/raw/sdis/interventions_*.csv', delim = ';', encoding = 'latin-1', header = true, "
        "all_varchar = true, union_by_name = true)"
    ),
    # Une ligne par téléchargement (date, fichier, statut, empreinte) : d'où vient chaque donnée.
    "journal_chargement": "read_csv('data/raw/_journal_chargement.csv', all_varchar = true)",
}
CONTOURS = {
    "contours_effis": "data/raw/effis/contours_feux.geojson",
    "contours_sentinel": "data/raw/sentinel/contours_feux.geojson",
}


def main():
    os.chdir(RACINE)  # chemins relatifs : la colonne filename garde « data/raw/... », quel que soit le poste
    # IFM Copernicus : téléchargé à part (compte EWDS, extract_ifm.py). Absent, sa table est créée vide.
    if list((RACINE / "data/raw/copernicus").glob("fwi_*.csv")):
        TABLES["ifm_copernicus"] = "read_csv('data/raw/copernicus/fwi_*.csv', all_varchar = true)"
    else:
        TABLES["ifm_copernicus"] = "(select '' as date, '' as lat, '' as lon, '' as ifm limit 0)"
    for table, chemin in CONTOURS.items():
        existe = (RACINE / chemin).exists()
        TABLES[table] = f"read_text('{chemin}')" if existe else "(select '' as filename, '' as content limit 0)"
    BASE.parent.mkdir(parents=True, exist_ok=True)
    print(f"Chargement de data/raw/ dans {BASE.relative_to(RACINE)} (schéma raw)")
    with duckdb.connect(str(BASE)) as connexion:
        connexion.begin()
        connexion.execute("create schema if not exists raw")
        for table, lecture in TABLES.items():
            connexion.execute(
                f"create or replace table raw.{table} as select *, current_timestamp as _loaded_at from {lecture}"
            )
            lignes = connexion.execute(f"select count(*) from raw.{table}").fetchone()[0]
            print(f"  raw.{table} : {lignes} lignes", flush=True)
        connexion.commit()


if __name__ == "__main__":
    main()
