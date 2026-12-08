# Choix de l'app : carte et tableau de bord décisionnel

> **Décision** : une app **Streamlit** à deux vues, une **carte** des feux de Nouvelle-Aquitaine jour par jour et un **tableau de bord décisionnel** construit d'après les fiches KPI (`KPI_fiches.docx`).
> Le tableau de bord montre d'abord ce que vaut le **seuil actuel de la Météo des forêts** (départs de feu et surfaces par niveau), puis aide à le **redéfinir** à partir de la température et de l'humidité.
> Les indicateurs sans donnée publique (délai d'intervention, couverture en eau DFCI) sont remplacés par des **proxys déclarés**, en attendant les données du SDIS et de la DFCI.
> **C'est un prototype** : l'app lit pour l'instant les fichiers téléchargés directement avec pandas, pour prévisualiser et analyser. À terme, elle lira les tables finales du pipeline décrit dans `choix-techno.md` (Python → DuckDB → dbt).

| | |
|---|---|
| Date | 2026-11-20 |
| Rédigé par | Hoa Cong |
| Statut | Proposé, à valider par le groupe |

---

## 1. En une phrase

**Les scripts de `sources/` téléchargent, `main/donnees.py` charge, la carte montre où et quand, le tableau de bord dit quoi décider.**

```
sources/*.py  ──►  data/ (hors Git)  ──►  main/donnees.py  ──►  main/app.py (carte)
                   main/geo/ (suivi)                        └►  main/tableau_de_bord.py (KPI)
```

## 2. Périmètre

| Décision | Pourquoi |
|---|---|
| Tableau de bord sur la **Gironde par défaut**, avec la **Nouvelle-Aquitaine** et ses 12 départements au choix | La commande vient du SDIS 33 ; la région sert à comparer, la Gironde seule ne le permet pas |
| **Année 2025** uniquement pour l'instant | C'est la seule année de l'export BDIFF ouvert. Il faut exporter les autres années pour comparer et caler un seuil sur plusieurs étés |
| Données de **Nouvelle-Aquitaine seulement** dans le tableau de bord | Le décideur agit sur sa région ; le reste de la France sert au benchmark, pas au pilotage |

## 3. Carte

| Décision | Pourquoi |
|---|---|
| Chaque feu est placé **au centre de sa commune** | La BDIFF ne donne pas de coordonnées, seulement le code INSEE |
| **Taille** : les feux de **1 ha ou plus** sont à **taille réelle** (un rond de la surface brûlée, ou le contour satellite : le nôtre tracé sur Sentinel-2 s'il est fiable, sinon celui d'EFFIS, voir `sources/calculer_contours_feux.py` et `sources/telecharger_effis.py`), avec un minimum de 3 pixels quand on dézoome ; la carte s'ouvre **sur la Gironde**, au contour épaissi, et les autres départements (feux compris) sont estompés par un voile clair ; la région reste accessible en dézoomant ; les **plus petits** sont un point fixe de 3 pixels ; **couleur** = jour du mois, de l'orange clair au rouge sombre | Montrer l'emprise réelle du feu sur le terrain : un rond agrandi (2,5 pixels par racine d'hectare) faisait 1 300 fois la surface brûlée pour un feu de 67 ha. En contrepartie, l'ampleur ne se lit plus en vue régionale, il faut zoomer. Les petits feux, 78 % des départs, restent visibles sans envahir la carte. 1 ha est le seuil déjà utilisé dans le tableau de bord |
| **Curseurs mois et jour** : les feux s'ajoutent jour après jour, ceux du jour choisi sont pleins, les précédents estompés | La BDIFF ne donne pas l'évolution de chaque feu (ni contour, ni durée) : on montre l'évolution des départs |
| **Flèches de vent retirées** | Trop grosses, et la direction du vent n'apportait pas d'information utile à la décision |
| **Zones par département** : température maximale ou humidité minimale du jour, « Aucune » par défaut | Lire la météo du jour par territoire ; une seule teinte bleue, avec la valeur écrite sur chaque département |
| **Casernes** et **points d'eau des massifs** (citernes, réserves, points d'aspiration), éteints au départ (la carte s'ouvre sur les feux seuls) | Voir où sont les moyens par rapport aux feux. Les 30 000 poteaux incendie des bourgs sont exclus de la carte : illisibles à cette échelle |
| **Infobulle** d'un feu : commune, date, surface, temps de trajet depuis la caserne la plus proche | En texte simple : les retours à la ligne passent et aucun nom venu d'un fichier n'est lu comme du HTML |
| Couleurs : **rouge réservé aux feux**, vert pin pour l'interface, bleu pour les zones | La couleur est le canal qui ressort le plus vite (cours de dataviz) : on la garde pour l'information clé |
| **Thème clair ou sombre** suivi par l'app, **carte toujours claire** | L'app suit le réglage du système. La carte reste sur fond clair : les feux y sont plus lisibles |

## 4. Tableau de bord décisionnel

Organisé selon nos KPIs de : un KPI de décision, des KPIs de pilotage (Q1, Q2), puis l'impact et le seuil.

| Décision | Pourquoi |
|---|---|
| **KPI de décision (fiche 1) présenté brut** : surface brûlée, part due aux feux de plus de 10 ha, plus grand feu | La fiche 1 rapporte la surface aux jours de danger élevé de la Météo des forêts, dont le seuil est à redéfinir |
| **Problématique en tête** du tableau de bord : massifs de pins de Gironde, niveau de danger, intervention et prévention pour arrêter le feu avant 1 ha | Le tableau de bord doit répondre à la question posée, pas seulement suivre les fiches |
| **Q1, d'abord la part des feux éteints à moins de 1 ha**, puis le taux d'échappement (fiche 2, plus de 10 ha) publié avec le nombre de feux ; partout ailleurs on compte les feux « de 1 ha ou plus » | 1 ha est l'objectif de la problématique ; le seuil de 10 ha ne repose que sur 3 feux en Gironde en 2025. Compter « plus de 1 ha » d'un côté et « moins de 1 ha » de l'autre oubliait les feux de 1 ha pile |
| **Q1, délai d'intervention → temps de trajet par la route** depuis la caserne la plus proche (OSRM) | Les heures d'alerte, de départ et d'arrivée sont chez le SDIS, pas en open data. Proxy déclaré, sans le temps d'alerte ni de départ |
| **Q2, couverture en eau (fiche 3) → part des départs de feu à moins de 2 km d'un point d'eau** (OpenStreetMap, plus les points d'eau publiés par les SDIS 16, 24 et 86 sur PIGMA), avec et sans les poteaux incendie | La fiche 3 demande la part de la forêt couverte, avec la BD Forêt et les points d'eau DFCI de PIGMA, pas encore accessibles. Les points des SDIS servent au calcul seulement, pas à la carte : un point déjà dans OpenStreetMap ne change pas la distance au plus proche. Le SDIS 33 ne publie pas les siens |
| **Tableau des communes où créer des points d'eau** : départs de feu à 2 km ou plus d'un point d'eau de massif, les feux les plus étendus d'abord | Traduire l'option « création de points d'eau » en liste d'actions |
| **Massifs → intercommunalités** : par intercommunalité, départs, feux de 1 ha ou plus et leur part, feux de plus de 10 ha, surface, couverture en eau, trajet ; la surface brûlée du KPI de décision est aussi donnée par intercommunalité | La liste des massifs DFCI n'est pas ouverte ; l'intercommunalité (geo.api.gouv.fr) regroupe des communes voisines et correspond au décideur de la partie I de `KPI.txt` |
| **Prévention** : départs par mois, par tranche horaire et par cause (`Nature`), part le week-end | Pas de donnée ouverte de fréquentation ; le moment et la cause des départs guident patrouilles, fermeture des massifs et sensibilisation |
| **Dégâts aux habitations** depuis la BDIFF (bâtiments détruits, décès) | Le critère de la fiche (« à moins de 200 m d'une maison ») demande les contours des feux, qu'on n'a pas |
| **Végétation brûlée** depuis la BDIFF (forêt, agricole, espaces naturels) | Le type d'arbres touchés n'est pas renseigné dans la BDIFF (colonne `Type de peuplement` vide en Gironde) |
| **Section « Niveau de danger »** : part des départs qui atteignent 1 ha à chaque niveau de la Météo des forêts prévu la veille, feux de plus de 10 ha et de plus de 100 ha par niveau, puis départs de feu et hectares brûlés par jour | La commande demande à partir de quel niveau de l'indice déclencher : on montre d'abord ce que vaut le seuil actuel. En 2025 en Nouvelle-Aquitaine : 0,12 départ par jour au niveau 1, 0,60 au niveau 2, 0,72 au niveau 3 ; 0,14, 1,65 et 7,19 ha brûlés par jour |
| **Section « Redéfinir le seuil »** : départs de feu et hectares brûlés par jour, selon la température maximale et l'humidité minimale du jour | C'est la matière pour fixer le nouveau seuil de renforcement (option « prévisions ») |
| **Titres qui portent le message**, calculés à partir des données (« À 20 min ou plus de la caserne, 43 % des feux dépassent 1 ha… ») | Principe de Minto (cours de dataviz). Calculés, pour ne jamais affirmer ce que les données d'un département ne montrent pas |
| **Garde-fous** : alerte sous 30 feux ; un message qui compare des tranches de moins de 30 feux est marqué « à confirmer », sans barre rouge ; cases de la grille météo et niveaux de la Météo des forêts masqués sous 10 jours | Petits effectifs : un pourcentage ou un taux sur trop peu de cas est trompeur |

## 5. Données et code

| Décision | Pourquoi |
|---|---|
| **Un script par source** dans `sources/`, avec un module commun (téléchargement avec nouvel essai si le serveur est surchargé) | Chacun retélécharge les données chez lui ; voir `sources/README.md` et `SOURCES.md` |
| **`data/` hors Git** ; seuls les petits fichiers géographiques de référence (contours, centres des communes) sont suivis dans `main/geo/` | On ne pousse pas de données (voir `choix-techno.md`) |
| **La BDIFF s'exporte à la main** dans `data/Incendies.csv` | Le site passe par un formulaire, sans lien direct. Les 2 lignes de métadonnées en tête sont sautées à la lecture |
| **BD Forêt V2 de l'IGN retirée** : plus de couche végétation sur la carte, ni de bouton « Communes de pins » | Données trop anciennes : en Gironde, ses photos aériennes datent de 2009, avant les feux de 2022 et les coupes qui ont suivi. Le Masque Forêt de l'IGN (2021-2023) est récent mais ne donne pas l'essence ; la BD Forêt V3, qui la donnera, n'est encore qu'un jeu de test |
| Le **thème** est dans `main/.streamlit/config.toml`, à côté de l'app | Il s'applique quel que soit le dossier depuis lequel on lance `streamlit run` |
| **Présentation sobre** : titre de la commande (« Saison feux 2027 ») avec un cartouche (commanditaire, rendu, données, statut), fond blanc, une seule police, onglets dans l'ordre Tableau de bord, Carte, Méthode et données, Sources et mentions (sources, licences et mentions à reproduire, au même endroit) ; pas de bouton Deploy | La direction lit d'abord la synthèse. Le nom du projet, « Allumez le feu », passe dans l'équipe |

## 6. Limites connues

- **Une seule année** : le nouveau seuil et les comparaisons doivent être confirmés sur plusieurs étés.
- **Lieu du feu approché** par le centre de la commune ; la météo est la moyenne des stations du département.
- **Surfaces surtout estimées** dans la BDIFF : un feu de 9 ou 11 ha peut changer de côté du seuil de 10 ha.
- **OpenStreetMap est incomplet** en forêt ; un point d'eau peut être à sec en été.
- **Temps de trajet** calculé en voiture : un camion roule moins vite sur les pistes forestières.
- **Pas de carte récente des pins** : le tableau de bord ne sépare pas les forêts de pins des autres.
- **Corrélation n'est pas causalité** : un lien entre distance à la caserne et taille du feu ne prouve pas l'effet d'une option.

## 7. À faire ou à décider

| Sujet | Action |
|---|---|
| Données du SDIS (heures d'alerte, de départ, d'arrivée ; moyens engagés) | Les demander, pour remplacer le temps de trajet par le vrai délai d'intervention |
| Points d'eau DFCI et contour de la forêt | Vérifier l'accès aux points d'eau sur PIGMA et prendre le Masque Forêt de l'IGN (2021-2023), pour calculer la couverture en eau de la forêt (fiche 3) |
| Essences (pins) | Reprendre la BD Forêt V3 de l'IGN quand elle couvrira la Gironde, pour séparer les forêts de pins des autres |
| Liste des massifs DFCI de la Gironde | La demander au SDIS ou à la DFCI, pour remplacer les intercommunalités dans la section « Massifs » |
| Autres années de la BDIFF | Les exporter, pour caler le seuil et suivre les KPIs dans le temps |
| Passage au pipeline (`choix-techno.md`) | Aujourd'hui, les scripts écrivent dans `data/<source>/` et l'app lit les fichiers avec pandas (prototype). Ensuite : scripts → `data/raw/`, transformations et tests dans dbt + DuckDB, et `main/donnees.py` lit les tables finales (marts) au lieu des fichiers. La carte et le tableau de bord ne changent pas : seul `donnees.py` change de source |
| Nouveau seuil de renforcement | Le fixer à partir de la grille température × humidité, et le comparer au seuil actuel, affiché juste au-dessus dans la même section |
| Le seuil actuel est-il vraiment obsolète ? | En 2025, les niveaux de la Météo des forêts séparent bien les jours à risque (voir section 4). À confirmer avec le SDIS et sur plusieurs années avant de l'écarter |
