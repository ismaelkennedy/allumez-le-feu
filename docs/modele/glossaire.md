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
| **Intercommunalité (EPCI)** | Établissement public de coopération intercommunale : regroupement de communes (communauté de communes, d'agglomération...). | Sert à regrouper les communes sur le tableau de bord, à défaut des massifs officiels. |
| **Massif forestier** | Grand ensemble de forêt d'un seul tenant, unité d'organisation de la DFCI (en Gironde : Landes girondines, Médoc, Bassin d'Arcachon...). | La liste officielle des massifs (ARDFCI) est sur PIGMA, avec un compte : accès demandé. En attendant, un massif sera approché par les communes boisées à 50 % ou plus, regroupées par intercommunalité. Pas encore construit. |
| **Taux de boisement** | Part de la surface d'une commune couverte par la forêt (%), mesurée par l'IGN sur photos aériennes. | Couche `taux_boisement_communal` de l'IGN, photos de 2009 en Gironde. Téléchargé, pas encore dans dbt. |
| **Zone exposée** | Zone où le risque de feu de forêt impose des obligations (débroussaillement, règles d'urbanisme), fixée par arrêté. | 479 zones de l'ARDFCI (Gironde, Dordogne, Landes, Lot-et-Garonne). Téléchargées, pas encore dans dbt. |
| **Centre de la commune** | Point fourni par l'API Découpage administratif, situé dans la commune. | Position d'un feu quand on n'a pas son contour (27 395 feux sur 27 444), car la BDIFF ne donne pas de coordonnées. Les 49 feux qui ont un contour fiable sont placés au centre de la surface brûlée. |
| **Nouvelle-Aquitaine** | Région de code INSEE 75, 12 départements : 16, 17, 19, 23, 24, 33, 40, 47, 64, 79, 86, 87. | Périmètre de la carte et du tableau de bord (Gironde par défaut). Les marts gardent la France entière pour comparer. |

## 3. Le danger et la météo

| Terme | Définition | Dans le projet |
|---|---|---|
| **Météo des forêts** | Bulletin de Météo-France qui donne, par département, le niveau de danger de feu de forêt. | Disponible du 04/06/2024 au 06/10/2026 dans nos fichiers, en saison seulement (juin à septembre environ), en métropole. |
| **Niveau de danger** | Niveau de la Météo des forêts : 1 faible, 2 modéré, 3 élevé, 4 très élevé. | `niveau_danger`. Le niveau du jour J est celui annoncé par le bulletin publié la veille (`niveau_j1`). |
| **Bulletin** | Publication quotidienne de la Météo des forêts, l'après-midi, pour le lendemain et le surlendemain. | La date du bulletin n'est pas la date du niveau : décalage d'un jour. |
| **Jour couvert** | Jour pour lequel un bulletin donne un niveau de danger. | `couverture_indice` explique un niveau vide : hors saison, avant juin 2024 ou outre-mer. |
| **Vent le plus fort (FXY, DXY)** | Vitesse (m/s) et direction (degrés) du vent moyen sur 10 minutes le plus fort de la journée. | `fct_vent_stations`, pour les flèches de vent de la carte. |
| **Station météo** | Point de mesure de Météo-France, identifié par un numéro à 8 chiffres (`NUM_POSTE`) dont les 2 premiers sont le département. | 301 stations actives en Nouvelle-Aquitaine depuis 2016. |
| **TX** | Température maximale du jour (°C), mesurée sous abri. | `temperature_max` : moyenne des stations du département dans `fct_jours_departement`. |
| **UN** | Humidité relative minimale du jour (%). | `humidite_min`. Moins de stations la mesurent que la température. |
| **IFM (Indice forêt météo)** | En anglais FWI (*Fire Weather Index*). Indice canadien calculé chaque jour à partir de la température, de l'humidité, du vent et de la pluie des jours précédents : plus il est haut, plus un feu part et se propage facilement. Pas de borne maximale fixe. | Valeurs de Copernicus (jeu `cems-fire-historical-v1`, grille de ~25 km), car Météo-France ne publie que le niveau de 1 à 4. Disponible tous les jours de 2016 à 2025, contrairement à la Météo des forêts. Dans la base : `ifm` et `classe_ifm` de `fct_feux` et `fct_jours_departement` (2016-2019 chargées, le reste en cours). |
| **Seuil d'IFM** | Valeur d'IFM à partir de laquelle on renforce le dispositif. | KPI P1 de [docs/kpi/kpi.md](../kpi/kpi.md) ; le seuil actuel n'est publié nulle part, il se mesure. |
| **Code qualité** | Note de Météo-France sur chaque mesure : 1 validée, 0 protégée, 9 non vérifiée. | Les mesures « 9 » sont écartées. |

## 4. Les secours

| Terme | Définition | Dans le projet |
|---|---|---|
| **SDIS** | Service départemental d'incendie et de secours : les pompiers d'un département (SDIS 33 en Gironde). | Le détail des interventions n'est pas en open data (à demander) ; leur nombre par département et par année l'est (jeu « Interventions réalisées par les SIS », `stg_sdis_interventions`). |
| **Contrôle de volume SDIS / BDIFF** | Comparaison, par département et par année, du nombre de feux de la BDIFF avec le nombre de feux de végétation des pompiers. | `fct_controle_sdis_bdiff`. En Gironde, la BDIFF compte 24 % à 38 % des feux du SDIS, sauf en 2024 (17 %) : la BDIFF 2024 semble incomplète. |
| **Intervention** | Sortie des pompiers à la suite d'un appel, quelle que soit sa nature (incendie, secours à personne, accident...). | Une intervention n'est pas un feu : un feu peut en demander plusieurs, et beaucoup d'interventions ne concernent pas un feu. |
| **Feu de végétation (SDIS)** | Intervention des pompiers sur un feu d'herbes, de broussailles, de talus ou de forêt. | Plus large que le « feu de forêt » de la BDIFF : en Gironde, 175 feux de végétation contre 29 feux de forêt BDIFF en 2024. |
| **CIS / caserne** | Centre d'incendie et de secours : la caserne d'où partent les pompiers. | 579 casernes d'OpenStreetMap (`categorie = 'caserne'`). |
| **Point d'eau incendie (PEI)** | Réserve d'eau utilisable par les pompiers : citerne (`water_tank`), réserve (`fire_water_pond`), point d'aspiration (`suction_point`), poteau incendie (`fire_hydrant`). | 32 459 points d'eau d'OpenStreetMap, plus 41 702 points publiés par les SDIS 16, 24, 64 et 86 (`stg_pei_sdis`). Le SDIS 33 ne publie pas les siens. |
| **Poteau incendie** | Borne branchée sur le réseau d'eau, surtout en ville et le long des routes. | Exclu des points d'eau de massif. |
| **Point d'eau de massif** | Point d'eau utilisable en forêt : citerne, réserve ou point d'aspiration (tout sauf les poteaux). | `est_point_eau_massif` ; distance dans `km_point_eau_massif`. |
| **DFCI** | Défense des forêts contre l'incendie : pistes, points d'eau et aménagements des massifs. | La liste officielle des points d'eau DFCI n'est pas en open data ; OpenStreetMap la remplace en attendant. |
| **Temps de trajet** | Minutes de route en voiture entre la caserne la plus proche et le centre de la commune, calculées avec OSRM. | `minutes_trajet`. C'est une estimation : ni le traitement de l'alerte ni le départ de la caserne ne sont comptés. |
| **Distance au point d'eau** | Distance à vol d'oiseau (km) entre le centre de la commune et le point d'eau le plus proche. | `km_point_eau` (tous) et `km_point_eau_massif` (hors poteaux). |

## 5. Le calendrier

| Terme | Définition | Dans le projet |
|---|---|---|
| **Zone de vacances** | Les académies sont réparties en trois zones (A, B, C) qui n'ont pas les mêmes vacances d'hiver et de printemps. | Toute la Nouvelle-Aquitaine est en zone A. `est_vacances_scolaires` n'est rempli que pour la région. |
| **Jour férié** | Jour chômé fixé par la loi (1er mai, 14 juillet, 15 août...). | `est_ferie` (métropole). Vide, et non « faux », pour les années hors du fichier et en outre-mer. |
| **Jour de la semaine** | Numéro ISO : 1 = lundi, 7 = dimanche. | `jour_semaine`, `est_weekend` (samedi ou dimanche). |

## 6. Les données et le pipeline

| Terme | Définition | Dans le projet |
|---|---|---|
| **Pipeline** | Chaîne de traitements qui va des fichiers sources aux tables lues par l'application. | `extract/` (Python) puis `dbt build` (SQL). |
| **Architecture médaillon** | Organisation en trois couches : bronze (brut), silver (nettoyé et relié), gold (prêt à l'emploi). | bronze = `data/raw/`, silver = `staging` + `intermediate`, gold = `marts`. |
| **Staging** | Couche où chaque source est typée, renommée et réduite aux colonnes utiles, sans être croisée avec les autres. | Un modèle par source (`stg_*`) : des vues, sauf `stg_meteo_quotidienne`, stockée en table car volumineuse. |
| **Intermediate** | Couche où les sources sont reliées entre elles. | `int_*` : rattachement aux communes, niveau de danger, moyennes météo, distances. |
| **Mart** | Table finale pensée pour un usage (ici l'app). | `fct_feux`, `fct_jours_departement`, `fct_vent_stations`, `fct_controle_sdis_bdiff`, `dim_secours`. |
| **Schéma en étoile** | Modèle avec des tables de faits (les événements, les mesures) entourées de dimensions (le contexte : lieu, date...). | Faits : feux, jours × départements, vent par station, contrôle SDIS ; une dimension : secours. |
| **Grain** | Ce que représente une ligne d'une table. | `fct_feux` : un feu ; `fct_jours_departement` : un département un jour. |
| **id_feu** | Identifiant unique d'un feu : année-département-numéro (ex. 2025-33-15965). | Le numéro BDIFF seul n'est unique que par année et département. |
| **Test dbt** | Requête qui vérifie une règle de qualité ; elle échoue si elle trouve des lignes fautives. | 183 tests (dernier `dbt build`, 10 décembre 2026), dont « aucun feu perdu entre les couches ». |
| **Rejet** | Feu écarté du pipeline faute de pouvoir le rattacher, gardé avec son motif. | `int_feux_rejets` : vide avec la BDIFF 2016-2025 et le COG 2026. |
| **Glossaire / catalogue / généalogie** | Le glossaire définit les mots ; le catalogue décrit les sources (origine, licence, contenu) ; la généalogie (*data lineage*) décrit le chemin d'une donnée de la source au résultat. | Les trois fichiers de `docs/modele/`. |

## 7. Après le feu (ouverture)

Détail et chiffres : `docs/kpi/ouverture_apres_feu.md`.

| Terme | Définition | Dans le projet |
|---|---|---|
| **Bois sur pied** | Arbre vendu debout : l'acheteur paie la coupe et le transport. Son prix est donné en € par m³. | Pin maritime : 53 €/m³ en 2025 (France Bois Forêt). |
| **Décote du bois brûlé** | Baisse du prix d'un bois brûlé par rapport à un bois sain. Elle augmente avec le temps (insectes, bleuissement). | 15 à 40 % selon la presse ; c'est le KPI A2 (délai de récolte) qui la fait varier. |
| **Reconstitution** | Replantation d'une forêt détruite (feu, tempête, maladie). Obligatoire pour une forêt gérée durablement. | 2 000 à 4 000 €/ha (Sénat). |
| **Label bas-carbone** | Label de l'État : une entreprise finance un projet (ici une replantation) et reçoit des certificats pour le CO₂ stocké. | Environ 159 t de CO₂ certifiées par ha replanté, à 35 € la tonne (I4CE 2025). |
| **Rabais** (Label bas-carbone) | Part des tonnes de CO₂ qu'on ne certifie pas, par prudence (risque de feu, de tempête...). | 22 % en moyenne. |
| **ASA de DFCI** | Association syndicale autorisée de défense des forêts contre l'incendie : les propriétaires du massif landais, regroupés depuis le feu de 1949, entretiennent pistes et points d'eau. | Acteur de la piste O3. |
| **Sinistre de grande ampleur** | Arrêté qui permet aux propriétaires d'abattre les arbres brûlés sans autorisation préalable. | Pris en 2022 et en 2026 en Gironde. |
| **NBR** (*Normalized Burn Ratio*) | Indice calculé sur une image satellite, qui baisse quand la végétation brûle et remonte quand elle repousse. | Déjà utilisé pour les contours ; servirait au KPI A6 (repousse). |
