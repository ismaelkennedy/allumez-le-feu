# Récupérer les données

Les données téléchargées vont dans `data/`, qui est ignoré par Git : chacun lance les scripts chez lui. Seuls les contours et les centres des communes (`main/geo/`) sont suivis par Git.

Depuis la racine du projet, avec l'environnement Python activé :

```
python sources/telecharger_geo.py
python sources/telecharger_meteo.py
python sources/telecharger_meteo_des_forets.py
python sources/telecharger_osm.py
python sources/telecharger_firms.py
python sources/calculer_temps_trajet.py
python sources/telecharger_foret.py
```

Les scripts qui dépendent d'une année prennent 2025 par défaut. Pour une autre année : `python sources/telecharger_meteo.py 2024`.

| Script | Source | Fichiers produits | Utilisé par |
|---|---|---|---|
| `telecharger_geo.py` | france-geojson, geo.api.gouv.fr | `main/geo/` : contours de la région et des départements, centre des communes | Carte, tableau de bord |
| `telecharger_meteo.py` | Météo-France, données quotidiennes (data.gouv.fr) | `data/meteo/` : température (RR-T-Vent) et humidité (autres-parametres) par station et par jour, 12 départements | Carte (zones), tableau de bord (redéfinir le seuil) |
| `telecharger_meteo_des_forets.py` | Météo-France, archives de la Météo des forêts (data.gouv.fr) | `data/meteo_des_forets/` : niveau de danger par département et par jour, de juin à septembre, depuis 2024 | Tableau de bord (seuil actuel, dans « Redéfinir le seuil ») |
| `telecharger_osm.py` | OpenStreetMap (API Overpass) | `data/osm/` : casernes et points d'eau incendie (citernes, bassins, points d'aspiration, poteaux incendie) | Tableau de bord (KPI de pilotage) |
| `calculer_temps_trajet.py` | OSRM (itinéraires sur OpenStreetMap) | `data/osrm/` : temps de trajet par la route depuis la caserne la plus proche, pour chaque commune touchée par un feu | Carte (infobulle des feux), tableau de bord (Q1) |
| `telecharger_foret.py` | IGN, BD Forêt V2 (image WMS de la Géoplateforme) | `data/ign/` : végétation de la région en 3 niveaux d'inflammabilité (résineux et landes, forêts mélangées, feuillus), environ 300 m par pixel | Carte (végétation) |
| `telecharger_firms.py` | NASA FIRMS, satellite VIIRS | `data/firms/` : points chauds détectés par satellite en France, avec date et heure | Pas encore : sert à suivre l'avancée des grands feux |

`commun.py` contient ce que les scripts partagent : téléchargement avec nouvel essai quand le serveur est surchargé, chemins du projet, liste des départements.

## Colonnes utilisées

L'app (`main/donnees.py`, `main/app.py`, `main/tableau_de_bord.py`) ne lit que les colonnes ci-dessous. Les autres colonnes des fichiers ne servent pas encore.

### BDIFF (`data/Incendies.csv`)

| Colonne | Sert à |
|---|---|
| `Année` | Choisir l'année (carte, tableau de bord) |
| `Département` | Filtrer le territoire, regrouper par département, joindre la météo du jour |
| `Code INSEE` | Placer le feu au centre de sa commune, joindre le temps de trajet (aussi lu par `calculer_temps_trajet.py`) |
| `Nom de la commune` | Infobulle de la carte, tableaux par commune |
| `Date de première alerte` | Jour et mois du feu, jointure avec la météo et la Météo des forêts |
| `Surface parcourue (m2)` | Surface brûlée, convertie en hectares (`ha`) |
| `Précision des surfaces` | Part des surfaces estimées |
| `Décès ou bâtiments touchés`, `Nombre de bâtiments totalement détruits`, `Nombre de bâtiments partiellement détruits`, `Nombre de décès` | Dégâts aux habitations |
| `Surface forêt (m2)`, `Surface maquis garrigues (m2)`, `Autres surfaces naturelles hors forêt (m2)`, `Surfaces agricoles (m2)`, `Autres surfaces (m2)` | Type de végétation brûlée |

### Autres sources

| Fichier | Colonnes lues | Sert à |
|---|---|---|
| `main/geo/communes-nouvelle-aquitaine.csv` | `Code INSEE`, `lon`, `lat` | Position de chaque feu (centre de sa commune) |
| `main/geo/departements-nouvelle-aquitaine.geojson` | `properties.code`, `properties.nom`, `geometry` | Zones météo de la carte, liste des territoires |
| `main/geo/region-nouvelle-aquitaine.geojson` | `geometry` | Voile sur ce qui est hors de la région |
| `data/meteo/Q_*_RR-T-Vent.csv.gz` | `NUM_POSTE`, `AAAAMMJJ`, `TX` (température max) | Moyenne des stations par département et par jour ; les 2 premiers chiffres de `NUM_POSTE` donnent le département |
| `data/meteo/Q_*_autres-parametres.csv.gz` | `NUM_POSTE`, `AAAAMMJJ`, `UN` (humidité min) | Idem |
| `data/meteo_des_forets/mdf_*.csv.gz` | `date`, `num_dep`, `niveau_j1` | Niveau de danger rangé au lendemain de `date`, jour où il s'applique |
| `data/osm/secours_nouvelle_aquitaine.csv` | `categorie`, `type`, `nom`, `lat`, `lon` | Casernes et points d'eau ; les points d'eau de massif sont tous les `type` sauf `fire_hydrant` |
| `data/osrm/temps_trajet_communes.csv` | `Code INSEE`, `minutes` | Temps de trajet depuis la caserne ; `caserne` et `km_route` sont écrites mais pas lues |
| `data/ign/foret.json` (avec `foret_nouvelle_aquitaine.png`) | `bornes`, `classes[].nom`, `classes[].couleur` | Placement de l'image de végétation et sa légende |
| `data/firms/viirs-snpp_<année>_France.csv` | Aucune | Pas encore utilisé |

## La BDIFF se télécharge à la main

Le site de la BDIFF passe par un formulaire, sans lien de téléchargement direct :

1. Ouvrir bdiff.agriculture.gouv.fr, partie « Incendies ».
2. Choisir la période (dates de première alerte), « France entière » et le type de feu.
3. Exporter en CSV.
4. Enregistrer le fichier sous `data/Incendies.csv`.

Le fichier commence par 2 lignes de métadonnées (nombre de feux, critères) avant les titres de colonnes : l'app et le notebook les sautent.

## Colonnes utilisées

Les fichiers ont plus de colonnes que l'app n'en lit. Le staging dbt ne gardera que celles-ci (minimisation, voir `docs/decisions/choix-techno.md`).

| Fichier | Colonnes lues | Pour quoi faire |
|---|---|---|
| `data/Incendies.csv` (BDIFF) | `Année`, `Département`, `Code INSEE`, `Nom de la commune`, `Date de première alerte` | Filtrer par année et par territoire, placer le feu au centre de sa commune, le ranger au jour de son départ |
| | `Surface parcourue (m2)`, `Précision des surfaces` | Hectares brûlés, part des surfaces estimées |
| | `Surface forêt (m2)`, `Surface maquis garrigues (m2)`, `Autres surfaces naturelles hors forêt (m2)`, `Surfaces agricoles (m2)`, `Autres surfaces (m2)` | Ce qui brûle (tableau de bord) |
| | `Nombre de décès`, `Nombre de bâtiments totalement détruits`, `Nombre de bâtiments partiellement détruits` | Décès et bâtiments touchés |
| `main/geo/communes-nouvelle-aquitaine.csv` | `Code INSEE`, `lon`, `lat` | Position du feu (centre de la commune) |
| `main/geo/departements-nouvelle-aquitaine.geojson` | `properties.code`, `properties.nom`, `geometry` | Zones météo par département, liste des territoires |
| `main/geo/region-nouvelle-aquitaine.geojson` | `geometry` | Voile grisé hors de la région |
| `data/meteo/Q_*_RR-T-Vent.csv.gz` | `NUM_POSTE`, `AAAAMMJJ`, `TX` | Température maximale du jour. Le département vient des 2 premiers chiffres de `NUM_POSTE` |
| `data/meteo/Q_*_autres-parametres.csv.gz` | `NUM_POSTE`, `AAAAMMJJ`, `UN` | Humidité minimale du jour |
| `data/meteo_des_forets/mdf_*.csv.gz` | `date`, `num_dep`, `niveau_j1` | Niveau de danger prévu pour le lendemain, rangé au jour où il s'applique |
| `data/osm/secours_nouvelle_aquitaine.csv` | `categorie`, `type`, `nom`, `lat`, `lon` | Casernes et points d'eau sur la carte, distance au point d'eau le plus proche (sans les poteaux `fire_hydrant` pour les points d'eau de massif) |
| `data/osrm/temps_trajet_communes.csv` | `Code INSEE`, `minutes` | Trajet depuis la caserne (infobulle, KPI). `caserne` et `km_route` sont écrites mais pas lues |
| `data/ign/foret.json` | `bornes`, `classes` (`nom`, `couleur`) | Position de l'image de végétation et sa légende |
| `data/firms/viirs-snpp_*_France.csv` | Aucune pour l'instant | |
