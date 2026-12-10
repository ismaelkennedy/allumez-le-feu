# Sources : licences et utilité pour le projet

Mise à jour : 2026-12-06

Pour chaque source proposée : sa licence, et si elle aide à répondre à notre question.

**Notre question** : où concentrer les moyens du SDIS 33, et à partir de quel niveau de la Météo des forêts déclencher le dispositif renforcé, pour **réduire les surfaces brûlées en Gironde** à l'été 2027. La Nouvelle-Aquitaine sert de comparaison.

**Colonne « Vérifiée »** :
- **Oui** : licence lue sur la page officielle de la source ou dans notre fiche source.
- **À confirmer** : licence connue d'après le producteur ou une page secondaire, à relire sur la page du jeu de données avant de l'utiliser.

**Colonne « Utilité »** :
- **Essentielle** : sans elle, on ne peut pas répondre à la question.
- **Utile** : elle précise la réponse (où, quand, pourquoi).
- **Plus tard** : intéressante, mais seulement si on a le temps.
- **Pas utile** : hors de notre question.

## 1. Le feu

| Source | Producteur | Licence | Vérifiée | Utilité | Pourquoi |
|---|---|---|---|---|---|
| BDIFF | IGN / ministère de l'Agriculture | Licence Ouverte 2.0, citer bdiff.agriculture.gouv.fr | Oui | **Essentielle** | La liste des feux : où, quand, quelle surface. C'est la mesure de notre objectif |
| Interventions des SDIS (CSV) | Ministère de l'Intérieur (DGSCGC) | Licence Ouverte 1.0 | Oui | Utile | Nombre de feux de végétation par département et par an (2008-2024) : comparaison Gironde / région |
| Statistiques nationales des SDIS (PDF) | Ministère de l'Intérieur (DGSCGC) | Conditions du site interieur.gouv.fr (pas une licence ouverte) : reproduction libre, sans modifier l'information, en citant la source et en précisant que les droits de reproduction sont réservés et strictement limités. **Usage commercial ou publicitaire interdit** | Oui | Plus tard | Trop agrégées. Les mêmes chiffres existent en CSV ci-dessus, avec une licence plus souple |
| NASA FIRMS (VIIRS, MODIS) | NASA | Aucune restriction (politique de données de la NASA). Citation demandée : FIRMS, LANCE, ESDIS | Oui | Utile | Coordonnées et heures des points chauds : seul moyen open data de localiser un feu plus précisément que la commune. Ne voit que les feux assez grands |
| EFFIS – surfaces brûlées | Commission européenne (Copernicus, JRC) | Données Copernicus : libres, citer la source | À confirmer | Utile | Contour des grands feux : où ils se sont propagés |
| Pyronear (images de fumée) | Pyronear | Apache 2.0 sur Hugging Face ; licence data.gouv.fr non vérifiée | À confirmer | Pas utile | Sert à entraîner un modèle de détection de fumée par caméra : ce n'est pas notre question |

## 2. L'indice et la météo

| Source | Producteur | Licence | Vérifiée | Utilité | Pourquoi |
|---|---|---|---|---|---|
| Météo des forêts (+ archives) | Météo-France | Licence Ouverte 2.0 | Oui | **Essentielle** | Le niveau de danger de chaque jour : c'est l'indice dont on doit fixer le seuil |
| IFM historique (Copernicus EWDS) | Copernicus (CEMS) | Licence Copernicus (libre, citer la source) | À confirmer | Utile | Indice recalculé sur de longues années : utile si l'historique de la Météo des forêts est trop court |
| Données climatologiques quotidiennes | Météo-France | Licence Ouverte 2.0 | Oui | Utile | Température, pluie, vent du jour. Permet de calculer les jours sans pluie |
| Données climatologiques horaires | Météo-France | Licence Ouverte 2.0 | À confirmer | Utile | Vent et humidité à l'heure exacte de l'alerte |
| SIM2 (humidité des sols) | Météo-France | Licence Ouverte 2.0 | À confirmer | Plus tard | Sécheresse du sol, grille de 8 km |
| AROME | Météo-France | Licence Ouverte 2.0 | Oui | Plus tard | Prévisions : utile pour un outil opérationnel, pas pour fixer un seuil à partir du passé |
| ARPEGE | Météo-France | Licence Ouverte 2.0 | Oui | Pas utile | Échelle trop large pour la Gironde |
| ERA5 | Copernicus (ECMWF) | CC BY 4.0, citer Copernicus Climate Change Service | À confirmer | Plus tard | Historique météo mondial, redondant avec les données Météo-France |
| Données changement climatique | Météo-France | Licence Ouverte 2.0 | À confirmer | Pas utile | Projections à long terme, pas pour l'été 2027 |
| Foudre (Météorage) | Météorage | **Payant**, pas d'open data | Oui | Pas utile | Inaccessible gratuitement |

## 3. Le territoire et la forêt

| Source | Producteur | Licence | Vérifiée | Utilité | Pourquoi |
|---|---|---|---|---|---|
| BD Forêt V2 | IGN | Licence Ouverte 2.0 | Oui | **Essentielle** | Où est la forêt et de quel type (pin maritime, feuillus) : surface forestière par commune |
| Admin Express | IGN | Licence Ouverte 2.0 | À confirmer | **Essentielle** | Contours des communes et codes INSEE : permet de relier BDIFF, BD Forêt et la carte |
| Carroyage DFCI 2 km | IGN | Licence Ouverte 2.0 | À confirmer | Utile | Découpage officiel utilisé par les pompiers pour la forêt |
| Inventaire forestier (âge, densité) | IGN | Licence Ouverte 2.0 | À confirmer | Plus tard | Détail des peuplements |
| MNT / LiDAR HD (relief) | IGN | Licence Ouverte 2.0 | À confirmer | Plus tard | La Gironde est plate : gain faible |
| OCS GE | IGN | Licence Ouverte 2.0 | À confirmer | Plus tard | Occupation du sol détaillée |
| Corine Land Cover | Copernicus / SDES | Licence Ouverte 2.0 sur data.gouv.fr | À confirmer | Plus tard | Redondant avec BD Forêt pour notre usage |
| Sentinel-1 | Copernicus (ESA) | Données Copernicus : libres, citer la source | À confirmer | Pas utile | Traitement d'images satellites, trop lourd pour le délai |

## 4. Les moyens et l'eau

| Source | Producteur | Licence | Vérifiée | Utilité | Pourquoi |
|---|---|---|---|---|---|
| OpenStreetMap (casernes, routes) | Contributeurs OSM | **ODbL** : citer OSM et **partager sous la même licence** toute base dérivée | À confirmer | Utile | Casernes et routes : temps de trajet caserne → forêt |
| BD TOPO (routes, plans d'eau, bâtiments) | IGN | Licence Ouverte 2.0 | À confirmer | Utile | Plans d'eau pour les bombardiers, bâtiments près de la forêt. Sans la contrainte de partage d'OSM |
| DFCI Aquitaine (pistes, points d'eau, tours de guet) sur PIGMA | DFCI Aquitaine / GIP ATGeRi | Dépend de la couche (certaines en Licence Ouverte Etalab) | À confirmer | Utile | Points d'eau et pistes : directement liés aux moyens d'intervention |
| Jours où le dispositif renforcé a été déclenché | SDIS 33 / préfecture | Pas en open data | – | **Essentielle** | Sans ça, on ne peut pas comparer le seuil actuel aux feux réels. À demander au SDIS |
| Heures de détection et d'intervention, moyens engagés | SDIS 33 (CODIS) | Pas en open data | – | Utile | À demander au SDIS |

## 5. Les personnes et les enjeux

| Source | Producteur | Licence | Vérifiée | Utilité | Pourquoi |
|---|---|---|---|---|---|
| Population par commune | INSEE | Licence Ouverte 2.0 | À confirmer | Utile | Où il y a du monde à protéger |
| Population carroyée 200 m (Filosofi) | INSEE | Licence Ouverte 2.0 | À confirmer | Plus tard | Plus fin que la commune |
| Campings et hébergements classés | Atout France | Licence Ouverte 2.0 | À confirmer | Utile | Fréquentation estivale en zone de forêt |
| Artificialisation des sols | Cerema | Licence Ouverte 2.0 | À confirmer | Plus tard | Interface habitations / forêt |
| Lignes électriques | RTE (ODRÉ), Enedis | Licence Ouverte 2.0 | À confirmer | Plus tard | Cause possible de départs de feu |
| Trafic routier moyen | Ministère des Transports | Licence Ouverte 2.0 | À confirmer | Plus tard | Pression humaine le long des routes |
| Liste des festivals | Ministère de la Culture | Licence Ouverte 2.0 | À confirmer | Pas utile | Marginal pour notre question |
| Jours fériés (calendrier.api.gouv.fr) | Etalab | Licence Ouverte 2.0 | À confirmer | Plus tard | Les feux partent-ils plus les jours fériés ? |
| Vacances scolaires | Éducation nationale | Licence Ouverte 2.0 | À confirmer | Plus tard | Même idée, pour les vacances |

## 6. Réglementation

| Source | Producteur | Licence | Vérifiée | Utilité | Pourquoi |
|---|---|---|---|---|---|
| Obligations légales de débroussaillement | Ministère de la Transition écologique (Géorisques) | Licence Ouverte 2.0 | À confirmer | Plus tard | Zones réglementées |
| GASPAR (dont PPRIF) | Ministère de la Transition écologique | Licence Ouverte 2.0 | À confirmer | Plus tard | Zonage officiel du risque, pour vérifier la cohérence |
| RPG (parcelles agricoles) | IGN / ASP | Licence Ouverte 2.0 | À confirmer | Plus tard | Champs de céréales au bord des forêts (moissons) |
| Forêts publiques | ONF | Licence Ouverte 2.0 | À confirmer | Pas utile | Le gestionnaire du massif ne change pas la décision |
| Arrêtés d'accès aux massifs | Préfecture de la Gironde | Documents publics, pas de fichier structuré | – | Plus tard | Saisie à la main nécessaire |

## Ce qu'il faut retenir

- **Presque tout est en Licence Ouverte** : réutilisation libre, en citant le producteur et la date de mise à jour.
- **Trois cas à part** :
  - **OpenStreetMap (ODbL)** : si on publie une base qui contient des données OSM, elle doit être partagée sous la même licence. Pour éviter la contrainte, utiliser BD TOPO.
  - **Météorage (foudre)** : payant, à écarter.
  - **Statistiques des SDIS (PDF)** : pas de licence ouverte. Utilisation autorisée pour notre projet (non commercial), mais usage commercial interdit. Utiliser le CSV « Interventions » à la place.
- **Les 2 données les plus importantes ne sont pas en open data** : les jours où le dispositif renforcé a été déclenché, et les heures et moyens d'intervention. Il faut les demander au SDIS 33.

## Remarque sur la deuxième liste

La liste « Détection et prédiction des feux de forêt » est pensée pour **un modèle de prédiction** (carroyage, entraînement, détection de fumée par images) sur des départements pilotes du Sud-Est (Var, Bouches-du-Rhône). Ce n'est pas notre question : nous devons choisir des zones et un seuil pour la Gironde. Une partie de cette liste reste utile (BDIFF, Météo des forêts, BD Forêt, Admin Express, FIRMS), mais Pyronear, ERA5, LiDAR, Sentinel-1 ou les projections climatiques ne sont pas nécessaires pour le rendu du 11 décembre.

## Sources consultées pour les licences

- BDIFF, Météo-France, BD Forêt : fiches sources du projet (`docs/sources/`)
- Interventions des SDIS : https://www.data.gouv.fr/datasets/interventions-realisees-par-les-services-d-incendie-et-de-secours
- Statistiques des SDIS (PDF) : mentions légales du ministère de l'Intérieur, section « Droits de reproduction des contenus mis en ligne », lues le 06/12/2026 : https://www.interieur.gouv.fr/mentions-legales-et-conditions-dutilisation-du-site
- NASA FIRMS : https://www.earthdata.nasa.gov/earth-observation-data/data-use-policy
- ERA5 : https://cds.climate.copernicus.eu/datasets/reanalysis-era5-complete
- IFM historique Copernicus : https://ewds.climate.copernicus.eu/datasets/cems-fire-historical-v1
- Pyronear : https://huggingface.co/datasets/pyronear/pyro-sdis et https://www.data.gouv.fr/datasets/images-de-departs-de-feux-sdis-2024
- PIGMA : https://www.pigma.org
