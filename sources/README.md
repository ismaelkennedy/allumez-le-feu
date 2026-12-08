# Récupérer les données

Les données téléchargées vont dans `data/`, qui est ignoré par Git : chacun lance les scripts chez lui. Seuls les contours et les centres des communes (`main/geo/`) sont suivis par Git.

Depuis la racine du projet, avec l'environnement Python activé :

```
python sources/telecharger_geo.py
python sources/telecharger_meteo.py
python sources/telecharger_meteo_des_forets.py
python sources/telecharger_osm.py
python sources/telecharger_pei.py
python sources/telecharger_firms.py
python sources/calculer_temps_trajet.py
python sources/calculer_contours_feux.py
python sources/telecharger_images_apres.py
python sources/telecharger_effis.py
```

Les scripts qui dépendent d'une année prennent 2025 par défaut. Pour une autre année : `python sources/telecharger_meteo.py 2024`.

| Script | Source | Fichiers produits | Utilisé par |
|---|---|---|---|
| `telecharger_geo.py` | france-geojson, geo.api.gouv.fr | `main/geo/` : contours de la région et des départements, centre et intercommunalité des communes | Carte, tableau de bord |
| `telecharger_meteo.py` | Météo-France, données quotidiennes (data.gouv.fr) | `data/meteo/` : température (RR-T-Vent) et humidité (autres-parametres) par station et par jour, 12 départements | Carte (zones), tableau de bord (redéfinir le seuil) |
| `telecharger_meteo_des_forets.py` | Météo-France, archives de la Météo des forêts (data.gouv.fr) | `data/meteo_des_forets/` : niveau de danger par département et par jour, de juin à septembre, depuis 2024 | Tableau de bord (seuil actuel, dans « Redéfinir le seuil ») |
| `telecharger_osm.py` | OpenStreetMap (API Overpass) | `data/osm/` : casernes et points d'eau incendie (citernes, bassins, points d'aspiration, poteaux incendie) | Tableau de bord (KPI de pilotage) |
| `telecharger_pei.py` | Points d'eau incendie des SDIS 16, 24 et 86, sur PIGMA (service WFS, sans compte) | `data/pei/pei_sdis.csv` : points d'eau de Charente, Dordogne et Vienne, types ramenés à ceux d'OpenStreetMap (poteaux `fire_hydrant`, réserves `water_tank`, points d'aspiration `suction_point`) ; points prescrits et indisponibles écartés | Tableau de bord (distance au point d'eau le plus proche), pas la carte |
| `calculer_temps_trajet.py` | OSRM (itinéraires sur OpenStreetMap) | `data/osrm/` : temps de trajet par la route depuis la caserne la plus proche, pour chaque commune touchée par un feu | Carte (infobulle des feux), tableau de bord (Q1) |
| `telecharger_firms.py` | NASA FIRMS, satellite VIIRS | `data/firms/` : points chauds détectés par satellite en France, avec date et heure | Pas encore : sert à suivre l'avancée des grands feux |
| `calculer_contours_feux.py` | Sentinel-2 niveau 2A (Copernicus), par le catalogue Earth Search, sans compte | `data/sentinel/contours_feux.geojson` : contour de chaque feu BDIFF de 1 ha ou plus, tracé par la baisse du NBR entre une image avant et une image après l'alerte, environ 20 m de précision. Les faux positifs vus à l'œil sont écartés à la main (`FAUX_POSITIFS`) | Carte (surface brûlée des feux au contour fiable, à la place du rond) |
| `telecharger_images_apres.py` | Sentinel-2 niveau 2A (Copernicus), image « visual », par le catalogue Earth Search, sans compte | `data/sentinel/apres/<Numéro>.jpg` et `data/sentinel/images_apres.json` : image en couleurs naturelles prise après chaque feu de `contours_feux.geojson` (carré de 10 km, 20 m par pixel), avec sa date et ses coins |
| `telecharger_effis.py` | EFFIS (Copernicus), contours des surfaces brûlées (service WFS, sans compte) | `data/effis/contours_feux.geojson` : contours EFFIS rattachés aux feux BDIFF de 1 ha ou plus (moins de 5 km, 3 jours, surface à un facteur 2 près) | Carte (contour du feu quand le nôtre n'est pas fiable) |

`commun.py` contient ce que les scripts partagent : téléchargement avec nouvel essai quand le serveur est surchargé, chemins du projet, liste des départements.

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
| | `Numéro` | Joindre le contour du feu (Sentinel-2 ou EFFIS) |
| | `Nature` | Cause du départ (tableau de bord, prévention) |
| | `Surface parcourue (m2)`, `Précision des surfaces` | Hectares brûlés, part des surfaces estimées |
| | `Surface forêt (m2)`, `Surface maquis garrigues (m2)`, `Autres surfaces naturelles hors forêt (m2)`, `Surfaces agricoles (m2)`, `Autres surfaces (m2)` | Ce qui brûle (tableau de bord) |
| | `Nombre de décès`, `Nombre de bâtiments totalement détruits`, `Nombre de bâtiments partiellement détruits` | Décès et bâtiments touchés |
| `main/geo/communes-nouvelle-aquitaine.csv` | `Code INSEE`, `lon`, `lat` | Position du feu (centre de la commune) |
| | `Intercommunalité` | Massif approché (tableau de bord) |
| `main/geo/departements-nouvelle-aquitaine.geojson` | `properties.code`, `properties.nom`, `geometry` | Zones météo par département, liste des territoires |
| `main/geo/region-nouvelle-aquitaine.geojson` | `geometry` | Voile grisé hors de la région |
| `data/meteo/Q_*_RR-T-Vent.csv.gz` | `NUM_POSTE`, `AAAAMMJJ`, `TX` | Température maximale du jour. Le département vient des 2 premiers chiffres de `NUM_POSTE` |
| `data/meteo/Q_*_autres-parametres.csv.gz` | `NUM_POSTE`, `AAAAMMJJ`, `UN` | Humidité minimale du jour |
| `data/meteo_des_forets/mdf_*.csv.gz` | `date`, `num_dep`, `niveau_j1` | Niveau de danger prévu pour le lendemain, rangé au jour où il s'applique |
| `data/osm/secours_nouvelle_aquitaine.csv` | `categorie`, `type`, `nom`, `lat`, `lon` | Casernes et points d'eau sur la carte, distance au point d'eau le plus proche (sans les poteaux `fire_hydrant` pour les points d'eau de massif) |
| `data/pei/pei_sdis.csv` | `type`, `lat`, `lon` | Distance au point d'eau le plus proche, avec ceux d'OpenStreetMap (sans les `fire_hydrant` pour les points d'eau de massif). `departement` est écrit mais pas lu |
| `data/osrm/temps_trajet_communes.csv` | `Code INSEE`, `minutes` | Trajet depuis la caserne (infobulle, KPI). `caserne` et `km_route` sont écrites mais pas lues |
| `data/sentinel/contours_feux.geojson` | `properties.Numéro`, `properties.fiable`, `geometry` | Contour du feu sur la carte, seulement s'il est fiable |
| `data/effis/contours_feux.geojson` | `properties.Numéro`, `geometry` | Contour du feu sur la carte quand celui de Sentinel-2 n'est pas fiable |
| `data/firms/viirs-snpp_*_France.csv` | Aucune pour l'instant | |
