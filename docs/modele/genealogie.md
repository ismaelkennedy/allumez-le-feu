# Généalogie des données

Origine et transformations de chaque table et de chaque colonne produite par le pipeline, de la source jusqu'aux
tables lues par l'application. Périmètre : BDIFF 2016-2025, COG 2026.

Voir aussi : [glossaire](glossaire.md), [catalogue](catalogue.md).

## 1. Vue d'ensemble

```mermaid
flowchart LR
    SRC["<b>Sources</b><br/>BDIFF<br/>COG INSEE<br/>Météo des forêts<br/>Météo-France quotidienne<br/>API Découpage administratif<br/>OpenStreetMap<br/>OSRM<br/>EFFIS<br/>Sentinel-2"]
    BRZ["<b>Bronze</b><br/>data/raw/<br/>fichiers bruts"]
    STG["<b>Silver · staging</b><br/>stg_bdiff_incendies<br/>stg_cog_communes<br/>stg_cog_communes_historique<br/>stg_cog_mouvements<br/>stg_cog_departements<br/>stg_cog_regions<br/>stg_meteo_des_forets<br/>stg_meteo_quotidienne<br/>stg_geo_communes<br/>stg_osm_secours<br/>stg_temps_trajet"]
    INT["<b>Silver · intermediate</b><br/>int_feux_rattachement_communes<br/>int_feux_communes<br/>int_feux_rejets<br/>int_feux_niveau_danger<br/>int_meteo_departement_jour<br/>int_communes_distance_point_eau"]
    GLD["<b>Gold · marts</b><br/>fct_feux<br/>fct_jours_departement<br/>dim_secours"]
    APP["<b>Application</b><br/>carte<br/>tableau de bord"]
    GEO["<b>Contours · hors base</b><br/>effis/contours_feux.geojson<br/>sentinel/contours_feux.geojson"]
    SRC --> BRZ --> STG --> INT --> GLD --> APP
    INT --> GEO
    SRC --> GEO
    GEO --> APP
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
| `effis/effis_AAAA.geojson` | EFFIS (WFS), un fichier par année (2025 chargée) | `extract_effis.py` |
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
| `stg_temps_trajet` | `osrm/*.csv` | Typage | une commune |

### Silver · intermediate

| Table | Entrées | Traitement | Grain |
|---|---|---|---|
| `int_feux_rattachement_communes` | `stg_bdiff_incendies`, `stg_cog_mouvements`, `stg_cog_communes_historique`, `stg_cog_communes` | Suivi des événements du COG postérieurs au feu jusqu'à la commune actuelle ; statut du rattachement | un code déclaré × une date |
| `int_feux_communes` | `stg_bdiff_incendies`, `int_feux_rattachement_communes`, `stg_cog_communes`, `stg_cog_departements`, `stg_cog_regions` | Feux rattachés à la commune, au département et à la région actuels | un feu |
| `int_feux_rejets` | `stg_bdiff_incendies`, `int_feux_rattachement_communes`, `int_feux_communes` | Feux non rattachables, avec motif (0 ligne) | un feu |
| `int_feux_niveau_danger` | `int_feux_communes`, `stg_meteo_des_forets` | Jointure sur département déclaré et date d'alerte ; motif si niveau absent | un feu |
| `int_meteo_departement_jour` | `stg_meteo_quotidienne` | Moyenne des stations par département et par jour | un département × un jour |
| `int_communes_distance_point_eau` | `stg_geo_communes`, `stg_osm_secours` | Distance du centre de chaque commune de Nouvelle-Aquitaine au point d'eau le plus proche, avec et sans poteaux incendie | une commune |

### Gold · marts

| Table | Entrées | Traitement | Grain |
|---|---|---|---|
| `fct_feux` | `int_feux_communes`, `int_feux_niveau_danger`, `stg_geo_communes`, `stg_temps_trajet`, `int_communes_distance_point_eau` | Jointures sur `id_feu` et sur la commune actuelle | un feu |
| `fct_jours_departement` | `stg_cog_departements`, `int_feux_communes`, `stg_meteo_des_forets`, `int_meteo_departement_jour` | Calendrier complet (départements × jours des années BDIFF) ; agrégation des feux par jour ; 0 si aucun feu | un département × un jour |
| `dim_secours` | `stg_osm_secours` | Ajout de l'indicateur point d'eau de massif | une caserne ou un point d'eau |

### Hors base

| Fichier | Entrées | Traitement | Script |
|---|---|---|---|
| `sentinel/contours_feux.geojson` | `int_feux_communes`, `geo/communes.json`, images Sentinel-2 | Baisse du NBR > 0,27 entre images avant et après le feu ; tache la plus proche de la surface BDIFF ; feux ≥ 1 ha de Nouvelle-Aquitaine. **Pas encore produit** | `calculer_contours_feux.py` |
| `effis/contours_feux.geojson` | `int_feux_communes`, `geo/communes.json`, contours EFFIS | Appariement : < 5 km, ± 3 jours, surface à un facteur 2 près (11 contours en 2025) | `extract_effis.py` |

## 3. Lignée des colonnes

### `fct_feux`

| Colonne | Source · champ d'origine | Chemin | Transformation |
|---|---|---|---|
| `id_feu` | BDIFF · Année, Département, Numéro | stg_bdiff → int_feux_communes | Concaténation année-département-numéro |
| `numero` | BDIFF · Numéro | stg_bdiff → int_feux_communes | Entier |
| `annee` | BDIFF · Année | stg_bdiff → int_feux_communes | Entier |
| `date_heure_alerte` | BDIFF · Date de première alerte | stg_bdiff → int_feux_communes | Texte → date-heure |
| `date_alerte` | BDIFF · Date de première alerte | stg_bdiff → int_feux_communes | Date seule |
| `code_commune_declare` | BDIFF · Code INSEE | stg_bdiff → int_feux_communes | Aucune |
| `code_commune` | BDIFF · Code INSEE + COG · mouvements | int_feux_rattachement_communes → int_feux_communes | Commune actuelle (millésime 2026) |
| `statut_rattachement` | Calculé | int_feux_rattachement_communes → int_feux_communes | Code actuel / rattaché via les mouvements / code périmé rattaché |
| `nom_commune` | COG · v_commune · LIBELLE | stg_cog_communes → int_feux_communes | Aucune |
| `code_departement` | COG · v_commune · DEP | stg_cog_communes → int_feux_communes | Département de la commune actuelle |
| `nom_departement` | COG · v_departement · LIBELLE | stg_cog_departements → int_feux_communes | Aucune |
| `code_region` | COG · v_commune · REG | stg_cog_communes → int_feux_communes | Région de la commune actuelle |
| `nom_region` | COG · v_region · LIBELLE | stg_cog_regions → int_feux_communes | Aucune |
| `intercommunalite` | API Découpage administratif · epci.nom | stg_geo_communes | Jointure sur la commune actuelle |
| `lat`, `lon` | API Découpage administratif · centre.coordinates | stg_geo_communes | Centre de la commune actuelle |
| `surface_parcourue_ha` | BDIFF · Surface parcourue (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `depasse_1ha` | BDIFF · Surface parcourue (m2) | calculé dans fct_feux | `surface_parcourue_ha >= 1` |
| `precision_surfaces` | BDIFF · Précision des surfaces | stg_bdiff → int_feux_communes | Minuscules |
| `surface_foret_ha` | BDIFF · Surface forêt (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_maquis_garrigues_ha` | BDIFF · Surface maquis garrigues (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_autres_naturelles_ha` | BDIFF · Autres surfaces naturelles hors forêt (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_agricole_ha` | BDIFF · Surfaces agricoles (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `surface_autres_ha` | BDIFF · Autres surfaces (m2) | stg_bdiff → int_feux_communes | ÷ 10 000 |
| `cause` | BDIFF · Nature | stg_bdiff → int_feux_communes | Aucune (vide = non renseignée) |
| `nb_deces` | BDIFF · Nombre de décès | stg_bdiff → int_feux_communes | Entier |
| `nb_batiments_detruits` | BDIFF · Nombre de bâtiments totalement détruits | stg_bdiff → int_feux_communes | Entier |
| `nb_batiments_partiellement_detruits` | BDIFF · Nombre de bâtiments partiellement détruits | stg_bdiff → int_feux_communes | Entier |
| `niveau_danger` | Météo des forêts · niveau_j1 | stg_meteo_des_forets → int_feux_niveau_danger | Niveau du bulletin de la veille, département déclaré |
| `libelle_niveau_danger` | Calculé | stg_meteo_des_forets → int_feux_niveau_danger | 1 faible, 2 modéré, 3 élevé, 4 très élevé |
| `couverture_indice` | Calculé | int_feux_niveau_danger | « couvert », « jour sans bulletin (hors saison ou avant juin 2024) » ou « outre-mer : hors indice » |
| `minutes_trajet` | OSRM · durée | stg_temps_trajet | Secondes → minutes, depuis la caserne la plus proche du centre de la commune |
| `caserne_la_plus_proche` | OpenStreetMap · name | stg_temps_trajet | Caserne retenue par OSRM |
| `km_point_eau` | OpenStreetMap · position des points d'eau | stg_osm_secours → int_communes_distance_point_eau | Distance minimale au centre de la commune, tous points d'eau |
| `km_point_eau_massif` | OpenStreetMap · position des points d'eau | stg_osm_secours → int_communes_distance_point_eau | Idem, hors `fire_hydrant` |

### `fct_jours_departement`

| Colonne | Source · champ d'origine | Chemin | Transformation |
|---|---|---|---|
| `code_departement`, `nom_departement`, `code_region` | COG · v_departement | stg_cog_departements | Croisé avec chaque jour du calendrier |
| `date_jour`, `annee` | Calculé | — | Du 1er janvier de la première année au 31 décembre de la dernière année de la BDIFF |
| `niveau_danger`, `libelle_niveau_danger` | Météo des forêts · niveau_j1 | stg_meteo_des_forets | Niveau du bulletin de la veille |
| `temperature_max` | Météo-France · TX | stg_meteo_quotidienne → int_meteo_departement_jour | Moyenne des stations du département, arrondie à 0,1 °C |
| `humidite_min` | Météo-France · UN | stg_meteo_quotidienne → int_meteo_departement_jour | Moyenne des stations du département, arrondie à 1 % |
| `nb_departs` | BDIFF | int_feux_communes | Nombre de feux par département actuel et date d'alerte ; 0 si aucun |
| `nb_departs_1ha` | BDIFF · Surface parcourue (m2) | int_feux_communes | Idem, feux ≥ 1 ha |
| `ha_brules` | BDIFF · Surface parcourue (m2) | int_feux_communes | Somme des surfaces ; 0 si aucun feu |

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
| Position des feux | Centre de la commune actuelle ; le temps de trajet et la distance au point d'eau sont calculés depuis ce point. |
| Qualité des mesures météo | Seules les mesures de code qualité 0 (protégée) ou 1 (validée) sont conservées. |
| Département des feux | Département actuel pour les comptages ; département déclaré pour la jointure avec la Météo des forêts. |

## 5. Arbitrages entre sources

| Donnée | Source retenue | Source concurrente | Motif |
|---|---|---|---|
| Événements feux | BDIFF | Interventions des SDIS (département × année) | Grain le plus fin ; le SDIS, de périmètre plus large (feux de végétation), sert de contrôle de volume |
| Niveau de danger | Indice officiel Météo des forêts | Indice recalculé depuis la météo | Source officielle |
| Surface brûlée | BDIFF | Surface satellite (Sentinel-2, EFFIS) | Source officielle ; la surface satellite qualifie le contour |
| Référentiel des communes | COG 2026 et API Découpage administratif | france-geojson (2018) | Source la plus récente |
| Casernes et points d'eau | OpenStreetMap | Listes du SDIS et de la DFCI (non publiées) | Seule source ouverte ; la source officielle prévaudrait |

## 6. Contrôles

Tests propres au projet (`tests/`). S'y ajoutent les tests génériques déclarés dans les fichiers `.yml` de `models/`
(`unique`, `not_null`, `accepted_values`, `relationships`) : 123 tests en tout au dernier `dbt build`.

| Couche | Contrôle | Test |
|---|---|---|
| Staging | Nombre de feux identique à celui annoncé dans l'en-tête de l'export BDIFF | `assert_bdiff_aucun_feu_perdu` |
| Staging | Année du feu = année de sa date d'alerte | `assert_bdiff_annee_coherente_avec_date` |
| Staging | Surface parcourue positive, aucune surface négative, surface de forêt ≤ surface parcourue | `assert_bdiff_surfaces_coherentes` |
| Staging | Périodes de validité d'une commune sans chevauchement | `assert_cog_historique_sans_chevauchement` |
| Staging | Un seul niveau de danger par département et par jour | `assert_meteo_un_niveau_par_departement_et_jour` |
| Staging | Chaque commune du COG a un centre | `assert_geo_toutes_communes_cog_ont_un_centre` |
| Staging | Chaque commune de Nouvelle-Aquitaine a un temps de trajet (avertissement) | `assert_temps_trajet_toutes_communes_nouvelle_aquitaine` |
| Intermediate | Chaque feu du staging est rattaché ou rejeté, une seule fois | `assert_feux_aucune_perte_staging_intermediate` |
| Intermediate | Une seule ligne de météo par département et par jour | `assert_meteo_une_ligne_par_departement_et_jour` |
| Marts | Chaque feu rattaché est dans `fct_feux`, une seule fois | `assert_feux_aucune_perte_intermediate_marts` |
| Marts | Départs et hectares identiques entre `fct_feux` et `fct_jours_departement` | `assert_jours_departement_coherent_avec_feux` |
| Marts | Une seule ligne par département et par jour | `assert_jours_departement_un_niveau_par_jour` |
| Marts | Position renseignée pour les feux de Nouvelle-Aquitaine (en pratique, les 27 444 feux en ont une) | `not_null` sur `fct_feux.lat` et `fct_feux.lon` |
