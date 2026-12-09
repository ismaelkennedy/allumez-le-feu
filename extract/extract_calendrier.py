"""Vacances scolaires et jours fériés -> data/raw/calendrier/.

Sert à : l'indicateur I9 de la fiche KPI (départs d'origine humaine selon les vacances,
les jours fériés et le jour de la semaine). Le jour de la semaine se calcule depuis la date.

Sources (Licence Ouverte) :
  - vacances : jeu « Vacances scolaires par zones » (data.gouv.fr), un jour par ligne de 1990 à 2028,
    avec vacances oui/non pour les zones A, B et C. Toute la Nouvelle-Aquitaine est en zone A
    (académies de Bordeaux, Limoges et Poitiers).
    Pourquoi pas le jeu « Calendrier scolaire » de l'Éducation nationale : il ne couvre la métropole
    qu'à partir de l'année scolaire 2017-2018, alors que la BDIFF chargée commence en 2016.
    Contrôle fait en décembre 2026 sur 2017-2025 : les deux jeux concordent sur 3 025 jours sur 3 044 ;
    les écarts sont surtout le pont de l'Ascension, que l'Éducation nationale compte en vacances ;
  - jours fériés : API calendrier.api.gouv.fr (Etalab), métropole, de 2006 à 5 ans après l'année en cours.

Usage : python extract/extract_calendrier.py
"""

from commun import deposer_dans_raw, ressources_data_gouv

JEU_VACANCES = "vacances-scolaires-par-zones"
URL_JOURS_FERIES = "https://calendrier.api.gouv.fr/jours-feries/metropole.json"


def main():
    print("Calendrier : vacances scolaires et jours fériés")
    fichiers_csv = [r for r in ressources_data_gouv(JEU_VACANCES) if (r.get("format") or "").startswith("csv")]
    if len(fichiers_csv) != 1:
        raise SystemExit(f"{len(fichiers_csv)} fichiers CSV dans le jeu {JEU_VACANCES} au lieu d'un : à vérifier.")
    deposer_dans_raw("calendrier", "vacances_scolaires_zones.csv", fichiers_csv[0]["url"])
    deposer_dans_raw("calendrier", "jours_feries_metropole.json", URL_JOURS_FERIES)


if __name__ == "__main__":
    main()
