# Catalogue des données

Ce que contient le pipeline : chaque **source** utilisée (origine, licence, contenu, couverture) et chaque
**table** produite (grain, couche, contenu). Les définitions des termes sont dans le [glossaire](glossaire.md) ;
le chemin de chaque donnée est dans la [généalogie](genealogie.md).

Ce catalogue décrit les sources **réellement chargées**. L'inventaire de toutes les sources envisagées au départ
(avec les sources payantes et les axes d'amélioration) est `docs/catalogue_sources.md` (branche `dev`).

Mise à jour : 10 décembre 2026, BDIFF 2016-2025, COG 2026, 183 tests dbt (dont 1 test unitaire), tous réussis.
Les fichiers de `data/raw/` sont copiés dans le schéma `raw` de la base par `extract/charger_raw.py`, puis lus par dbt ; `python pipeline.py` enchaîne tout.

## 1. Sources utilisées

| Source | Producteur | Accès | Licence | Format | Mise à jour |
|---|---|---|---|---|---|
| BDIFF | IGN pour le ministère de l'Agriculture | https://bdiff.agriculture.gouv.fr (formulaire, pas d'API) | **Pas de licence ouverte sur le site** (mentions légales, section 7) : usage personnel, associatif ou professionnel, pas d'usage commercial ni publicitaire, données non modifiées, citer « https://bdiff.agriculture.gouv.fr » et « droits de reproduction réservés et strictement limités ». La fiche data.gouv.fr de la BDIFF (2006-2022) affiche la Licence Ouverte 2.0, mais nos fichiers viennent du site | CSV (`;`) dans un ZIP | Annuelle |
| Code officiel géographique (COG) | INSEE | data.gouv.fr, jeu `code-officiel-geographique-1` | Licence Ouverte 2.0 | CSV | Annuelle (1er janvier) |
| Archives de la Météo des forêts | Météo-France | data.gouv.fr, jeu `archives-de-la-meteo-des-forets` | Licence Ouverte 2.0 | CSV compressé, un fichier par saison | Quotidienne en saison |
| Données climatologiques de base quotidiennes | Météo-France | data.gouv.fr, jeu `donnees-climatologiques-de-base-quotidiennes` | Licence Ouverte 2.0 | CSV compressé, par département et par période | Quotidienne |
| API Découpage administratif | Etalab (DINUM) | https://geo.api.gouv.fr/communes | Licence Ouverte (données du paquet `decoupage-administratif` : COG INSEE, DGCL, La Poste), citer « geo.api.gouv.fr » | JSON | Suit le COG |
| OpenStreetMap | Contributeurs OpenStreetMap | API Overpass (https://overpass-api.de) | ODbL, citer « © contributeurs OpenStreetMap » | JSON | Continue (bénévoles) |
| Points d'eau incendie (PEI) des SDIS 16, 24, 64 et 86 | SDIS, publiés sur PIGMA (GIP ATGeRi) | Service WFS https://www.pigma.org/geoserver/ows, sans compte | À vérifier : la fiche du SDIS 16 dit « données ouvertes » sans nommer de licence, les autres n'en disent rien | GeoJSON | Variable selon le SDIS |
| OSRM | Projet OSRM | https://router.project-osrm.org (serveur de démonstration) | Données OSM (ODbL) ; serveur non commercial, 1 requête par seconde | JSON | Calcul ponctuel |
| Vacances scolaires par zones | Jeu publié sur data.gouv.fr, d'après le calendrier de l'Éducation nationale | data.gouv.fr, jeu `vacances-scolaires-par-zones` | À vérifier sur la fiche data.gouv.fr | CSV, un jour par ligne, zones A, B et C | Annuelle |
| Jours fériés | Etalab | https://calendrier.api.gouv.fr/jours-feries/metropole.json | Licence Ouverte | JSON | Calculés jusqu'en 2031 |
| Interventions réalisées par les SIS | Ministère de l'Intérieur (DGSCGC) | data.gouv.fr, jeu `interventions-realisees-par-les-services-d-incendie-et-de-secours` | Licence Ouverte | CSV (`;`, Windows-1252), un fichier par année | Annuelle (2024 publié en juillet 2026) |
| Taux de boisement communal | IGN, Observatoire des forêts | Service WFS de la Géoplateforme, couche `ObsForets.Ressources.TxBoisement:taux_boisement_communal` | À vérifier (les données IGN sont en général sous Licence Ouverte 2.0) | JSON | Photos aériennes de 2009 en Gironde (`annee_pva`) |
| Zones exposées au feu de forêt | ARDFCI, publié sur PIGMA | Service WFS PIGMA, couche `ardfci:feu_foret_zones_exposees_s`, sans compte | À vérifier | GeoJSON | Ponctuelle |
| IFM journalier (*Fire Weather Index*) | Copernicus Emergency Management Service (ECMWF), d'après la réanalyse ERA5 | EWDS (https://ewds.climate.copernicus.eu), jeu `cems-fire-historical-v1`, variable `fwinx` ; compte gratuit, clé dans `~/.cdsapirc` (jamais dans le dépôt) | Licence des produits Copernicus : libre, citer la source | NetCDF, converti en CSV | Jeu arrêté au 16 novembre 2026 (suffisant pour 2016-2025) |
| EFFIS | Commission européenne (Copernicus) | https://maps.effis.emergency.copernicus.eu (WFS) | CC BY 4.0, « © Union européenne, EFFIS » | GeoJSON | Annuelle |
| Sentinel-2 niveau 2A | ESA / Copernicus, via Element 84 | https://earth-search.aws.element84.com (catalogue STAC, sans compte) | Données Copernicus, libres d'usage avec la mention « Contains modified Copernicus Sentinel data [année] » | Images GeoTIFF | Tous les 5 jours environ |

## 2. Ce qu'on garde de chaque source

Toutes les sources se téléchargent avec `python extract/telecharger_sources.py` (voir le `README.md`).

Les coûts et les seuils des recommandations ne viennent pas de données téléchargées mais de documents publics
(Cour des comptes, Sénat, arrêté de 2023, classes EFFIS) : liste dans `SOURCES.md` et calculs dans
[docs/kpi/methode_calculs.md](../kpi/methode_calculs.md), section 9.

| Source | Colonnes retenues | Couverture chargée | Script | Fichiers dans `data/raw/` |
|---|---|---|---|---|
| BDIFF | année, numéro, département, code INSEE, date d'alerte, surfaces, précision, type de peuplement (staging seulement), cause, décès et bâtiments | France entière, 2016-2025, 27 444 feux | `extract_bdiff.py` | `bdiff/incendies_france_2016_2025.csv` |
| COG | communes, communes depuis 1943, mouvements, départements, régions (5 fichiers sur 15) | France, millésime 2026 | `extract_communes.py` | `cog/2026/*.csv` |
| Météo des forêts | département, date du bulletin, niveau J+1 et J+2 | 96 départements de métropole, 04/06/2024 au 06/10/2026, en saison | `extract_meteo_des_forets.py` | `meteo_des_forets/mdf_AAAA.csv.gz` |
| Météo quotidienne | station, date, TX (température max), UN (humidité min), FXY et DXY (vent le plus fort et sa direction), codes qualité | 12 départements de Nouvelle-Aquitaine, 2016 à aujourd'hui, 301 stations | `extract_meteo_quotidienne.py` | `meteo_quotidienne/Q_*.csv.gz` (48 fichiers, ~290 Mo) |
| API Découpage administratif | code, nom, département, région, centre, intercommunalité | 34 969 communes de France | `extract_geo_communes.py` | `geo/communes.json` |
| OpenStreetMap | type d'objet, balises `amenity` et `emergency`, nom, position | Nouvelle-Aquitaine : 579 casernes, 32 459 points d'eau | `extract_osm.py` | `osm/secours_nouvelle_aquitaine.json` |
| PEI des SDIS | type de point d'eau, disponibilité, position | 41 702 points : SDIS 16 (7 399), 24 (9 824), 64 (13 875), 86 (10 604). Les autres SDIS de la région, dont la Gironde, ne publient pas les leurs | `extract_pei.py` | `pei/pei_<dép>.geojson` |
| OSRM | caserne la plus proche, km et minutes de route | 4 293 communes de Nouvelle-Aquitaine | `calculer_temps_trajet.py` | `osrm/temps_trajet_communes.csv` |
| Vacances scolaires | date, vacances zone A, nom des vacances | 1990 à 2028, un jour par ligne. La Nouvelle-Aquitaine (académies de Bordeaux, Limoges, Poitiers) est en zone A | `extract_calendrier.py` | `calendrier/vacances_scolaires_zones.csv` |
| Jours fériés | date, nom du jour férié | Métropole, 2006 à 2031 | `extract_calendrier.py` | `calendrier/jours_feries_metropole.json` |
| Interventions des SIS | année, département, feux de végétation | 2016 à 2024, 98 SDIS (2025 pas encore publié) | `extract_sdis_interventions.py` | `sdis/interventions_AAAA.csv` |
| Taux de boisement | commune, surface de la commune, surface de forêt, taux de boisement, EPCI, année des photos | 12 départements de Nouvelle-Aquitaine (535 communes en Gironde) | `extract_boisement.py` | `ign/taux_boisement_<dép>.json` |
| Zones exposées | type de zone, département, lien vers le règlement, contour | 479 zones : Gironde 295, Dordogne 104, Landes 49, Lot-et-Garonne 31. La couche des Pyrénées-Atlantiques demande un compte | `extract_zones_exposees.py` | `ardfci/zones_exposees.geojson` |
| IFM Copernicus | date, latitude, longitude, IFM (arrondi à 0,1) | Grille de 0,25° (~25 km) couvrant la Nouvelle-Aquitaine, 2016-2025 | `extract_ifm.py` | `copernicus/fwi_AAAA.nc` et `fwi_AAAA.csv` |
| EFFIS | contour, date, surface, commune | Sud-Ouest, 2022 et 2025 : 38 contours rattachés à nos feux (27 en 2022, 11 en 2025) | `extract_effis.py` | `effis/effis_AAAA.geojson`, `effis/contours_feux.geojson` |
| Sentinel-2 | bandes B8A, B12 et masque de nuages, autour de chaque feu | Feux de 1 ha ou plus de Nouvelle-Aquitaine, 2022 et 2025 : 338 contours calculés, dont 19 fiables | `calculer_contours_feux.py` | `sentinel/contours_feux.geojson` |

Chaque téléchargement est noté dans `data/raw/_journal_chargement.csv` (date, URL, statut, taille, nombre de lignes, empreinte).
Relancer un script ne change pas un fichier dont le contenu n'a pas changé (statut « inchangé »).

## 3. Limites connues des sources

| Source | Limite | Conséquence dans le projet |
|---|---|---|
| BDIFF | Pas de coordonnées ; numéro unique seulement par année et département ; codes commune au millésime du feu | Feu placé au centre de sa commune ; clé `id_feu` ; rattachement à la commune actuelle |
| BDIFF | Cause vide pour environ la moitié des feux ; formulaire modifié en 2023 | Cause « non renseignée » distinguée d'« inconnue » ; détail des surfaces non boisées non repris |
| BDIFF | **2024 semble incomplète** : en Gironde, la BDIFF compte 29 feux pour 175 feux de végétation du SDIS (17 %), contre 24 % à 38 % les autres années | Calculer chaque KPI avec et sans 2024 (`fct_controle_sdis_bdiff`) |
| Météo des forêts | Publiée seulement depuis juin 2024, en saison, en métropole | Niveau vide pour la plupart des feux ; motif dans `couverture_indice`. L'IFM Copernicus couvre toute la période |
| Météo quotidienne | Moins de stations mesurent l'humidité que la température | Les deux moyennes ne portent pas sur les mêmes stations |
| OpenStreetMap | Saisi par des bénévoles, peut être incomplet ; balises hétérogènes | Classement sur `amenity=fire_station` et `emergency` ; complété par les PEI des SDIS là où ils sont publiés |
| PEI des SDIS | 4 SDIS sur 12 ; pas la Gironde | La distance au point d'eau en Gironde repose sur OpenStreetMap seul |
| OSRM | Serveur de démonstration ; itinéraire en voiture | 1 requête par seconde ; trajets surestimés en montagne (jusqu'à ~100 min dans les Pyrénées) |
| Interventions des SIS | Un chiffre par département et par année ; « feux de végétation » plus large que « feux de forêt » ; séparateurs de milliers variables ; 3 valeurs « N.C. » en outre-mer | Contrôle de volume seulement, pas de détail par feu |
| Taux de boisement | Photos aériennes de 2009 en Gironde, avant les grands feux de 2022 ; colonnes feuillus, conifères et mixtes avec des valeurs négatives | Sert seulement à approcher les massifs (communes très boisées) ; colonnes par essence non utilisées |
| Zones exposées | Contours officiels mais sans nom de massif ; Pyrénées-Atlantiques sur compte | Téléchargées, pas encore utilisées dans dbt |
| IFM Copernicus | Grille de ~25 km : une valeur pour plusieurs communes ; calculé sur la météo à midi (réanalyse) | Valeur de la case la plus proche du centre de la commune |
| EFFIS | Surtout les feux de plus de 30 ha | 38 feux sur 356 de 1 ha ou plus (2022 et 2025) ont un contour EFFIS |
| Sentinel-2 | Pixels de 20 m ; nuages ; une moisson ou une coupe rase ressemble à un feu | Feux de moins de 1 ha exclus ; contour marqué « fiable » ou non (19 sur 338) |

## 4. Sources écartées

| Source | Raison |
|---|---|
| BD Forêt V2 (IGN) | Photos de 2009 en Gironde, trop anciennes après les grands feux de 2022 |
| Masque forêt IGN 2021-2023 | Disponible (34 922 polygones en Gironde), pas chargé tant que l'équipe n'a pas choisi le KPI « couverture en eau » |
| FIRMS (NASA, points chauds) | Ne détecte pas les petits feux, qui sont la majorité de la BDIFF. Script non repris, à décider en équipe |
| Interventions du SDIS 33, une par une (heures d'alerte et d'arrivée, engins) | Pas en open data : à demander au SDIS 33 (droit d'accès aux documents administratifs). Le jeu national des interventions les remplace au niveau département × année |
| Massifs et points d'eau DFCI officiels | Sur PIGMA, avec un compte : accès demandé à l'ARDFCI |

## 5. Interventions des SIS : comment les lire

**Ce qu'elles ne donnent pas :** ni heure d'alerte ou d'arrivée, ni nombre d'engins, ni détail par feu ou par commune.
Elles ne remplissent donc pas la classe `Intervention` du diagramme UML (un feu → une intervention).

**Pièges de lecture** (traités dans `stg_sdis_interventions`) :
- séparateur des milliers variable : une espace en 2016 (`7 258`), un `?` en 2024 (`5?453`) ;
- colonne « Catégorie » du SDIS au format variable : `1` en 2016, `A` en 2024 ;
- Paris (BSPP) et Marseille (BMPM) ne sont pas des SDIS : rattachés aux départements 75 et 13.

**Comparaison avec la BDIFF (Gironde, `fct_controle_sdis_bdiff`) :**

| Année | SDIS : feux de végétation | BDIFF : feux de forêt | Part BDIFF / SDIS |
|---|---|---|---|
| 2016 | 668 | 200 | 30 % |
| 2017 | 527 | 181 | 34 % |
| 2018 | 481 | 122 | 25 % |
| 2019 | 506 | 161 | 32 % |
| 2020 | 448 | 145 | 32 % |
| 2021 | 275 | 65 | 24 % |
| 2022 | 640 | 245 | 38 % |
| 2023 | 313 | 103 | 33 % |
| 2024 | 175 | 29 | **17 %** |

Le chiffre SDIS 2024 est identique à celui du rapport d'activité 2024 du SDIS 33 (175 feux). Un écart entre les
deux sources est attendu : le SDIS compte toutes les interventions sur de la végétation (herbes, broussailles, talus),
la BDIFF seulement les feux de forêt. Mais la part tombe à 17 % en 2024 : la BDIFF 2024 est sans doute incomplète.

## 6. Tables produites

| Table | Couche | Grain | Lignes | Contenu |
|---|---|---|---|---|
| `staging.stg_bdiff_incendies` | silver | un feu | 27 444 | Feux typés, surfaces en ha, `id_feu` |
| `staging.stg_cog_communes` | silver | une commune | 34 875 | Communes de plein exercice |
| `staging.stg_cog_communes_historique` | silver | une commune × une période | 42 286 | Noms et existence des communes depuis 1943 |
| `staging.stg_cog_mouvements` | silver | un événement | 13 734 | Fusions, scissions, changements de code |
| `staging.stg_cog_departements`, `stg_cog_regions` | silver | un département, une région | 101, 18 | Codes et noms |
| `staging.stg_meteo_des_forets` | silver | un département × un jour | 35 616 | Niveau de danger du jour (bulletin de la veille) |
| `staging.stg_meteo_quotidienne` | silver | une station × un jour | 861 321 | TX, UN et vent validés (table, pas vue) |
| `staging.stg_geo_communes` | silver | une commune | 34 969 | Centre et intercommunalité |
| `staging.stg_osm_secours` | silver | un objet OSM | 33 038 | Casernes et points d'eau classés |
| `staging.stg_pei_sdis` | silver | un point d'eau | 41 702 | Points d'eau des SDIS 16, 24, 64 et 86, type ramené aux catégories OSM, indisponibles exclus |
| `staging.stg_temps_trajet` | silver | une commune | 4 293 | Minutes et km depuis la caserne la plus proche |
| `staging.stg_contours_feux` | silver | un feu qui a un contour | 49 | Centre de la surface brûlée (Sentinel-2 fiable, sinon EFFIS) |
| `staging.stg_ifm_copernicus` | silver | une case de 0,25° × un jour | 585 861 | IFM Copernicus (2016-2019 chargées, le reste en cours) |
| `staging.stg_calendrier_vacances` | silver | un jour | 14 245 | Vacances zone A et leur nom |
| `staging.stg_calendrier_jours_feries` | silver | un jour férié | 285 | Date et nom |
| `staging.stg_sdis_interventions` | silver | un SDIS × une année | 891 | Feux de végétation, nombres nettoyés |
| `intermediate.int_feux_rattachement_communes` | silver | un code déclaré × une date | 26 339 | Correspondance commune déclarée → commune actuelle |
| `intermediate.int_feux_communes` | silver | un feu | 27 444 | Feux avec commune, département et région actuels |
| `intermediate.int_feux_rejets` | silver | un feu rejeté | 0 | Feux non rattachables, avec le motif |
| `intermediate.int_feux_niveau_danger` | silver | un feu | 27 444 | Niveau de danger du jour de l'alerte |
| `intermediate.int_meteo_departement_jour` | silver | un département × un jour | 47 928 | Moyennes TX et UN des stations |
| `intermediate.int_feux_position` | silver | un feu | 27 444 | Position du feu : centre de la surface brûlée si contour (49 feux), sinon centre de la commune |
| `intermediate.int_feux_distance_point_eau` | silver | un feu de Nouvelle-Aquitaine | 4 003 | Distance au point d'eau le plus proche (OSM et PEI des SDIS), depuis la position du feu |
| `intermediate.int_ifm_cases` | silver | un feu ou une commune | 8 296 | Case de la grille IFM la plus proche |
| `intermediate.int_ifm_departement_jour` | silver | un département × un jour | 17 532 | IFM moyen du département |
| `intermediate.int_calendrier_jours` | silver | un jour | 14 245 | Jour de la semaine, week-end, vacances zone A, jour férié |
| `marts.fct_feux` | gold | un feu | 27 444 | Tout ce que la carte affiche pour un feu, avec le calendrier |
| `marts.fct_jours_departement` | gold | un département × un jour | 368 953 | Danger, météo, calendrier, départs et ha brûlés, jours sans feu compris |
| `marts.fct_vent_stations` | gold | une station × un jour | 284 974 | Vent le plus fort et sa direction, pour la carte |
| `marts.fct_controle_sdis_bdiff` | gold | un département × une année | 882 | Feux de végétation SDIS, feux BDIFF et leur rapport, 2016-2024 |
| `marts.dim_secours` | gold | une caserne ou un point d'eau | 74 740 | 579 casernes et 74 161 points d'eau (OSM et PEI des SDIS), affichés sur la carte |
| `snapshots.snap_bdiff_incendies` | historique | une version d'un feu | 27 444 | Historique des corrections de la BDIFF (SCD2) |

Les taux de boisement et les zones exposées sont téléchargés mais pas encore lus par dbt. L'IFM est dans la base (colonnes `ifm` et `classe_ifm` de `fct_feux` et `fct_jours_departement`).

Les colonnes de chaque table sont décrites dans les fichiers `.yml` de `models/` ; `dbt docs generate` puis
`dbt docs serve` les affiche dans un site de documentation.
