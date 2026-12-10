# Généalogie des données

Origine et transformations de chaque table et de chaque colonne produite par le pipeline, de la source jusqu'aux
tables lues par l'application. Périmètre : BDIFF 2016-2025, COG 2026.

Voir aussi : [glossaire](glossaire.md), [catalogue](catalogue.md).

## 1. Vue d'ensemble

```mermaid
flowchart LR
    SRC["<b>Sources</b><br/>BDIFF<br/>COG INSEE<br/>Météo des forêts<br/>Météo-France quotidienne<br/>API Découpage administratif<br/>OpenStreetMap<br/>PEI des SDIS (PIGMA)<br/>OSRM<br/>Calendrier scolaire, jours fériés<br/>Interventions des SIS<br/>EFFIS<br/>Sentinel-2"]
    BRZ["<b>Bronze</b><br/>data/raw/<br/>fichiers bruts"]
    STG["<b>Silver · staging</b><br/>stg_bdiff_incendies<br/>stg_cog_communes<br/>stg_cog_communes_historique<br/>stg_cog_mouvements<br/>stg_cog_departements<br/>stg_cog_regions<br/>stg_meteo_des_forets<br/>stg_meteo_quotidienne<br/>stg_geo_communes<br/>stg_osm_secours<br/>stg_pei_sdis<br/>stg_temps_trajet<br/>stg_calendrier_vacances<br/>stg_calendrier_jours_feries<br/>stg_sdis_interventions"]
    INT["<b>Silver · intermediate</b><br/>int_feux_rattachement_communes<br/>int_feux_communes<br/>int_feux_rejets<br/>int_feux_niveau_danger<br/>int_meteo_departement_jour<br/>int_feux_position<br/>int_feux_distance_point_eau<br/>int_calendrier_jours<br/>int_ifm_cases<br/>int_ifm_departement_jour"]
    GLD["<b>Gold · marts</b><br/>fct_feux<br/>fct_jours_departement<br/>fct_vent_stations<br/>fct_controle_sdis_bdiff<br/>dim_secours"]
    APP["<b>Application</b><br/>carte<br/>tableau de bord"]
    GEO["<b>Contours · hors base</b><br/>effis/contours_feux.geojson<br/>sentinel/contours_feux.geojson"]
    SRC --> BRZ --> STG --> INT --> GLD --> APP
    INT --> GEO
    SRC --> GEO
    GEO --> APP
    ATT["<b>Téléchargées, pas encore dans dbt</b><br/>ign/taux_boisement<br/>ardfci/zones_exposees"]
    SRC --> ATT
```

| Couche | Outil | Rôle |
|---|---|---|
| Bronze | Python (`extract/`) | Dépôt des sources telles que publiées, avec journal de chargement |
| Silver · staging | dbt (vues, sauf `stg_meteo_quotidienne` en table) | Typage, renommage, conversion d'unités, une table par source |
| Silver · intermediate | dbt (tables) | Rattachements et calculs entre sources |
| Gold · marts | dbt (tables) | Tables lues par l'application |

## 2. Lignée des tables

### Bronze

| Fichier | Source | Script |
|---|---|---|
| `bdiff/incendies_france_2016_2025.csv` | BDIFF | `extract_bdiff.py` |
| `cog/2026/v_commune_2026.csv`, `v_commune_depuis_1943.csv`, `v_mvt_commune_2026.csv`, `v_departement_2026.csv`, `v_region_2026.csv` | COG INSEE | `extract_communes.py` |
| `meteo_des_forets/mdf_AAAA.csv.gz` | Météo des forêts | `extract_meteo_des_forets.py` |
| `meteo_quotidienne/Q_<dép>_<période>_RR-T-Vent.csv.gz`, `..._autres-parametres.csv.gz` | Météo-France | `extract_meteo_quotidienne.py` |
| `geo/communes.json` | API Découpage administratif | `extract_geo_communes.py` |
| `osm/secours_nouvelle_aquitaine.json` | OpenStreetMap (Overpass) | `extract_osm.py` |
| `osrm/temps_trajet_communes.csv` | OSRM, à partir de `geo/communes.json` et `osm/secours_nouvelle_aquitaine.json` | `calculer_temps_trajet.py` |
| `pei/pei_<dép>.geojson` (16, 24, 64, 86) | PEI des SDIS, WFS PIGMA | `extract_pei.py` |
| `calendrier/vacances_scolaires_zones.csv`, `calendrier/jours_feries_metropole.json` | data.gouv.fr, calendrier.api.gouv.fr | `extract_calendrier.py` |
| `sdis/interventions_AAAA.csv` | Interventions des SIS (data.gouv.fr) | `extract_sdis_interventions.py` |
| `ign/taux_boisement_<dép>.json` | IGN, Observatoire des forêts (pas encore lu par dbt) | `extract_boisement.py` |
| `ardfci/zones_exposees.geojson` | ARDFCI, WFS PIGMA (pas encore lu par dbt) | `extract_zones_exposees.py` |
| `copernicus/fwi_AAAA.nc`, `fwi_AAAA.csv` | IFM Copernicus, EWDS (lu par dbt : `stg_ifm_copernicus`) | `extract_ifm.py` |
| `effis/effis_2022.geojson`, `effis_2025.geojson` | EFFIS (WFS), un fichier par année | `extract_effis.py` |
| Images Sentinel-2 | Catalogue STAC Element 84, lues à distance (non stockées) | `calculer_contours_feux.py` |

### Silver · staging

| Table | Entrée | Traitement | Grain |
|---|---|---|---|
| `stg_bdiff_incendies` | `bdiff/*.csv` | Lignes d'en-tête écartées ; surfaces m² → ha ; date-heure typée ; `id_feu` = année-département-numéro | un feu |
| `stg_cog_communes` | `v_commune_2026.csv` | Communes de plein exercice (`TYPECOM = COM`) | une commune |
| `stg_cog_communes_historique` | `v_commune_depuis_1943.csv` | Communes de plein exercice ; périodes de durée nulle écartées | une commune × une période |
| `stg_cog_mouvements` | `v_mvt_commune_2026.csv` | Typage des événements (fusion, changement de code...) | un événement |
| `stg_cog_departements` | `v_departement_2026.csv` | Renommage | un département |
| `stg_cog_regions` | `v_region_2026.csv` | Renommage | une région |
| `stg_meteo_des_forets` | `mdf_*.csv.gz` | Code département sur 2 caractères ; `date_niveau` = date du bulletin + 1 jour ; niveau `niveau_j1` | un département × un jour |
| `stg_meteo_quotidienne` | `Q_*_RR-T-Vent`, `Q_*_autres-parametres` | Jointure des deux fichiers par station et jour ; depuis 2016 ; mesures de qualité 0 ou 1 seulement ; département = 2 premiers chiffres de la station | une station × un jour |
| `stg_geo_communes` | `geo/communes.json` | Extraction du centre (lat, lon) et de l'EPCI | une commune |
| `stg_osm_secours` | `osm/*.json` | `amenity=fire_station` → caserne ; balise `emergency` → point d'eau ; position ou centre de l'objet | un objet OSM |
| `stg_pei_sdis` | `pei/*.geojson` | Type de chaque SDIS ramené aux catégories OSM (`fire_hydrant`, `water_tank`, `suction_point`) ; points prescrits et indisponibles écartés | un point d'eau |
| `stg_temps_trajet` | `osrm/*.csv` | Typage | une commune |
| `stg_calendrier_vacances` | `calendrier/vacances_scolaires_zones.csv` | `est_vacances_zone_a` (texte `True` → booléen), nom des vacances | un jour |
| `stg_calendrier_jours_feries` | `calendrier/jours_feries_metropole.json` | Objet JSON date → nom éclaté en lignes | un jour férié |
| `stg_sdis_interventions` | `sdis/interventions_*.csv` | Encodage Windows-1252 ; séparateurs de milliers retirés ; BSPP → 75, BMPM → 13 ; code département sur 2 caractères | un SDIS × une année |

### Silver · intermediate

| Table | Entrées | Traitement | Grain |
|---|---|---|---|
| `int_feux_rattachement_communes` | `stg_bdiff_incendies`, `stg_cog_mouvements`, `stg_cog_communes_historique`, `stg_cog_communes` | Suivi des événements du COG postérieurs au feu jusqu'à la commune actuelle ; statut du rattachement | un code déclaré × une date |
| `int_feux_communes` | `stg_bdiff_incendies`, `int_feux_rattachement_communes`, `stg_cog_communes`, `stg_cog_departements`, `stg_cog_regions` | Feux rattachés à la commune, au département et à la région actuels | un feu |
| `int_feux_rejets` | `stg_bdiff_incendies`, `int_feux_rattachement_communes`, `int_feux_communes` | Feux non rattachables, avec motif (0 ligne) | un feu |
| `int_feux_niveau_danger` | `int_feux_communes`, `stg_meteo_des_forets` | Jointure sur département déclaré et date d'alerte ; motif si niveau absent | un feu |
| `int_meteo_departement_jour` | `stg_meteo_quotidienne` | Moyenne des stations par département et par jour | un département × un jour |
| `int_feux_position` | `int_feux_communes`, `stg_contours_feux`, `stg_geo_communes` | Centre de la surface brûlée quand le feu a un contour, sinon centre de la commune actuelle | un feu |
| `int_feux_distance_point_eau` | `int_feux_position`, `stg_osm_secours`, `stg_pei_sdis` | Distance de chaque feu de Nouvelle-Aquitaine au point d'eau le plus proche, avec et sans poteaux incendie, dans un rayon de 30 km | un feu |
| `int_ifm_cases` | `int_feux_position`, `stg_geo_communes` | Case de la grille IFM (0,25°) la plus proche de chaque feu et de chaque commune de Nouvelle-Aquitaine | un point |
| `int_ifm_departement_jour` | `int_ifm_cases`, `stg_ifm_copernicus` | Moyenne des cases des communes du département | un département × un jour |
| `int_calendrier_jours` | `stg_calendrier_vacances`, `stg_calendrier_jours_feries` | Jour de la semaine, week-end, vacances zone A, jour férié (vide hors des années du fichier des jours fériés) | un jour |

### Gold · marts

| Table | Entrées | Traitement | Grain |
|---|---|---|---|
| `fct_feux` | `int_feux_communes`, `int_feux_niveau_danger`, `stg_geo_communes`, `stg_temps_trajet`, `int_feux_position`, `int_feux_distance_point_eau`, `int_calendrier_jours`, `int_ifm_cases`, `stg_ifm_copernicus` | Jointures sur `id_feu`, sur la commune actuelle et sur la date d'alerte | un feu |
| `fct_jours_departement` | `stg_cog_departements`, `int_feux_communes`, `stg_meteo_des_forets`, `int_meteo_departement_jour`, `int_calendrier_jours` | Calendrier complet (départements × jours des années BDIFF) ; agrégation des feux par jour ; 0 si aucun feu | un département × un jour |
| `fct_vent_stations` | `stg_meteo_quotidienne` | Stations qui mesurent le vent et sa direction | une station × un jour |
| `fct_controle_sdis_bdiff` | `stg_sdis_interventions`, `int_feux_communes`, `stg_cog_departements` | Feux de végétation SDIS et feux BDIFF par département actuel et par année, années communes aux deux sources | un département × une année |
| `dim_secours` | `stg_osm_secours`, `stg_pei_sdis` | Casernes et points d'eau OSM, plus les points d'eau des SDIS ; indicateur point d'eau de massif | une caserne ou un point d'eau |

### Hors base

| Fichier | Entrées | Traitement | Script |
|---|---|---|---|
| `sentinel/contours_feux.geojson` | `int_feux_communes`, `geo/communes.json`, images Sentinel-2 | Baisse du NBR > 0,27 entre images avant et après le feu ; tache la plus proche de la surface BDIFF ; feux ≥ 1 ha de Nouvelle-Aquitaine (338 contours pour 2022 et 2025, dont 19 fiables) | `calculer_contours_feux.py` |
| `effis/contours_feux.geojson` | `int_feux_communes`, `geo/communes.json`, contours EFFIS | Appariement : < 5 km, ± 3 jours, surface à un facteur 2 près (38 contours : 27 en 2022, 11 en 2025) | `extract_effis.py` |

## 3. Lignée des colonnes

### `fct_feux`

| Colonne | Source · champ d'origine | Chemin | Transformation |
|---|---|---|---|
| `id_feu` | BDIFF · Année, Département, Numéro | stg_bdiff → int_feux_communes | Concaténation année-département-numéro |
| `numero` | BDIFF · Numéro | stg_bdiff → int_feux_communes | Entier |
| `annee` | BDIFF · Année | stg_bdiff → int_feux_communes | Entier |
| `date_heure_alerte` | BDIFF · Date de première alerte | stg_bdiff → int_feux_communes | Texte → date-heure |
| `date_alerte` | BDIFF · Date de première alerte | stg_bdiff → int_feux_communes | Date seule |
| `jour_semaine`, `est_weekend` | Calculé | int_calendrier_jours | Jour ISO de la date d'alerte (1 lundi … 7 dimanche) ; samedi ou dimanche |
| `est_ferie` | calendrier.api.gouv.fr | stg_calendrier_jours_feries → int_calendrier_jours | Jour férié de métropole ; vide en outre-mer et hors des années du fichier |
| `est_vacances_scolaires` | Vacances scolaires · vacances_zone_a | stg_calendrier_vacances → int_calendrier_jours | Zone A ; rempli seulement en Nouvelle-Aquitaine (`code_region = 75`) |
| `code_commune_declare` | BDIFF · Code INSEE | stg_bdiff → int_feux_communes | Aucune |
| `code_commune` | BDIFF · Code INSEE + COG · mouvements | int_feux_rattachement_communes → int_feux_communes | Commune actuelle (millésime 2026) |
| `statut_rattachement` | Calculé | int_feux_rattachement_communes → int_feux_communes | Code actuel / rattaché via les mouvements / code périmé rattaché |
| `nom_commune` | COG · v_commune · LIBELLE | stg_cog_communes → int_feux_communes | Aucune |
| `code_departement` | COG · v_commune · DEP | stg_cog_communes → int_feux_communes | Département de la commune actuelle |
| `nom_departement` | COG · v_departement · LIBELLE | stg_cog_departements → int_feux_communes | Aucune |
| `code_region` | COG · v_commune · REG | stg_cog_communes → int_feux_communes | Région de la commune actuelle |
| `nom_region` | COG · v_region · LIBELLE | stg_cog_regions → int_feux_communes | Aucune |
| `intercommunalite` | API Découpage administratif · epci.nom | stg_geo_communes | Jointure sur la commune actuelle |
| `lat`, `lon`, `source_position` | Contours (Sentinel-2, EFFIS) ou API Découpage administratif | stg_contours_feux, stg_geo_communes → int_feux_position | Centre de la surface brûlée si le feu a un contour, sinon centre de la commune actuelle |
| `surface_parcourue_ha` | BDIFF · Surface parcourue (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `depasse_1ha` | BDIFF · Surface parcourue (m2) | calculé dans fct_feux | `surface_parcourue_ha >= 1` |
| `precision_surfaces` | BDIFF · Précision des surfaces | stg_bdiff → int_feux_communes | Minuscules |
| `surface_foret_ha` | BDIFF · Surface forêt (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_maquis_garrigues_ha` | BDIFF · Surface maquis garrigues (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_autres_naturelles_ha` | BDIFF · Autres surfaces naturelles hors forêt (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_agricole_ha` | BDIFF · Surfaces agricoles (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_autres_ha` | BDIFF · Autres surfaces (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `cause` | BDIFF · Nature | stg_bdiff → int_feux_communes | Aucune (vide = non renseignée) |
| `deces_ou_batiments_touches` | BDIFF · décès et bâtiments | stg_bdiff → int_feux_communes | Au moins un décès ou un bâtiment détruit ou partiellement détruit (63 feux) |
| `nb_deces` | BDIFF · Nombre de décès | stg_bdiff → int_feux_communes | Entier |
| `nb_batiments_detruits` | BDIFF · Nombre de bâtiments totalement détruits | stg_bdiff → int_feux_communes | Entier |
| `nb_batiments_partiellement_detruits` | BDIFF · Nombre de bâtiments partiellement détruits | stg_bdiff → int_feux_communes | Entier |
| `niveau_danger` | Météo des forêts · niveau_j1 | stg_meteo_des_forets → int_feux_niveau_danger | Niveau du bulletin de la veille, département déclaré |
| `libelle_niveau_danger` | Calculé | stg_meteo_des_forets → int_feux_niveau_danger | 1 faible, 2 modéré, 3 élevé, 4 très élevé |
| `couverture_indice` | Calculé | int_feux_niveau_danger | « couvert », « jour sans bulletin (hors saison ou avant juin 2024) » ou « outre-mer : hors indice » |
| `minutes_trajet` | OSRM · durée | stg_temps_trajet | Secondes → minutes, depuis la caserne la plus proche du centre de la commune |
| `caserne_la_plus_proche` | OpenStreetMap · name | stg_temps_trajet | Caserne retenue par OSRM |
| `ifm`, `classe_ifm` | Copernicus · fwinx | stg_ifm_copernicus → int_ifm_cases | IFM du jour de l'alerte dans la case la plus proche du feu ; classes de danger d'EFFIS |
| `km_point_eau` | OpenStreetMap et PEI des SDIS · position des points d'eau | stg_osm_secours, stg_pei_sdis → int_feux_distance_point_eau | Distance minimale depuis la position du feu, tous points d'eau |
| `km_point_eau_massif` | OpenStreetMap et PEI des SDIS · position des points d'eau | stg_osm_secours, stg_pei_sdis → int_feux_distance_point_eau | Idem, hors `fire_hydrant` |

### `fct_jours_departement`

| Colonne | Source · champ d'origine | Chemin | Transformation |
|---|---|---|---|
| `code_departement`, `nom_departement`, `code_region` | COG · v_departement | stg_cog_departements | Croisé avec chaque jour du calendrier |
| `date_jour`, `annee` | Calculé | — | Du 1er janvier de la première année au 31 décembre de la dernière année de la BDIFF |
| `niveau_danger`, `libelle_niveau_danger` | Météo des forêts · niveau_j1 | stg_meteo_des_forets | Niveau du bulletin de la veille |
| `temperature_max` | Météo-France · TX | stg_meteo_quotidienne → int_meteo_departement_jour | Moyenne des stations du département, arrondie à 0,1 °C |
| `humidite_min` | Météo-France · UN | stg_meteo_quotidienne → int_meteo_departement_jour | Moyenne des stations du département, arrondie à 1 % |
| `jour_semaine`, `est_weekend`, `est_ferie`, `est_vacances_scolaires`, `nom_vacances` | Calendrier | int_calendrier_jours | Comme dans `fct_feux` (férié vide en outre-mer, vacances remplies en Nouvelle-Aquitaine seulement) |
| `nb_departs` | BDIFF | int_feux_communes | Nombre de feux par département actuel et date d'alerte ; 0 si aucun |
| `nb_departs_1ha` | BDIFF · Surface parcourue (m2) | int_feux_communes | Idem, feux ≥ 1 ha |
| `ha_brules` | BDIFF · Surface parcourue (m2) | int_feux_communes | Somme des surfaces ; 0 si aucun feu |

### `fct_controle_sdis_bdiff`

| Colonne | Source · champ d'origine | Chemin | Transformation |
|---|---|---|---|
| `code_departement`, `nom_departement`, `code_region` | COG · v_departement | stg_cog_departements | Département du SDIS |
| `annee` | Interventions des SIS · Année | stg_sdis_interventions | Années présentes dans la BDIFF et chez les SDIS (2016-2024) |
| `nb_feux_vegetation_sdis` | Interventions des SIS · Feux de végétations | stg_sdis_interventions | Nombre nettoyé des séparateurs de milliers |
| `nb_feux_bdiff` | BDIFF | int_feux_communes | Nombre de feux par département actuel et par année |
| `part_bdiff_sur_sdis` | Calculé | fct_controle_sdis_bdiff | `nb_feux_bdiff ÷ nb_feux_vegetation_sdis`, arrondi à 0,001 |

### `dim_secours`

| Colonne | Source · champ d'origine | Chemin | Transformation |
|---|---|---|---|
| `id_secours` | OpenStreetMap · type, id | stg_osm_secours | Concaténation type/id |
| `categorie` | OpenStreetMap · amenity | stg_osm_secours | `fire_station` → caserne, sinon point d'eau |
| `type` | OpenStreetMap · amenity, emergency | stg_osm_secours | `fire_station`, `water_tank`, `suction_point`, `fire_water_pond`, `fire_hydrant` |
| `nom` | OpenStreetMap · name | stg_osm_secours | Aucune |
| `lat`, `lon` | OpenStreetMap · lat, lon ou center | stg_osm_secours | Position du nœud ou centre de l'objet |
| `est_point_eau_massif` | Calculé | dim_secours | Point d'eau hors `fire_hydrant` |

## 4. Règles de traitement

| Règle | Application |
|---|---|
| Rattachement à la commune actuelle | Le code commune déclaré dans la BDIFF est suivi dans les mouvements du COG postérieurs au feu jusqu'à une commune du millésime 2026. Un rattachement impossible ou ambigu (commune scindée) envoie le feu dans `int_feux_rejets`. |
| Décalage du niveau de danger | Le bulletin publié le jour J donne le niveau de J+1 : `date_niveau` = date du bulletin + 1 jour. |
| Calendrier complet | `fct_jours_departement` contient tous les jours de toutes les années BDIFF pour tous les départements, avec 0 départ les jours sans feu. |
| Position des feux | Centre de la surface brûlée si le feu a un contour (49 feux), sinon centre de la commune actuelle. La distance au point d'eau part de cette position ; le temps de trajet part du centre de la commune. |
| Qualité des mesures météo | Seules les mesures de code qualité 0 (protégée) ou 1 (validée) sont conservées. |
| Département des feux | Département actuel pour les comptages ; département déclaré pour la jointure avec la Météo des forêts. |
| Calendrier | Vacances de la zone A, renseignées seulement pour la Nouvelle-Aquitaine ; jour férié vide (et non « faux ») hors des années couvertes et en outre-mer. |
| Contrôle de volume | La BDIFF 2024 compte 17 % des feux de végétation du SDIS en Gironde, contre 24 % à 38 % les autres années : les KPI se calculent avec et sans 2024. |

## 5. Arbitrages entre sources

| Donnée | Source retenue | Source concurrente | Motif |
|---|---|---|---|
| Événements feux | BDIFF | Interventions des SDIS (département × année) | Grain le plus fin ; le SDIS, de périmètre plus large (feux de végétation), sert de contrôle de volume |
| Niveau de danger | Indice officiel Météo des forêts | Indice recalculé depuis la météo | Source officielle |
| Surface brûlée | BDIFF | Surface satellite (Sentinel-2, EFFIS) | Source officielle ; la surface satellite qualifie le contour |
| Référentiel des communes | COG 2026 et API Découpage administratif | france-geojson (2018) | Source la plus récente |
| Casernes | OpenStreetMap | Liste du SDIS (non publiée) | Seule source ouverte |
| Points d'eau | OpenStreetMap + PEI des SDIS 16, 24, 64 et 86 | Points d'eau DFCI (PIGMA, sur compte) | Les PEI officiels complètent OSM là où ils sont publiés ; un doublon ne change pas le point le plus proche |

## 6. Contrôles

Tests propres au projet (`tests/`). S'y ajoutent les tests génériques déclarés dans les fichiers `.yml` de `models/`
(`unique`, `not_null`, `accepted_values`, `relationships`) , un test unitaire du rattachement aux communes et un contrôle des volumes de chaque source (`assert_volumes_sources`) : 183 tests en tout au dernier `dbt build` (10 décembre 2026), tous réussis.

| Couche | Contrôle | Test |
|---|---|---|
| Staging | Nombre de feux identique à celui annoncé dans l'en-tête de l'export BDIFF | `assert_bdiff_aucun_feu_perdu` |
| Staging | Année du feu = année de sa date d'alerte | `assert_bdiff_annee_coherente_avec_date` |
| Staging | Surface parcourue positive, aucune surface négative, surface de forêt ≤ surface parcourue | `assert_bdiff_surfaces_coherentes` |
| Staging | Périodes de validité d'une commune sans chevauchement | `assert_cog_historique_sans_chevauchement` |
| Staging | Un seul niveau de danger par département et par jour | `assert_meteo_un_niveau_par_departement_et_jour` |
| Staging | Chaque commune du COG a un centre | `assert_geo_toutes_communes_cog_ont_un_centre` |
| Staging | Chaque commune de Nouvelle-Aquitaine a un temps de trajet (avertissement) | `assert_temps_trajet_toutes_communes_nouvelle_aquitaine` |
| Staging | Points d'eau des SDIS bien situés dans la région (pas de projection inversée) | `assert_pei_dans_la_region` |
| Staging | Une seule ligne par SDIS et par année | `assert_sdis_une_ligne_par_sdis_et_annee` |
| Staging | Feux de végétation SDIS renseignés en métropole (3 « N.C. » en outre-mer tolérés) | `not_null` sur `stg_sdis_interventions.nb_feux_vegetation` |
| Staging, intermediate | Une ligne par jour de calendrier, une par jour férié | `unique` sur `date_jour` |
| Intermediate | Chaque feu du staging est rattaché ou rejeté, une seule fois | `assert_feux_aucune_perte_staging_intermediate` |
| Intermediate | Une seule ligne de météo par département et par jour | `assert_meteo_une_ligne_par_departement_et_jour` |
| Marts | Chaque feu rattaché est dans `fct_feux`, une seule fois | `assert_feux_aucune_perte_intermediate_marts` |
| Marts | Départs et hectares identiques entre `fct_feux` et `fct_jours_departement` | `assert_jours_departement_coherent_avec_feux` |
| Marts | Une seule ligne par département et par jour | `assert_jours_departement_un_niveau_par_jour` |
| Marts | Position renseignée pour les feux de Nouvelle-Aquitaine (en pratique, les 27 444 feux en ont une) | `not_null` sur `fct_feux.lat` et `fct_feux.lon` |
