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
| **Surface parcourue** | Surface totale touchée par le feu, en hectares (1 ha = 10 000 m²). | Publiée en m² par la BDIFF, convertie en ha dans le staging. À vérifier : mesure ou estimation (voir « Précision des surfaces »). |
| **Surfaces par type** | Découpage de la surface parcourue : forêt, maquis et garrigues, autres surfaces naturelles, agricoles, autres. | 5 colonnes `surface_*_ha`. La BDIFF a changé de formulaire en 2023 : le détail des surfaces non boisées n'est pas repris. |
| **Précision des surfaces** | Indique si la surface a été **mesurée** (sur le terrain ou par GPS) ou **estimée**. | Vide pour la moitié des feux environ (13 724 sur 27 444). |
| **Feu de 1 ha ou plus** | Feu dont la surface parcourue atteint 1 hectare. | Colonne `depasse_1ha`. C'est aussi le seuil des contours satellite : en dessous, le feu fait moins de 25 pixels Sentinel-2. |
| **Cause** | Origine du feu selon la BDIFF : Malveillance, Involontaire (particulier), Involontaire (travaux), Accidentelle, Naturelle (foudre). | Vide pour 14 350 feux : cause **non renseignée**, ce qui n'est pas la même chose que « inconnue ». |
| **Taux de cause connue** | Part des feux dont la cause est renseignée. | Indicateur de qualité de la donnée : à publier avant toute « part des feux d'origine humaine », qui ne porte que sur les feux renseignés. |
| **Type de peuplement** | Code de 1 à 6 décrivant la végétation touchée. | Repris tel quel (`code_type_peuplement`), vide pour environ 2 feux sur 3. Libellés à reprendre du PDF de définitions de la BDIFF. |
| **Contour d'un feu** | Polygone de la surface réellement brûlée, tracé sur des images satellite. | Calculé pour les feux de 1 ha ou plus de Nouvelle-Aquitaine (Sentinel-2) ou repris d'EFFIS. Un contour est **fiable** si sa surface est à un facteur 2 de celle de la BDIFF et qu'aucune autre tache comparable n'est dans la zone. |
| **NBR** | *Normalized Burn Ratio* : indice calculé sur les images satellite (proche et moyen infrarouge), haut sur la végétation saine, bas sur ce qui a brûlé. | Un pixel est classé brûlé si son NBR baisse de plus de 0,27 entre l'image d'avant et celle d'après le feu. |
| **Feu fixé** | Feu qui ne progresse plus dans son axe principal de propagation. | Un feu fixé n'est pas éteint. Définition à confirmer auprès d'une source officielle (SDIS, ministère de l'Intérieur). |
| **Feu circonscrit** | Feu entouré complètement par les pompiers : il ne peut plus progresser hors de la zone cernée. | Un feu peut être à la fois maîtrisé et circonscrit. À confirmer. |
| **Feu maîtrisé** | Feu dont les flammes importantes sont éteintes, mais qui garde des foyers chauds à surveiller, avec un risque de reprise. | Ne pas écrire « maîtrisé = éteint ». À confirmer. |
| **Feu éteint** | Feu sans plus aucun foyer actif. | Dernier état dans l'ordre : fixé, puis circonscrit ou maîtrisé, puis éteint. |
| **Pyrocumulus** | Nuage formé par les fumées et l'air chaud montant d'un grand feu, avec condensation. | Signale un feu très intense, donc un risque de comportement extrême. Hors BDIFF : pas utilisé pour les KPIs. |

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
| **Maille** | Niveau géographique d'un calcul : commune, EPCI, département, massif. | Le département est conseillé pour éviter les petits effectifs. |

## 3. Le danger et la météo

| Terme | Définition | Dans le projet |
|---|---|---|
| **Météo des forêts** | Bulletin de Météo-France qui donne, par département, le niveau de danger de feu de forêt. | Disponible du 04/06/2024 au 06/10/2026 dans nos fichiers, en saison seulement (juin à septembre environ), en métropole. |
| **IFM (indice forêt météo)** | Version française du FWI canadien (*Fire Weather Index*). Indice calculé chaque jour à partir de la température, de l'humidité, du vent et des pluies des jours précédents : plus il est haut, plus un feu part et se propage facilement. Il mesure un danger météorologique, **pas une probabilité de feu**. | Valeur numérique de Copernicus (jeu `cems-fire-historical-v1`, variable `fwinx`, maille de ~25 km), téléchargée par `extract/extract_ifm.py` : `fct_feux.ifm` (IFM à l'endroit du feu) et `fct_jours_departement.ifm` (moyenne du département). Sert aux KPI D et P1. Ne pas confondre avec les **niveaux** 1 à 4 de la Météo des forêts. |
| **Classe d'IFM** | Tranche de danger d'EFFIS selon la valeur de l'IFM : très faible (< 5,2), faible, modéré, élevé (≥ 21,3), très élevé (≥ 38), extrême (≥ 50). | `classe_ifm` dans `fct_feux` et `fct_jours_departement`. |
| **Niveau de danger** | Niveau de la Météo des forêts : 1 faible, 2 modéré, 3 élevé, 4 très élevé. | `niveau_danger`. Le niveau du jour J est celui annoncé par le bulletin publié la veille (`niveau_j1`). |
| **Jour de danger élevé** | Jour où le niveau de danger du département atteint le seuil retenu. | Proposition : niveau 3 ou plus. Dénominateur du KPI de décision. Choix du projet, à justifier. |
| **Seuil de danger** | Niveau à partir duquel un jour est compté « à risque ». | À ne pas confondre avec le **seuil d'action**. Le test de sensibilité le fait varier (niveau 3 ou plus contre niveau 4). |
| **Seuil actuel (du SDIS)** | Niveau de danger à partir duquel le SDIS déclenche déjà un renfort. | Information interne, non publique : à obtenir auprès du SDIS ou à déclarer comme **hypothèse**. |
| **Saison des feux (« l'été »)** | Période de risque élevé. | La Météo des forêts couvre juin à septembre environ. Fixer des dates et les justifier (le printemps compte-t-il ?). |
| **Bulletin** | Publication quotidienne de la Météo des forêts, l'après-midi, pour le lendemain et le surlendemain. | La date du bulletin n'est pas la date du niveau : décalage d'un jour. |
| **Jour couvert** | Jour pour lequel un bulletin donne un niveau de danger. | `couverture_indice` explique un niveau vide : hors saison, avant juin 2024 ou outre-mer. |
| **Station météo** | Point de mesure de Météo-France, identifié par un numéro à 8 chiffres (`NUM_POSTE`) dont les 2 premiers sont le département. | 301 stations actives en Nouvelle-Aquitaine depuis 2016. |
| **TX** | Température maximale du jour (°C), mesurée sous abri. | `temperature_max` : moyenne des stations du département dans `fct_jours_departement`. |
| **UN** | Humidité relative minimale du jour (%). | `humidite_min`. Moins de stations la mesurent que la température. |
| **Code qualité** | Note de Météo-France sur chaque mesure : 1 validée, 0 protégée, 9 non vérifiée. | Les mesures « 9 » sont écartées. |

## 4. Les secours

| Terme | Définition | Dans le projet |
|---|---|---|
| **SDIS** | Service départemental d'incendie et de secours : les pompiers d'un département (SDIS 33 en Gironde). | Le détail des interventions n'est pas en open data (à demander) ; leur nombre par département et par année l'est (jeu « Interventions réalisées par les SIS »). Organisation et décideur précis du SDIS 33 à vérifier. |
| **Chef de centre** | Responsable d'un centre d'incendie et de secours (CIS). | Interlocuteur terrain, pas décideur du budget. À vérifier : qui décide de quoi au SDIS 33. |
| **Intervention** | Sortie des pompiers à la suite d'un appel, quelle que soit sa nature (incendie, secours à personne, accident...). | Une intervention n'est pas un feu : un feu peut en demander plusieurs, et beaucoup d'interventions ne concernent pas un feu. |
| **Feu de végétation (SDIS)** | Intervention des pompiers sur un feu d'herbes, de broussailles, de talus ou de forêt. | Plus large que le « feu de forêt » de la BDIFF : en Gironde, 175 feux de végétation contre 29 feux de forêt BDIFF en 2024. |
| **CIS / caserne** | Centre d'incendie et de secours : la caserne d'où partent les pompiers. | 579 casernes d'OpenStreetMap (`categorie = 'caserne'`). |
| **Moyens** | Deux sens à ne pas mélanger : au sens courant, les pompiers, les véhicules et l'argent ; au sens du cours, le premier maillon de la chaîne moyens, réalisations, résultats, impacts. | Préciser à chaque usage lequel des deux sens est employé. |
| **Concentrer les moyens** | Placer plus de personnel et de matériel là où et quand le risque est le plus fort. | Échelle à fixer : commune, massif ou secteur d'un CIS. |
| **Prépositionnement** | Positionner à l'avance des moyens sur les zones à risque les jours de danger. | Une des options de la question de décision. C'est un levier, contrairement à la prévision météo, qui est du contexte. |
| **Dispositif renforcé** | Surcroît de patrouilles, de guet et de moyens quand le danger monte. | Contenu, déclencheur, coût par jour et durée minimale non publics : à obtenir ou à déclarer comme hypothèse. |
| **Guet** | Surveillance depuis des tours ou des points hauts pour repérer les fumées. | Localisation des tours en Gironde absente de nos jeux de données actuels. |
| **Débroussaillement** | Coupe de la végétation basse et des branches autour des constructions et des accès pour ralentir le feu. | Une des options. Pas de donnée publique sur les contrôles ni sur la conformité : un proxy est nécessaire. |
| **OLD** | Obligations légales de débroussaillement, en règle générale sur 50 m autour des constructions exposées. | Elles incombent aux propriétaires, avec contrôle par les maires : à signaler dans la question de décision. |
| **Point d'eau incendie** | Réserve d'eau utilisable par les pompiers : citerne (`water_tank`), réserve (`fire_water_pond`), point d'aspiration (`suction_point`), poteau incendie (`fire_hydrant`). | 32 456 points d'eau d'OpenStreetMap. |
| **Poteau incendie** | Borne branchée sur le réseau d'eau, surtout en ville et le long des routes. | Exclu des points d'eau de massif. |
| **Point d'eau de massif** | Point d'eau utilisable en forêt : citerne, réserve ou point d'aspiration (tout sauf les poteaux). | `est_point_eau_massif` ; distance dans `km_point_eau_massif`. |
| **DFCI** | Défense des forêts contre l'incendie : pistes, points d'eau et aménagements des massifs. Le carroyage DFCI est la grille de localisation des pompiers. | La liste officielle des points d'eau DFCI n'est pas en open data ; OpenStreetMap la remplace en attendant (proxy à déclarer). |
| **Temps de trajet** | Minutes de route en voiture entre la caserne la plus proche et le centre de la commune, calculées avec OSRM. | `minutes_trajet`. C'est une estimation : ni le traitement de l'alerte ni le départ de la caserne ne sont comptés. |
| **Distance au point d'eau** | Distance à vol d'oiseau (km) entre le centre de la commune et le point d'eau le plus proche. | `km_point_eau` (tous) et `km_point_eau_massif` (hors poteaux). |

## 5. Les données et le pipeline

| Terme | Définition | Dans le projet |
|---|---|---|
| **Pipeline** | Chaîne de traitements qui va des fichiers sources aux tables lues par l'application. | `extract/` (Python) puis `dbt build` (SQL). |
| **Architecture médaillon** | Organisation en trois couches : bronze (brut), silver (nettoyé et relié), gold (prêt à l'emploi). | bronze = `data/raw/`, silver = `staging` + `intermediate`, gold = `marts`. |
| **Staging** | Couche où chaque source est typée, renommée et réduite aux colonnes utiles, sans être croisée avec les autres. | Une vue par source (`stg_*`). |
| **Intermediate** | Couche où les sources sont reliées entre elles. | `int_*` : rattachement aux communes, niveau de danger, moyennes météo, distances. |
| **Mart** | Table finale pensée pour un usage (ici l'app). | `fct_feux`, `fct_jours_departement`, `dim_secours`. |
| **Schéma en étoile** | Modèle avec des tables de faits (les événements, les mesures) entourées de dimensions (le contexte : lieu, date...). | Deux faits (feux, jours × départements) et une dimension (secours). |
| **Grain** | Ce que représente une ligne d'une table. | `fct_feux` : un feu ; `fct_jours_departement` : un département un jour. |
| **id_feu** | Identifiant unique d'un feu : année-département-numéro (ex. 2025-33-15965). | Le numéro BDIFF seul n'est unique que par année et département. |
| **Test dbt** | Requête qui vérifie une règle de qualité ; elle échoue si elle trouve des lignes fautives. | 143 tests, dont « aucun feu perdu entre les couches ». |
| **Rejet** | Feu écarté du pipeline faute de pouvoir le rattacher, gardé avec son motif. | `int_feux_rejets` : vide avec la BDIFF 2016-2025 et le COG 2026. |
| **Jointure / clé de jointure** | Relier deux sources par une colonne commune. | Code commune (COG 2026). Les lignes perdues sont à compter et à déclarer (ici, zéro rejet). |
| **BDIFF** | Base de données sur les incendies de forêt en France : un enregistrement par feu, avec commune, dates, surfaces et cause. | Millésimes 2016-2025 dans nos fichiers. Part des lignes avec surface et cause renseignées à documenter dans chaque fiche KPI. |
| **Glossaire / catalogue / généalogie** | Le glossaire définit les mots ; le catalogue décrit les sources (origine, licence, contenu) ; la généalogie (*data lineage*) décrit le chemin d'une donnée de la source au résultat. | Les trois fichiers de `docs/modele/`. |

## 6. Les indicateurs et la méthode

| Terme | Définition | Dans le projet |
|---|---|---|
| **Indicateur** | Métrique rapportée à une base, une période et une règle de calcul explicites, qui permet de comparer. | Ex. : feux par jour de danger élevé. |
| **KPI** | Indicateur retenu parce que sa valeur conditionne la décision d'un acteur identifié. Il a un propriétaire, une cible et un seuil d'action. | Test : si la valeur double, qui fait quoi différemment ? |
| **KPI de décision** | Sommet de l'arbre : l'indicateur qui dit si l'objectif est atteint. | Surface brûlée par jour de danger élevé. |
| **KPI de pilotage** | Indicateur intermédiaire qui explique une part du KPI de décision et sur lequel un levier agit. | Feux par jour de danger élevé ; part des feux sous 1 ha ; surface moyenne par feu. |
| **Indicateur opérationnel** | Indicateur suivi au quotidien par les équipes, sous un KPI de pilotage. | Taux de cause connue ; points d'eau pour 1 000 ha ; part des parcelles contrôlées. |
| **Indicateur de contexte** | Suivi parce qu'il influence le résultat, mais sans prise du décideur. | Jours de danger élevé (en pointillés dans l'arbre). |
| **Levier** | Ce qui dépend des actions du décideur. | À opposer au contexte : on pilote le levier, on suit le contexte. |
| **Question de décision** | Question fermée : un décideur nommé, des options, un périmètre, un horizon. Elle doit pouvoir recevoir une réponse du type « l'option B, parce que… ». | Doit être stabilisée avant le rendu : le décideur et le périmètre ne changent plus ensuite. |
| **GQM** | *Goal, Question, Metric* : on part de l'objectif, puis des questions, puis des mesures. | Trois questions ; une mesure qui ne répond à aucune question est supprimée. |
| **Chaîne moyens, réalisations, résultats, impacts** | Quatre maillons, du plus contrôlé au plus dépendant de facteurs extérieurs. | Sert à classer chaque indicateur (partie B). |
| **Amont / aval** | Un indicateur amont annonce un résultat ; un indicateur aval le constate. | Surface brûlée : aval. Contrôles de débroussaillement : amont. |
| **RACER** | Grille de jugement d'un indicateur : pertinent, accepté, crédible, facile à produire, robuste. | On note le critère le plus fragile de chaque indicateur. |
| **SMART** | Grille de formulation d'une cible : spécifique, mesurable, attribuable, réaliste, datée. | Pour la cible, traitée en décembre. |
| **Proxy** | Indicateur approché, retenu faute de pouvoir mesurer l'indicateur souhaité. | À déclarer avec la raison et le biais attendu (ex. points d'eau OSM à la place de la liste DFCI). |
| **Normalisation** | Rapporter une valeur à une base (jours de danger, surface boisée) pour comparer. | Évite de piloter à la météo. |
| **Lissage** | Moyenne glissante sur 3 ou 5 ans pour atténuer les écarts d'une année à l'autre. | Une seule année ne prouve rien. |
| **Moyenne / médiane** | La moyenne décrit le total, la médiane l'année ordinaire. | À donner toutes les deux, avec la part de l'année dominante. |
| **Test de sensibilité** | Recalculer le KPI avec un autre choix raisonnable pour voir si la conclusion change. | Autre seuil de danger, autre base de normalisation ou autre période. |
| **Fiche KPI** | Contrat en 13 champs qui fixe une seule façon de calculer un KPI. | Trois fiches pour la partie D. |
| **Cible** | Valeur visée, chiffrée et datée. | Traitée en décembre. |
| **Seuil d'action** | Valeur qui déclenche une action décidée à l'avance. | Traité en décembre. Ne pas confondre avec le seuil de danger. |
| **Loi de Goodhart** | Une mesure qui devient une cible cesse d'être une bonne mesure. | Risque : sous-déclaration des petits feux. |
| **Petits effectifs** | Les taux varient fortement par hasard quand les nombres sont faibles. | Raison de rester au département ou au massif. |
| **Paradoxe de Simpson** | Un taux peut s'améliorer dans chaque sous-groupe et se dégrader au total si la répartition change. | À vérifier à la maille inférieure avant de conclure. |
| **Rappel / fausses alertes** | Part des feux réels détectés, et alertes sans feu. | Pertinent si le dossier évalue la détection. |

## Points de vigilance à garder en tête

1. **Historique du danger court.** La Météo des forêts ne couvre que 2024-2026, alors que la BDIFF couvre 2016-2025. Un KPI « par jour de danger élevé » ne se calcule donc que sur environ deux saisons complètes (2024 et 2025). À déclarer comme limite, avec une base de repli pour le test de sensibilité (surface forestière, par exemple). L'IFM de Copernicus, disponible dès 2016, sert de repli pour comparer les feux « à météo égale ».
2. **Seuil de danger.** Avec les niveaux 1 à 4 de la Météo des forêts, le test de sensibilité se limite à « niveau 3 ou plus » contre « niveau 4 ». L'IFM numérique de Copernicus permet un seuil plus fin (KPI P1) et couvre toutes les années de la BDIFF ; les premiers résultats ne portent que sur 2016-2019 (voir [kpi.md](kpi/kpi.md)).
3. **Points d'eau.** Ils viennent d'OpenStreetMap et non de la liste DFCI officielle : proxy à déclarer, avec le biais de complétude.
4. **Définitions opérationnelles** (feu fixé, circonscrit, maîtrisé) et informations internes au SDIS 33 (seuil actuel, dispositif renforcé) : à sourcer ou à déclarer comme hypothèses.