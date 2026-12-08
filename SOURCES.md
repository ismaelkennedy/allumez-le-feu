# Sources de données

Les sources utilisées par l'app (carte et tableau de bord). Les scripts de téléchargement sont décrits dans `sources/README.md`. L'onglet « Sources et mentions » de l'app en donne la version pour le lecteur : les mettre à jour ensemble. « À vérifier » : la licence n'a pas été relue sur la page de la source.

## Utilisées par l'app

| Source | Producteur | Ce qu'on en tire | Accès | Licence | Script | Utilisée dans |
|---|---|---|---|---|---|---|
| BDIFF (Base de données sur les incendies de forêts en France) | Ministère chargé de l'agriculture, application gérée par l'IGN | Départs de feu : commune, date et heure de l'alerte, surface brûlée par type (forêt, agricole, autres espaces naturels), cause (`Nature`), bâtiments détruits, décès | https://bdiff.agriculture.gouv.fr/ (export CSV par formulaire) | Pas de licence ouverte : mentions légales du site (https://bdiff.agriculture.gouv.fr/mentions-legales, section 7), usage personnel, associatif ou professionnel, pas d'usage commercial ni publicitaire ; citer le site comme source, avec « droits de reproduction réservés et strictement limités » | Aucun : export à la main dans `data/Incendies.csv` | Carte, tableau de bord |
| Archives de la Météo des forêts | Météo-France | Niveau de danger prévu la veille par département et par jour (1 faible à 4 très élevé), de juin à septembre, depuis 2024 | https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets | Licence Ouverte 2.0 | `telecharger_meteo_des_forets.py` | Tableau de bord (seuil actuel, dans « Redéfinir le seuil ») |
| Données climatologiques de base, quotidiennes | Météo-France | Température maximale (`TX`) et humidité minimale (`UN`) par station et par jour | https://www.data.gouv.fr/datasets/donnees-climatologiques-de-base-quotidiennes | Licence Ouverte 2.0 | `telecharger_meteo.py` | Carte (zones), tableau de bord (redéfinir le seuil) |
| OpenStreetMap | Contributeurs OpenStreetMap | Casernes de pompiers ; points d'eau incendie (citernes, réserves, points d'aspiration, poteaux) | API Overpass (https://overpass-api.de) | ODbL | `telecharger_osm.py` | Carte, tableau de bord (Q1, Q2) |
| Points d'eau incendie (PEI) des SDIS de Charente, Dordogne et Vienne | SDIS 16, 24 et 86, publiés sur PIGMA (GIP ATGeRi) | Poteaux et bouches incendie, réserves, citernes, points d'aspiration, avec leur type ; sans les points prescrits ni les indisponibles. Les autres SDIS de la région, dont la Gironde, ne publient pas les leurs | Service WFS https://www.pigma.org/geoserver/ows, couches `SDIS_16:deci_hydrant_sdis16`, `SDIS_24:hydrants_sdis_24_public`, `sdis-vienne:hydrants_sdis_86_public`, sans compte | À vérifier : la fiche PIGMA du SDIS 16 dit « données ouvertes » sans nommer de licence, celles des SDIS 24 et 86 n'en disent rien | `telecharger_pei.py` | Tableau de bord (Q2 : distance au point d'eau le plus proche), pas la carte |
| OSRM | Projet OSRM, sur les routes d'OpenStreetMap | Temps de trajet en voiture depuis la caserne la plus proche, pour chaque commune touchée par un feu | Serveur de démonstration https://router.project-osrm.org | Données ODbL ; serveur de démonstration à utiliser avec modération | `calculer_temps_trajet.py` | Carte (infobulle), tableau de bord (Q1) |
| API Découpage administratif | État (geo.api.gouv.fr), données INSEE et IGN | Centre de chaque commune de Nouvelle-Aquitaine, pour placer les feux ; son intercommunalité, pour approcher les massifs | https://geo.api.gouv.fr/communes | Licence Ouverte, à vérifier | `telecharger_geo.py` | Carte, tableau de bord |
| france-geojson | Grégoire David, d'après les contours IGN | Contours de la région et des 12 départements | https://github.com/gregoiredavid/france-geojson | À vérifier sur le dépôt | `telecharger_geo.py` | Carte, tableau de bord |
| Sentinel-2 niveau 2A | Copernicus (Commission européenne, ESA) | Contour des feux de 1 ha ou plus, tracé par nous avec la baisse de l'indice NBR (bandes B8A et B12, masque SCL) entre une image avant et une image après l'alerte ; gardé seulement s'il est fiable | Catalogue Earth Search d'Element 84 (https://earth-search.aws.element84.com/v1), images COG sur AWS, sans compte | Licence des données Copernicus Sentinel : libre, mention « Contains modified Copernicus Sentinel data [année] » obligatoire | `calculer_contours_feux.py` | Carte (contours) |
| EFFIS, surfaces brûlées | Copernicus Emergency Management Service, JRC (Commission européenne) | Contours des feux tracés par EFFIS sur Sentinel-2, rattachés à nos feux BDIFF ; servent quand notre contour n'est pas fiable | Service WFS https://maps.effis.emergency.copernicus.eu/effis, couche `modis.ba.poly.<année>` | CC BY 4.0, © Union européenne (https://forest-fire.emergency.copernicus.eu/about-effis/data-license) : citer la source et signaler les modifications | `telecharger_effis.py` | Carte (contours) |
| Sentinel-2 niveau 2A, image « visual » | Copernicus (Commission européenne, ESA) | Image en couleurs naturelles prise après chaque feu dont on a cherché le contour (carré de 10 km, 20 m par pixel) | Catalogue Earth Search d'Element 84, sans compte | Libre, mention « Contains modified Copernicus Sentinel data [année] » obligatoire | `telecharger_images_apres.py` | Carte (bouton « Après le feu ») |
| Sentinel-2 cloudless 2025 | EOX IT Services | Fond de carte : mosaïque de l'année sans nuages, 10 m | Chargé par la carte à l'affichage (https://tiles.maps.eox.at), sans clé | CC BY-NC-SA 4.0 : usage non commercial, mention « Sentinel-2 cloudless 2025 by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025) » | Aucun | Carte |

## Téléchargées mais pas encore utilisées

| Source | Producteur | Ce qu'on en tire | Accès | Licence | Script | Pourquoi |
|---|---|---|---|---|---|---|
| FIRMS (satellite VIIRS S-NPP) | NASA | Points chauds détectés par satellite, avec date et heure | https://firms.modaps.eosdis.nasa.gov/ | Données NASA, libres d'utilisation, citation demandée | `telecharger_firms.py` | Pour suivre l'avancée des grands feux, une prochaine étape |

## Pas en open data, à demander

| Donnée | Qui la détient | Pour quel indicateur |
|---|---|---|
| Heures d'alerte, de départ et d'arrivée des pompiers | SDIS | Délai d'intervention réel (Q1) |
| Points d'eau DFCI, avec leur état | GIP ATGeRi (plateforme PIGMA), DFCI | Couverture en eau des massifs (fiche KPI 3) |
| Contours des feux | SDIS, DFCI. Le satellite (Sentinel-2, EFFIS) n'en donne que 16 sur 136 feux de 1 ha ou plus en 2025 | Feux passés à moins de 200 m d'une maison |
