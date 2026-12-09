# Glossaire

Le sens des mots du projet, pour que toute l'équipe parle de la même chose.
Le glossaire définit les **termes** ; d'où viennent les données, c'est le [catalogue](catalogue.md) ;
comment elles sont transformées, c'est la [généalogie](genealogie.md).

Quand une définition dépend d'un choix du projet, la colonne « Dans le projet » le dit.

## 1. Les feux

| Terme | Définition | Dans le projet |
|---|---|---|
| **Feu de forêt** | Incendie qui a touché au moins en partie une forêt, une lande, un maquis ou une garrigue (définition de la BDIFF). | Seuls les feux de type « forêt » de la BDIFF sont chargés (filtre par défaut du portail). |
| **Départ de feu** | Un feu enregistré dans la BDIFF, quelle que soit sa surface. | Compté dans `nb_departs` de `fct_jours_departement`, au jour de la première alerte. |
| **Date de première alerte** | Date et heure où les secours ont été prévenus pour la première fois. | Colonne `date_heure_alerte` ; sert à l'infobulle de la carte et aux départs par tranche horaire. |
| **Surface parcourue** | Surface totale touchée par le feu, en hectares (1 ha = 10 000 m²). | Publiée en m² par la BDIFF, convertie en ha dans le staging. |
| **Surfaces par type** | Découpage de la surface parcourue : forêt, maquis et garrigues, autres surfaces naturelles, agricoles, autres. | 5 colonnes `surface_*_ha`. La BDIFF a changé de formulaire en 2023 : le détail des surfaces non boisées n'est pas repris. |
| **Précision des surfaces** | Indique si la surface a été **mesurée** (sur le terrain ou par GPS) ou **estimée**. | Vide pour la moitié des feux environ (13 724 sur 27 444). |
| **Feu de 1 ha ou plus** | Feu dont la surface parcourue atteint 1 hectare. | Colonne `depasse_1ha`. C'est aussi le seuil des contours satellite : en dessous, le feu fait moins de 25 pixels Sentinel-2. |
| **Cause** | Origine du feu selon la BDIFF : Malveillance, Involontaire (particulier), Involontaire (travaux), Accidentelle, Naturelle (foudre). | Vide pour 14 350 feux : cause **non renseignée**, ce qui n'est pas la même chose que « inconnue ». |
| **Type de peuplement** | Code de 1 à 6 décrivant la végétation touchée. | Repris tel quel dans le staging (`code_type_peuplement`), pas dans les marts ; vide pour environ 2 feux sur 3. Libellés à reprendre du PDF de définitions de la BDIFF. |
| **Contour d'un feu** | Polygone de la surface réellement brûlée, tracé sur des images satellite. | Calculé pour les feux de 1 ha ou plus de Nouvelle-Aquitaine (Sentinel-2) ou repris d'EFFIS. Un contour est **fiable** si sa surface est à un facteur 2 de celle de la BDIFF et qu'aucune autre tache comparable n'est dans la zone. |
| **NBR** | *Normalized Burn Ratio* : indice calculé sur les images satellite (proche et moyen infrarouge), haut sur la végétation saine, bas sur ce qui a brûlé. | Un pixel est classé brûlé si son NBR baisse de plus de 0,27 entre l'image d'avant et celle d'après le feu. |

## 2. Le territoire

| Terme | Définition | Dans le projet |
|---|---|---|
| **COG** | Code officiel géographique de l'INSEE : liste officielle des communes, départements et régions, avec leurs codes, mise à jour chaque 1er janvier. | Millésime 2026 (variable `millesime_cog` de `dbt_project.yml`). |
| **Code INSEE (code commune)** | Code à 5 caractères qui identifie une commune (ex. 33229 = Lanton). Ce n'est pas le code postal. | `code_commune`. |
| **Commune déclarée** | Commune notée dans la BDIFF au moment du feu. | `code_commune_declare` : peut désigner une commune qui a fusionné depuis. |
| **Commune actuelle** | Commune qui existe au 1er janvier du millésime du COG, après les fusions. | `code_commune` : tous les feux y sont rattachés, pour comparer les communes d'une année à l'autre. |
| **Fusion de communes** | Regroupement de plusieurs communes en une « commune nouvelle », avec un seul code. | Suivie grâce aux mouvements du COG (`stg_cog_mouvements`). |
| **Rattachement** | Passage de la commune déclarée à la commune actuelle. | `statut_rattachement` : « code actuel » (27 275 feux), « rattaché via les mouvements du COG » (61), « code périmé à la date du feu, rattaché » (108). Aucun feu rejeté. |
| **Intercommunalité (EPCI)** | Établissement public de coopération intercommunale : regroupement de communes (communauté de communes, d'agglomération...). | Sert à regrouper les communes sur le tableau de bord, à la place des massifs forestiers. |
| **Centre de la commune** | Point fourni par l'API Découpage administratif, situé dans la commune. | Position de chaque feu sur la carte, car la BDIFF ne donne pas de coordonnées. |
| **Nouvelle-Aquitaine** | Région de code INSEE 75, 12 départements : 16, 17, 19, 23, 24, 33, 40, 47, 64, 79, 86, 87. | Périmètre de la carte et du tableau de bord (Gironde par défaut). Les marts gardent la France entière pour comparer. |

## 3. Le danger et la météo

| Terme | Définition | Dans le projet |
|---|---|---|
| **Météo des forêts** | Bulletin de Météo-France qui donne, par département, le niveau de danger de feu de forêt. | Disponible du 04/06/2024 au 06/10/2026 dans nos fichiers, en saison seulement (juin à septembre environ), en métropole. |
| **Niveau de danger** | Niveau de la Météo des forêts : 1 faible, 2 modéré, 3 élevé, 4 très élevé. | `niveau_danger`. Le niveau du jour J est celui annoncé par le bulletin publié la veille (`niveau_j1`). |
| **Bulletin** | Publication quotidienne de la Météo des forêts, l'après-midi, pour le lendemain et le surlendemain. | La date du bulletin n'est pas la date du niveau : décalage d'un jour. |
| **Jour couvert** | Jour pour lequel un bulletin donne un niveau de danger. | `couverture_indice` explique un niveau vide : hors saison, avant juin 2024 ou outre-mer. |
| **Station météo** | Point de mesure de Météo-France, identifié par un numéro à 8 chiffres (`NUM_POSTE`) dont les 2 premiers sont le département. | 301 stations actives en Nouvelle-Aquitaine depuis 2016. |
| **TX** | Température maximale du jour (°C), mesurée sous abri. | `temperature_max` : moyenne des stations du département dans `fct_jours_departement`. |
| **UN** | Humidité relative minimale du jour (%). | `humidite_min`. Moins de stations la mesurent que la température. |
| **Code qualité** | Note de Météo-France sur chaque mesure : 1 validée, 0 protégée, 9 non vérifiée. | Les mesures « 9 » sont écartées. |

## 4. Les secours

| Terme | Définition | Dans le projet |
|---|---|---|
| **SDIS** | Service départemental d'incendie et de secours : les pompiers d'un département (SDIS 33 en Gironde). | Le détail des interventions n'est pas en open data (à demander) ; leur nombre par département et par année l'est (jeu « Interventions réalisées par les SIS »). |
| **Intervention** | Sortie des pompiers à la suite d'un appel, quelle que soit sa nature (incendie, secours à personne, accident...). | Une intervention n'est pas un feu : un feu peut en demander plusieurs, et beaucoup d'interventions ne concernent pas un feu. |
| **Feu de végétation (SDIS)** | Intervention des pompiers sur un feu d'herbes, de broussailles, de talus ou de forêt. | Plus large que le « feu de forêt » de la BDIFF : en Gironde, 175 feux de végétation contre 29 feux de forêt BDIFF en 2024. |
| **CIS / caserne** | Centre d'incendie et de secours : la caserne d'où partent les pompiers. | 579 casernes d'OpenStreetMap (`categorie = 'caserne'`). |
| **Point d'eau incendie** | Réserve d'eau utilisable par les pompiers : citerne (`water_tank`), réserve (`fire_water_pond`), point d'aspiration (`suction_point`), poteau incendie (`fire_hydrant`). | 32 456 points d'eau d'OpenStreetMap. |
| **Poteau incendie** | Borne branchée sur le réseau d'eau, surtout en ville et le long des routes. | Exclu des points d'eau de massif. |
| **Point d'eau de massif** | Point d'eau utilisable en forêt : citerne, réserve ou point d'aspiration (tout sauf les poteaux). | `est_point_eau_massif` ; distance dans `km_point_eau_massif`. |
| **DFCI** | Défense des forêts contre l'incendie : pistes, points d'eau et aménagements des massifs. | La liste officielle des points d'eau DFCI n'est pas en open data ; OpenStreetMap la remplace en attendant. |
| **Temps de trajet** | Minutes de route en voiture entre la caserne la plus proche et le centre de la commune, calculées avec OSRM. | `minutes_trajet`. C'est une estimation : ni le traitement de l'alerte ni le départ de la caserne ne sont comptés. |
| **Distance au point d'eau** | Distance à vol d'oiseau (km) entre le centre de la commune et le point d'eau le plus proche. | `km_point_eau` (tous) et `km_point_eau_massif` (hors poteaux). |

## 5. Les données et le pipeline

| Terme | Définition | Dans le projet |
|---|---|---|
| **Pipeline** | Chaîne de traitements qui va des fichiers sources aux tables lues par l'application. | `extract/` (Python) puis `dbt build` (SQL). |
| **Architecture médaillon** | Organisation en trois couches : bronze (brut), silver (nettoyé et relié), gold (prêt à l'emploi). | bronze = `data/raw/`, silver = `staging` + `intermediate`, gold = `marts`. |
| **Staging** | Couche où chaque source est typée, renommée et réduite aux colonnes utiles, sans être croisée avec les autres. | Un modèle par source (`stg_*`) : des vues, sauf `stg_meteo_quotidienne`, stockée en table car volumineuse. |
| **Intermediate** | Couche où les sources sont reliées entre elles. | `int_*` : rattachement aux communes, niveau de danger, moyennes météo, distances. |
| **Mart** | Table finale pensée pour un usage (ici l'app). | `fct_feux`, `fct_jours_departement`, `dim_secours`. |
| **Schéma en étoile** | Modèle avec des tables de faits (les événements, les mesures) entourées de dimensions (le contexte : lieu, date...). | Deux faits (feux, jours × départements) et une dimension (secours). |
| **Grain** | Ce que représente une ligne d'une table. | `fct_feux` : un feu ; `fct_jours_departement` : un département un jour. |
| **id_feu** | Identifiant unique d'un feu : année-département-numéro (ex. 2025-33-15965). | Le numéro BDIFF seul n'est unique que par année et département. |
| **Test dbt** | Requête qui vérifie une règle de qualité ; elle échoue si elle trouve des lignes fautives. | 123 tests (dernier `dbt build`), dont « aucun feu perdu entre les couches ». |
| **Rejet** | Feu écarté du pipeline faute de pouvoir le rattacher, gardé avec son motif. | `int_feux_rejets` : vide avec la BDIFF 2016-2025 et le COG 2026. |
| **Glossaire / catalogue / généalogie** | Le glossaire définit les mots ; le catalogue décrit les sources (origine, licence, contenu) ; la généalogie (*data lineage*) décrit le chemin d'une donnée de la source au résultat. | Les trois fichiers de `docs/modele/`. |
