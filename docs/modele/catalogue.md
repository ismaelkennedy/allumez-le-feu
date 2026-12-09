# Catalogue des données

Ce que contient le pipeline : chaque **source** utilisée (origine, licence, contenu, couverture) et chaque
**table** produite (grain, couche, contenu). Les définitions des termes sont dans le [glossaire](glossaire.md) ;
le chemin de chaque donnée est dans la [généalogie](genealogie.md).

Ce catalogue décrit les sources **réellement chargées**. L'inventaire de toutes les sources envisagées au départ
(avec les sources payantes et les axes d'amélioration) reste `docs/catalogue_sources.md` sur la branche `docs/analyse`.

Mise à jour : décembre 2026, BDIFF 2016-2025, COG 2026.

## 1. Sources utilisées

| Source | Producteur | Accès | Licence | Format | Mise à jour |
|---|---|---|---|---|---|
| BDIFF | IGN pour le ministère de l'Agriculture | https://bdiff.agriculture.gouv.fr (formulaire, pas d'API) | Licence Ouverte 2.0, citer « bdiff.agriculture.gouv.fr » | CSV (`;`) dans un ZIP | Annuelle |
| Code officiel géographique (COG) | INSEE | data.gouv.fr, jeu `code-officiel-geographique-1` | Licence Ouverte | CSV | Annuelle (1er janvier) |
| Archives de la Météo des forêts | Météo-France | data.gouv.fr, jeu `archives-de-la-meteo-des-forets` | Licence Ouverte 2.0 | CSV compressé, un fichier par saison | Quotidienne en saison |
| Données climatologiques de base quotidiennes | Météo-France | data.gouv.fr, jeu `donnees-climatologiques-de-base-quotidiennes` | Licence Ouverte 2.0 | CSV compressé, par département et par période | Quotidienne |
| API Découpage administratif | Etalab (DINUM) | https://geo.api.gouv.fr/communes | Licence Ouverte (données du paquet `decoupage-administratif` : COG INSEE, DGCL, La Poste), citer « geo.api.gouv.fr » | JSON | Suit le COG |
| OpenStreetMap | Contributeurs OpenStreetMap | API Overpass (https://overpass-api.de) | ODbL, citer « © contributeurs OpenStreetMap » | JSON | Continue (bénévoles) |
| OSRM | Projet OSRM | https://router.project-osrm.org (serveur de démonstration) | Données OSM (ODbL) ; serveur non commercial, 1 requête par seconde | JSON | Calcul ponctuel |
| EFFIS | Commission européenne (Copernicus) | https://maps.effis.emergency.copernicus.eu (WFS) | CC BY 4.0, « © Union européenne, EFFIS » | GeoJSON | Annuelle |
| Sentinel-2 niveau 2A | ESA / Copernicus, via Element 84 | https://earth-search.aws.element84.com (catalogue STAC, sans compte) | Données Copernicus, libres d'usage avec citation | Images GeoTIFF | Tous les 5 jours environ |

## 2. Ce qu'on garde de chaque source

| Source | Colonnes retenues | Couverture chargée | Script | Fichiers dans `data/raw/` |
|---|---|---|---|---|
| BDIFF | année, numéro, département, code INSEE, date d'alerte, surfaces, précision, type de peuplement (staging seulement), cause, décès et bâtiments | France entière, 2016-2025, 27 444 feux | `extract_bdiff.py` | `bdiff/incendies_france_2016_2025.csv` |
| COG | communes, communes depuis 1943, mouvements, départements, régions (5 fichiers sur 15) | France, millésime 2026 | `extract_communes.py` | `cog/2026/*.csv` |
| Météo des forêts | département, date du bulletin, niveau J+1 et J+2 | 96 départements de métropole, 04/06/2024 au 06/10/2026, en saison | `extract_meteo_des_forets.py` | `meteo_des_forets/mdf_AAAA.csv.gz` |
| Météo quotidienne | station, date, TX (température max), UN (humidité min), codes qualité | 12 départements de Nouvelle-Aquitaine, 2016 à aujourd'hui, 301 stations | `extract_meteo_quotidienne.py` | `meteo_quotidienne/Q_*.csv.gz` (48 fichiers, ~290 Mo) |
| API Découpage administratif | code, nom, département, région, centre, intercommunalité | 34 969 communes de France | `extract_geo_communes.py` | `geo/communes.json` |
| OpenStreetMap | type d'objet, balises `amenity` et `emergency`, nom, position | Nouvelle-Aquitaine : 579 casernes, 32 456 points d'eau | `extract_osm.py` | `osm/secours_nouvelle_aquitaine.json` |
| OSRM | caserne la plus proche, km et minutes de route | 4 293 communes de Nouvelle-Aquitaine | `calculer_temps_trajet.py` | `osrm/temps_trajet_communes.csv` |
| EFFIS | contour, date, surface, commune | Sud-Ouest, années demandées (2025 chargée : 11 contours rattachés) | `extract_effis.py` | `effis/effis_AAAA.geojson`, `effis/contours_feux.geojson` |
| Sentinel-2 | bandes B8A, B12 et masque de nuages, autour de chaque feu | Feux de 1 ha ou plus de Nouvelle-Aquitaine, 2022 et 2025 par défaut. **Script prêt, pas encore lancé : aucun contour produit** | `calculer_contours_feux.py` | `sentinel/contours_feux.geojson` |

Chaque téléchargement est noté dans `data/raw/_journal_chargement.csv` (date, URL, statut, taille, nombre de lignes, empreinte).

## 3. Limites connues des sources

| Source | Limite | Conséquence dans le projet |
|---|---|---|
| BDIFF | Pas de coordonnées ; numéro unique seulement par année et département ; codes commune au millésime du feu | Feu placé au centre de sa commune ; clé `id_feu` ; rattachement à la commune actuelle |
| BDIFF | Cause vide pour environ la moitié des feux ; formulaire modifié en 2023 | Cause « non renseignée » distinguée d'« inconnue » ; détail des surfaces non boisées non repris |
| Météo des forêts | Publiée seulement depuis juin 2024, en saison, en métropole | Niveau vide pour la plupart des feux ; motif dans `couverture_indice` |
| Météo quotidienne | Moins de stations mesurent l'humidité que la température | Les deux moyennes ne portent pas sur les mêmes stations |
| OpenStreetMap | Saisi par des bénévoles, peut être incomplet ; balises hétérogènes | Classement sur `amenity=fire_station` et `emergency` ; la liste du SDIS ferait foi |
| OSRM | Serveur de démonstration ; itinéraire en voiture | 1 requête par seconde ; trajets surestimés en montagne (jusqu'à ~100 min dans les Pyrénées) |
| EFFIS | Surtout les feux de plus de 30 ha | 11 feux de 2025 sur 136 de 1 ha ou plus ont un contour EFFIS |
| Sentinel-2 | Pixels de 20 m ; nuages ; une moisson ou une coupe rase ressemble à un feu | Feux de moins de 1 ha exclus ; contour marqué « fiable » ou non |

## 4. Sources écartées

| Source | Raison |
|---|---|
| BD Forêt V2 (IGN) | Photos de 2009 en Gironde, trop anciennes après les grands feux de 2022 |
| FIRMS (NASA, points chauds) | Ne détecte pas les petits feux, qui sont la majorité de la BDIFF. Script non repris, à décider en équipe |
| Interventions du SDIS 33, une par une (heures d'alerte et d'arrivée, engins) | Pas en open data : à demander au SDIS 33 (droit d'accès aux documents administratifs). Le jeu national ci-dessous les remplace au niveau département × année |

## 5. Source identifiée, pas encore chargée

### Interventions réalisées par les services d'incendie et de secours

La source ouverte la plus complète sur les interventions des pompiers en Gironde. Vérifiée (téléchargement des
fichiers 2016 et 2024), pas encore intégrée au pipeline.

| | |
|---|---|
| **Producteur** | Ministère de l'Intérieur (DGSCGC), à partir des déclarations de chaque SDIS, dont le SDIS 33 |
| **Accès** | data.gouv.fr, jeu `interventions-realisees-par-les-services-d-incendie-et-de-secours` : https://www.data.gouv.fr/datasets/interventions-realisees-par-les-services-d-incendie-et-de-secours |
| **Licence** | Licence Ouverte |
| **Format** | CSV, un fichier par année, encodage Windows-1252, séparateur `;` |
| **Mise à jour** | Annuelle (fichier 2024 publié en juillet 2026) |
| **Couverture** | 2008 à 2024, tous les SDIS de France (2025 pas encore publié) |
| **Grain** | Un SDIS (département) × une année |
| **Colonnes utiles** | Année, numéro et nom du département, **Feux de végétations**, Incendies (total) ; 71 colonnes en tout (feux d'habitations, de véhicules, secours à personne, accidents...) |
| **Sert à** | Contrôle de volume de la BDIFF ; contexte départemental (part des feux de végétation dans l'activité des pompiers) |

**Ce qu'elle ne donne pas :** ni heure d'alerte ou d'arrivée, ni nombre d'engins, ni détail par feu ou par commune.
Elle ne remplit donc pas la classe `Intervention` du diagramme UML (un feu → une intervention).

**Pièges de lecture :**
- séparateur des milliers variable : une espace en 2016 (`7 258`), un `?` en 2024 (`5?453`) ;
- colonne « Catégorie » du SDIS au format variable : `1` en 2016, `A` en 2024.

**Comparaison avec la BDIFF (Gironde) :**

| Année | SDIS : feux de végétations | BDIFF : feux de forêt |
|---|---|---|
| 2016 | 668 | 200 |
| 2024 | 175 | 29 |

Le chiffre SDIS 2024 est identique à celui du rapport d'activité 2024 du SDIS 33 (175 feux). L'écart avec la BDIFF
est attendu : le SDIS compte toutes les interventions sur de la végétation (herbes, broussailles, talus), la BDIFF
seulement les feux de forêt. Les deux sources ne se remplacent pas : BDIFF pour les événements, SDIS pour le volume.

**Intégration prévue :** script `extract/extract_sdis_interventions.py`, modèle `stg_sdis_interventions`
(nettoyage des séparateurs de milliers), comparaison SDIS / BDIFF par département et par année.

## 6. Tables produites

| Table | Couche | Grain | Lignes | Contenu |
|---|---|---|---|---|
| `staging.stg_bdiff_incendies` | silver | un feu | 27 444 | Feux typés, surfaces en ha, `id_feu` |
| `staging.stg_cog_communes` | silver | une commune | 34 875 | Communes de plein exercice |
| `staging.stg_cog_communes_historique` | silver | une commune × une période | 42 286 | Noms et existence des communes depuis 1943 |
| `staging.stg_cog_mouvements` | silver | un événement | 13 734 | Fusions, scissions, changements de code |
| `staging.stg_cog_departements`, `stg_cog_regions` | silver | un département, une région | 101, 18 | Codes et noms |
| `staging.stg_meteo_des_forets` | silver | un département × un jour | 35 616 | Niveau de danger du jour (bulletin de la veille) |
| `staging.stg_meteo_quotidienne` | silver | une station × un jour | 859 630 | TX et UN validées (table, pas vue) |
| `staging.stg_geo_communes` | silver | une commune | 34 969 | Centre et intercommunalité |
| `staging.stg_osm_secours` | silver | un objet OSM | 33 035 | Casernes et points d'eau classés |
| `staging.stg_temps_trajet` | silver | une commune | 4 293 | Minutes et km depuis la caserne la plus proche |
| `intermediate.int_feux_rattachement_communes` | silver | un code déclaré × une date | 26 339 | Correspondance commune déclarée → commune actuelle |
| `intermediate.int_feux_communes` | silver | un feu | 27 444 | Feux avec commune, département et région actuels |
| `intermediate.int_feux_rejets` | silver | un feu rejeté | 0 | Feux non rattachables, avec le motif |
| `intermediate.int_feux_niveau_danger` | silver | un feu | 27 444 | Niveau de danger du jour de l'alerte |
| `intermediate.int_meteo_departement_jour` | silver | un département × un jour | 47 916 | Moyennes TX et UN des stations |
| `intermediate.int_communes_distance_point_eau` | silver | une commune | 4 293 | Distance au point d'eau le plus proche |
| `marts.fct_feux` | gold | un feu | 27 444 | Tout ce que la carte affiche pour un feu |
| `marts.fct_jours_departement` | gold | un département × un jour | 368 953 | Danger, météo, départs et ha brûlés, jours sans feu compris |
| `marts.dim_secours` | gold | une caserne ou un point d'eau | 33 035 | Secours affichés sur la carte |

Les colonnes de chaque table sont décrites dans les fichiers `.yml` de `models/` ; `dbt docs generate` puis
`dbt docs serve` les affiche dans un site de documentation.
