# Sources de données

Les sources utilisées par l'app (carte et tableau de bord). Les scripts d'extraction sont dans `extract/` (ordre de lancement : `README.md`). L'onglet « Sources et mentions » de l'app en donne la version pour le lecteur : les mettre à jour ensemble. « À vérifier » : la licence n'a pas été relue sur la page de la source.

## Utilisées par l'app

| Source | Producteur | Ce qu'on en tire | Accès | Licence | Script | Utilisée dans |
|---|---|---|---|---|---|---|
| BDIFF (Base de données sur les incendies de forêts en France) | Ministère chargé de l'agriculture, application gérée par l'IGN | Départs de feu : commune, date et heure de l'alerte, surface brûlée par type (forêt, agricole, autres espaces naturels), cause (`Nature`), bâtiments détruits, décès | https://bdiff.agriculture.gouv.fr/ (export CSV par formulaire) | Pas de licence ouverte : mentions légales du site (https://bdiff.agriculture.gouv.fr/mentions-legales, section 7), usage personnel, associatif ou professionnel, pas d'usage commercial ni publicitaire ; citer le site comme source, avec « droits de reproduction réservés et strictement limités » | `extract/extract_bdiff.py` (export automatique du formulaire ; à la main : `docs/procedures/bdiff.md`) | Carte, tableau de bord |
| Code officiel géographique (COG) | INSEE | Communes, départements et régions en vigueur, et l'historique des fusions : chaque feu est rattaché à sa commune actuelle | https://www.data.gouv.fr/datasets/code-officiel-geographique-1 | Licence Ouverte 2.0 | `extract/extract_communes.py` | Carte, tableau de bord |
| Archives de la Météo des forêts | Météo-France | Niveau de danger prévu la veille par département et par jour (1 faible à 4 très élevé), de juin à septembre, depuis 2024 | https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets | Licence Ouverte 2.0 | `extract/extract_meteo_des_forets.py` | Tableau de bord (seuil actuel, dans « Redéfinir le seuil ») |
| Données climatologiques de base, quotidiennes | Météo-France | Température maximale (`TX`), humidité minimale (`UN`) et vent le plus fort (`FXY`, direction `DXY`) par station et par jour | https://www.data.gouv.fr/datasets/donnees-climatologiques-de-base-quotidiennes | Licence Ouverte 2.0 | `extract/extract_meteo_quotidienne.py` | Carte (zones, vent), tableau de bord (redéfinir le seuil) |
| OpenStreetMap | Contributeurs OpenStreetMap | Casernes de pompiers ; points d'eau incendie (citernes, réserves, points d'aspiration, poteaux) | API Overpass (https://overpass-api.de) | ODbL | `extract/extract_osm.py` | Carte, tableau de bord (Q1, Q2) |
| Points d'eau incendie (PEI) des SDIS de Charente, Dordogne, Pyrénées-Atlantiques et Vienne | SDIS 16, 24, 64 et 86, publiés sur PIGMA (GIP ATGeRi) | Poteaux et bouches incendie, réserves, citernes, points d'aspiration, avec leur type ; sans les points prescrits ni les indisponibles. Les autres SDIS de la région, dont la Gironde, ne publient pas les leurs | Service WFS https://www.pigma.org/geoserver/ows, couches `SDIS_16:deci_hydrant_sdis16`, `SDIS_24:hydrants_sdis_24_public`, `SDIS_64:hydrants_sdis_64_gdb`, `sdis-vienne:hydrants_sdis_86_public`, sans compte | À vérifier : la fiche PIGMA du SDIS 16 dit « données ouvertes » sans nommer de licence, celles des SDIS 24, 64 et 86 n'en disent rien | `extract/extract_pei.py` | Tableau de bord (Q2 : distance au point d'eau le plus proche) et carte |
| OSRM | Projet OSRM, sur les routes d'OpenStreetMap | Temps de trajet en voiture depuis la caserne la plus proche, pour chaque commune de Nouvelle-Aquitaine | Serveur de démonstration https://router.project-osrm.org | Données ODbL ; serveur de démonstration à utiliser avec modération | `extract/calculer_temps_trajet.py` | Carte (infobulle), tableau de bord (Q1) |
| API Découpage administratif | État (geo.api.gouv.fr), données INSEE et IGN | Centre de chaque commune, pour placer les feux ; son intercommunalité, pour approcher les massifs | https://geo.api.gouv.fr/communes | Licence Ouverte, à vérifier | `extract/extract_geo_communes.py` | Carte, tableau de bord |
| france-geojson | Grégoire David, d'après les contours IGN | Contours de la région et des 12 départements | https://github.com/gregoiredavid/france-geojson | À vérifier sur le dépôt | Aucun : fichiers suivis dans `main/geo/` | Carte, tableau de bord |
| Sentinel-2 niveau 2A | Copernicus (Commission européenne, ESA) | Contour des feux de 1 ha ou plus, tracé par nous avec la baisse de l'indice NBR (bandes B8A et B12, masque SCL) entre une image avant et une image après l'alerte ; gardé seulement s'il est fiable | Catalogue Earth Search d'Element 84 (https://earth-search.aws.element84.com/v1), images COG sur AWS, sans compte | Licence des données Copernicus Sentinel : libre, mention « Contains modified Copernicus Sentinel data [année] » obligatoire | `extract/calculer_contours_feux.py` | Carte (contours) |
| EFFIS, surfaces brûlées | Copernicus Emergency Management Service, JRC (Commission européenne) | Contours des feux tracés par EFFIS sur Sentinel-2, rattachés à nos feux BDIFF ; servent quand notre contour n'est pas fiable | Service WFS https://maps.effis.emergency.copernicus.eu/effis, couche `modis.ba.poly.<année>` | CC BY 4.0, © Union européenne (https://forest-fire.emergency.copernicus.eu/about-effis/data-license) : citer la source et signaler les modifications | `extract/extract_effis.py` | Carte (contours) |
| Sentinel-2 niveau 2A, image « visual » | Copernicus (Commission européenne, ESA) | Image en couleurs naturelles prise après chaque feu dont on a cherché le contour (carré de 10 km, 20 m par pixel) | Catalogue Earth Search d'Element 84, sans compte | Libre, mention « Contains modified Copernicus Sentinel data [année] » obligatoire | `extract/extract_images_apres.py` | Carte (bouton « Après le feu ») |
| Sentinel-2 cloudless 2025 | EOX IT Services | Fond de carte : mosaïque de l'année sans nuages, 10 m | Chargé par la carte à l'affichage (https://tiles.maps.eox.at), sans clé | CC BY-NC-SA 4.0 : usage non commercial, mention « Sentinel-2 cloudless 2025 by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025) » | Aucun | Carte |

## Téléchargées pour les KPI, pas encore affichées par l'app

| Source | Producteur | Ce qu'on en tire | Accès | Licence | Script | Où dans la base |
|---|---|---|---|---|---|---|
| Vacances scolaires par zones | Jeu publié sur data.gouv.fr | Jours de vacances de la zone A (toute la Nouvelle-Aquitaine) | https://www.data.gouv.fr/datasets/vacances-scolaires-par-zones | À vérifier | `extract/extract_calendrier.py` | `fct_feux`, `fct_jours_departement` (`est_vacances_scolaires`) |
| Jours fériés | Etalab | Jours fériés de métropole | https://calendrier.api.gouv.fr/jours-feries/metropole.json | Licence Ouverte | `extract/extract_calendrier.py` | `fct_feux`, `fct_jours_departement` (`est_ferie`) |
| Interventions réalisées par les SIS | Ministère de l'Intérieur (DGSCGC) | Feux de végétation par SDIS et par année, pour contrôler le volume de la BDIFF | https://www.data.gouv.fr/datasets/interventions-realisees-par-les-services-d-incendie-et-de-secours | Licence Ouverte | `extract/extract_sdis_interventions.py` | `fct_controle_sdis_bdiff` |
| Taux de boisement communal | IGN, Observatoire des forêts | Part de forêt de chaque commune, pour approcher les massifs | WFS Géoplateforme, couche `ObsForets.Ressources.TxBoisement:taux_boisement_communal` | À vérifier | `extract/extract_boisement.py` | Pas encore dans dbt |
| Zones exposées au feu de forêt | ARDFCI, sur PIGMA | Contours des zones exposées (Gironde, Dordogne, Landes, Lot-et-Garonne) | WFS PIGMA, couche `ardfci:feu_foret_zones_exposees_s`, sans compte | À vérifier | `extract/extract_zones_exposees.py` | Pas encore dans dbt |
| IFM journalier (FWI) | Copernicus Emergency Management Service (ECMWF) | Indice forêt météo chaque jour, 2016-2025, grille de ~25 km | EWDS (https://ewds.climate.copernicus.eu), jeu `cems-fire-historical-v1`, compte gratuit | Licence des produits Copernicus : libre, citer la source | `extract/extract_ifm.py` | `fct_feux.ifm`, `fct_jours_departement.ifm` (2016-2019 chargées, le reste en cours) |

## Documents publics utilisés pour chiffrer (pas des données téléchargées)

Ces documents donnent les coûts et les seuils des recommandations. Chaque chiffre et son calcul :
[docs/kpi/methode_calculs.md](docs/kpi/methode_calculs.md), sections 5, 6 et 9.

| N° | Document | Ce qu'on en tire | Accès |
|---|---|---|---|
| C1 | Cour des comptes, chambre régionale Nouvelle-Aquitaine : rapport d'observations définitives sur le SDIS de la Gironde (2023, NAR2024-003) | Coûts directs des feux de 2022 (10,75 M€, p. 40), remboursements des colonnes et groupes de renfort (tableau 9, p. 40), zones d'appui (3 M€, p. 41), guet aérien (p. 29) | https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf |
| C2 | Sénat, rapport d'information n° 856 (2021-2022) sur les feux de forêt | 20 800 ha brûlés en Gironde en 2022 ; reconstitution de la forêt, 2 000 à 4 000 €/ha (DGPE) ; 2 millions de m³ de bois brûlé (après-feu) | https://www.senat.fr/rap/r21-856/r21-856_mono.html |
| C3 | Arrêté du 26 septembre 2023, indemnité horaire des sapeurs-pompiers volontaires (NOR IOME2321525A) | 8,61 €/h (sapeur) à 10,43 €/h (sous-officier) ; revalorisé d'environ 1 % depuis | Légifrance, recherche par NOR |
| C4 | EFFIS (Copernicus), classes de danger de l'IFM | Limites 5,2 / 11,2 / 21,3 / 38 / 50 ; seuil de R1 = 21,3 | https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast |
| C5 | Agence européenne pour l'environnement (Climate-ADAPT) | Confirme les classes d'IFM de C4 | https://climate-adapt.eea.europa.eu/en/metadata/indicators/fire-weather-index-days-with-high-fire-danger-2011-2099 |
| C6 | I4CE, *Le Label bas-carbone : quel bilan après 6 ans d'existence ?* (juin 2025) | Après-feu : CO₂ par ha replanté, prix des certificats (35 €/t), surfaces replantées en Gironde après 2022 | https://www.i4ce.org/wp-content/uploads/2025/06/Le-Label-bas-carbone-quel-bilan-apres-6-ans-dexistence_V1.pdf |
| C7 | France Bois Forêt, prix des bois sur pied en forêt privée, indicateur 2026 | Après-feu : pin maritime à 53 €/m³ en 2025 | https://franceboisforet.fr/wp-content/uploads/2026/05/FBF_PRIX_PIED_2026_11_web.pdf |
| C8 | Ministère de l'Agriculture, communiqué du 6 août 2026 | Après-feu : feu de Saumos (~39 800 ha), arrêté de sinistre de grande ampleur | https://agriculture.gouv.fr/incendies-en-gironde-et-dans-les-landes-reconnaissance-dun-sinistre-de-grande-ampleur-pour-les |
| P1 | Presse, septembre 2022 | Après-feu : décote du bois brûlé (15 à 40 %). Source faible, à remplacer | https://lecourrier.vn/apres-les-incendies-le-devenir-incertain-du-bois-brule/1074964.html |

## Pistes, pas encore téléchargées

| Source | Producteur | Ce qu'on en tire | Accès | Licence | Script | Pourquoi |
|---|---|---|---|---|---|---|
| FIRMS (satellite VIIRS S-NPP) | NASA | Points chauds détectés par satellite, avec date et heure | https://firms.modaps.eosdis.nasa.gov/ | Données NASA, libres d'utilisation, citation demandée | Aucun | Pour suivre l'avancée des grands feux, une prochaine étape |
| Registre du Label bas-carbone | Ministère de la Transition écologique | Projets de replantation après incendie : commune, surface, tonnes de CO₂ (KPI A3, A4, A5 de l'après-feu) | https://label-bas-carbone.ecologie.gouv.fr/projets | À vérifier | Aucun | Ouverture « après le feu » |
| Récolte de bois par département | Agreste (ministère de l'Agriculture), enquête annuelle de branche | Volume de bois récolté en Gironde, pour mesurer le bois brûlé sauvé (KPI A1) | https://agreste.agriculture.gouv.fr | Licence Ouverte, à vérifier | Aucun | Ouverture « après le feu » |
| Sentinel-2, suivi annuel | Copernicus | Repousse de la végétation sur les contours déjà calculés (KPI A6) | Comme Sentinel-2 ci-dessus | Libre, citer Copernicus | `extract/calculer_contours_feux.py`, à adapter | Ouverture « après le feu » |

## Pas en open data, à demander

| Donnée | Qui la détient | Pour quel indicateur |
|---|---|---|
| Heures d'alerte, de départ et d'arrivée des pompiers | SDIS | Délai d'intervention réel (Q1) |
| Points d'eau DFCI, avec leur état | GIP ATGeRi (plateforme PIGMA), DFCI | Couverture en eau des massifs (`KPI.pdf`, fiche 3 ; remplacée par le test de l'eau dans `docs/kpi/kpi.md`) |
| Contours des feux | SDIS, DFCI. EFFIS n'en donne que 38 sur 356 feux de 1 ha ou plus (2022 et 2025), et nos contours Sentinel-2 ne sont fiables que pour 19 sur 338 | Feux passés à moins de 200 m d'une maison |
| Coût d'un km de piste DFCI ou d'une coupure, récolte des bois brûlés par parcelle | ASA de DFCI, CNPF Nouvelle-Aquitaine, ONF | Chiffrer la piste O3 et le KPI A2 (délai de récolte) de l'après-feu (`docs/kpi/ouverture_apres_feu.md`) |
