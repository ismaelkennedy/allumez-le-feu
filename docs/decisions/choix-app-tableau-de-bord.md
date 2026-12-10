# Choix de l'app : carte et tableau de bord décisionnel

> **Décision** : une app **Streamlit** à deux vues, une **carte** des feux de Nouvelle-Aquitaine jour par jour et un **tableau de bord décisionnel** construit d'après les fiches KPI (`KPI_fiches.docx`).
> Le tableau de bord montre d'abord ce que vaut le **seuil actuel de la Météo des forêts** (départs de feu et surfaces par niveau), puis aide à le **redéfinir** à partir de la température et de l'humidité.
> Les indicateurs sans donnée publique (délai d'intervention, couverture en eau DFCI) sont remplacés par des **proxys déclarés**, en attendant les données du SDIS et de la DFCI.
> **C'est un prototype** : l'app lit les tables finales (marts) du pipeline décrit dans `choix-techno.md` (Python → DuckDB → dbt).

| | |
|---|---|
| Date | 2026-11-20 |
| Rédigé par | Hoa Cong |
| Statut | Proposé, à valider par le groupe |

---

## 1. En une phrase

**Les scripts de `extract/` téléchargent et chargent les sources dans la base (schéma `raw`), dbt construit le reste, `main/donnees.py` lit ses marts, la carte montre où et quand, le tableau de bord dit quoi décider.**

```
extract/*.py  ──►  data/raw/ (hors Git)  ──►  charger_raw.py, dbt build  ──►  data/warehouse/feux.duckdb (raw ─► marts)
                       │                                                              │
                       └─ contours et images des feux ──►  main/donnees.py  ──►  main/app.py (carte)
                                                main/geo/ (suivi)  ──┘     └►  main/tableau_de_bord.py (KPI)
```

## 2. Périmètre

| Décision | Pourquoi |
|---|---|
| Tableau de bord sur la **Gironde par défaut**, avec la **Nouvelle-Aquitaine** et ses 12 départements au choix | La commande vient du SDIS 33 ; la région sert à comparer, la Gironde seule ne le permet pas |
| **Une année à la fois**, la plus récente par défaut, parmi celles de la BDIFF chargées (depuis 2016) ; la carte montre la plus récente | Le seuil se lit sur un été ; changer d'année permet de comparer. La Météo des forêts n'existe que depuis juin 2024 |
| Données de **Nouvelle-Aquitaine seulement** dans le tableau de bord | Le décideur agit sur sa région ; le reste de la France sert au benchmark, pas au pilotage |

## 3. Carte

| Décision | Pourquoi |
|---|---|
| Chaque feu est placé **au centre de la surface brûlée** quand on a son contour, sinon **au centre de sa commune** | La BDIFF ne donne pas de coordonnées, seulement le code INSEE |
| **Taille** : les feux de **1 ha ou plus** sont à **taille réelle** (un rond de la surface brûlée, ou le contour satellite : le nôtre tracé sur Sentinel-2 s'il est fiable, sinon celui d'EFFIS, voir `extract/calculer_contours_feux.py` et `extract/extract_effis.py`), avec un minimum de 3 pixels quand on dézoome ; la carte s'ouvre **sur la Gironde**, au contour épaissi, et les autres départements (feux compris) sont estompés par un voile clair ; la région reste accessible en dézoomant ; les **plus petits** sont un point fixe de 3 pixels ; **couleur** = jour du mois, de l'orange clair au rouge sombre | Montrer l'emprise réelle du feu sur le terrain : un rond agrandi (2,5 pixels par racine d'hectare) faisait 1 300 fois la surface brûlée pour un feu de 67 ha. En contrepartie, l'ampleur ne se lit plus en vue régionale, il faut zoomer. Les petits feux, 78 % des départs, restent visibles sans envahir la carte. 1 ha est le seuil déjà utilisé dans le tableau de bord |
| **Curseurs mois et jour** : les feux s'ajoutent jour après jour, ceux du jour choisi sont pleins, les précédents estompés | La BDIFF ne donne pas l'évolution de chaque feu (ni contour, ni durée) : on montre l'évolution des départs |
| **Vent en option** (bouton « Vent ») : une flèche par station Météo-France, dans le sens du vent le plus fort du jour (`DXY`, `FXY`), sa taille selon la vitesse ; elle change avec le curseur des jours | Le vent pousse le feu : on voit vers où un départ du jour pouvait s'étendre. Les mesures sont déjà dans les fichiers quotidiens téléchargés, pas de nouvelle source |
| **Zones par département** : température maximale ou humidité minimale du jour, « Aucune » par défaut | Lire la météo du jour par territoire ; une seule teinte bleue, avec la valeur écrite sur chaque département |
| **Casernes** et **points d'eau des massifs** (citernes, réserves, points d'aspiration), éteints au départ (la carte s'ouvre sur les feux seuls) | Voir où sont les moyens par rapport aux feux. Les 30 000 poteaux incendie des bourgs sont exclus de la carte : illisibles à cette échelle |
| **Infobulle** d'un feu : commune, date, surface, temps de trajet depuis la caserne la plus proche | En texte simple : les retours à la ligne passent et aucun nom venu d'un fichier n'est lu comme du HTML |
| Couleurs : **rouge réservé aux feux**, vert pin pour l'interface, bleu pour les zones | La couleur est le canal qui ressort le plus vite (cours de dataviz) : on la garde pour l'information clé |
| Thème clair ou sombre suivi par l'app ; **fond de carte satellite Sentinel-2 de 2025** (mosaïque sans nuages d'EOX), voile sombre hors de la Gironde, contours blancs ; bouton **« Après le feu »** : l'image Sentinel-2 prise après chaque feu de Gironde de 1 ha ou plus, posée à sa place | Une vue satellite récente plutôt qu'un plan. Les photos aériennes de l'IGN (20 cm) datent de 2024 en Gironde ; les images SPOT 2025 de l'IGN ont une licence à vérifier. La mosaïque d'EOX mêle des images de toute l'année : un feu de l'été n'y apparaît pas toujours (celui de Saint-Vallier, 201 ha en août 2025, n'y est pas). L'image prise après le feu le montre. Licence d'EOX : CC BY-NC-SA, usage non commercial |

## 4. Tableau de bord décisionnel

Depuis le 10 décembre 2026, le tableau de bord est **façon Power BI** : des filtres en haut (territoire, année), **nos 5 KPI en tuiles** (le KPI de décision et les 4 KPI de pilotage de l'arbre de `KPI.pdf`, archivé dans `docs/kpi/archives/`), chacune avec sa valeur, sa question, un **badge de confiance** et sa raison au survol ; une rangée d'indicateurs opérationnels et de contexte ; puis une grille de graphiques où **un clic sur une barre filtre les autres**. La lecture critique (« Ce que ces chiffres permettent de dire, et ce qu'ils ne permettent pas de dire ») et les limites sont repliées en bas. Détail des choix et des corrections : `ameliorations-app.md`.

**Reste à aligner** : la liste de KPI retenue le 9 décembre 2026 est `docs/kpi/kpi.md` (PR #14). Le tableau de bord suit encore l'arbre de `KPI.pdf` ; l'écart, KPI par KPI, est dans `ameliorations-app.md`, section 8.

| Décision | Pourquoi |
|---|---|
| **KPI de décision (Q3, fiche 1) : surface brûlée rapportée à la météo**, en ha par jour de danger élevé ou très élevé (niveau 3 ou 4 de la Météo des forêts, prévu la veille), de juin à septembre, écrit avec sa division (« 29,8 ha (119 ha ÷ 4 jours) ») | Ce que demande l'arbre. Le dénominateur est très petit (1 jour en 2024, 4 en 2025 en Gironde) : il est écrit dans la valeur, et le ratio est marqué fragile sous 10 jours ou sous 30 départs dans l'année. Sur la région, on compte des jours-départements |
| **Contexte du KPI de décision** (nombre de départs de feu, départs par jour de danger élevé), dans la rangée des indicateurs opérationnels, sous les KPI | Les deux indicateurs en pointillés de l'arbre : ils ne se pilotent pas, mais expliquent le KPI de décision |
| **Les 5 KPI en tuiles** : valeur, détail du calcul, question (Q1 à Q3, mot pour mot d'après `KPI.pdf`), badge de confiance (solide, fragile, proxy, non mesuré) avec sa raison au survol, et une courbe de la valeur année par année quand la base en a au moins trois ; les indicateurs opérationnels en dessous ; l'équation approchée (surface ≈ départs × taux d'échappement × surface moyenne d'un feu de plus de 10 ha) dans la lecture critique | Lecture critique sans texte : le niveau de confiance se voit d'un coup d'œil, et il est calculé (effectifs, mesure de remplacement, donnée absente) |
| **Taux d'échappement (fiche 2)**, au seuil de 1 ha (celui de `kpi.md`), publié avec le nombre de feux de 1 ha ou plus ; en dessous, les feux maîtrisés à moins de 1 ha et les grands feux de plus de 100 ha | Avec la BDIFF, « taux de feux maîtrisés (< 1 ha) » et « part des feux éteints à moins de 1 ha » donnent le même chiffre : on n'a que la surface finale. Une seule ligne pour les deux |
| **Délai d'intervention non mesuré** (« — ») ; alerte → départ : données du SDIS ; départ → arrivée : temps de trajet par la route depuis la caserne la plus proche (OSRM) | L'heure d'alerte est dans la BDIFF, mais les heures de départ et d'arrivée sont chez le SDIS, pas en open data. Afficher le trajet comme délai ferait croire à un délai complet |
| **Couverture en eau des massifs (fiche 3) → part des départs de feu à moins de 2 km d'un point d'eau de massif** (citerne, bassin, point d'aspiration ; OpenStreetMap, plus les points publiés par les SDIS 16, 24, 64 et 86 sur PIGMA) ; en dessous, la distance médiane au plus proche | La fiche 3 demande la part de la forêt couverte, avec la BD Forêt et les points d'eau DFCI, pas encore accessibles. Les points des SDIS sont sur la carte et dans le calcul. Le SDIS 33 ne publie pas les siens |
| **Feux touchant les habitations** : colonne BDIFF « Décès ou bâtiments touchés », avec bâtiments détruits, endommagés et décès ; liste des feux dans un volet ; « Non mesuré » quand la case est vide pour tous les feux (2016, 2018 à 2021), au lieu de 0 | Le critère de la fiche (« à moins de 200 m d'une maison ») demande les contours des feux, qu'on n'a pas. Une case vide n'est pas un « non » |
| **Problématique en tête** du tableau de bord : massifs de pins de Gironde, niveau de danger, intervention et prévention pour arrêter le feu avant 1 ha | Le tableau de bord doit répondre à la question posée ; les analyses complémentaires (massifs, prévention, végétation, niveau de danger) y répondent, l'arbre suit les indicateurs |
| **Partout hors de l'arbre, on compte les feux « de 1 ha ou plus »** | 1 ha est l'objectif de la problématique ; le seuil de 10 ha ne repose que sur 3 feux en Gironde en 2025. Compter « plus de 1 ha » d'un côté et « moins de 1 ha » de l'autre oubliait les feux de 1 ha pile |
| **Tableau des communes où créer des points d'eau** : départs de feu à 2 km ou plus d'un point d'eau de massif, les feux les plus étendus d'abord | Traduire l'option « création de points d'eau » en liste d'actions |
| **Massifs → intercommunalités** : par intercommunalité, départs, feux de 1 ha ou plus et leur part, feux de plus de 10 ha, surface, couverture en eau, trajet | La liste des massifs DFCI n'est pas ouverte ; l'intercommunalité (geo.api.gouv.fr) regroupe des communes voisines et correspond au décideur de la partie I de `KPI.txt` |
| **Prévention** : départs par mois, par tranche horaire et par cause (`Nature`), part le week-end | Pas de donnée ouverte de fréquentation ; le moment et la cause des départs guident patrouilles, fermeture des massifs et sensibilisation |
| **Végétation brûlée** depuis la BDIFF (forêt, agricole, espaces naturels) | Le type d'arbres touchés n'est pas renseigné dans la BDIFF (colonne `Type de peuplement` vide en Gironde) |
| **Section « Niveau de danger »** : part des départs qui atteignent 1 ha à chaque niveau de la Météo des forêts prévu la veille, feux de plus de 10 ha et de plus de 100 ha par niveau, puis départs de feu et hectares brûlés par jour | La commande demande à partir de quel niveau de l'indice déclencher : on montre d'abord ce que vaut le seuil actuel. En 2025 en Nouvelle-Aquitaine : 0,12 départ par jour au niveau 1, 0,61 au niveau 2, 0,72 au niveau 3 ; 0,14, 1,65 et 7,19 ha brûlés par jour |
| **Section « Redéfinir le seuil »** : départs de feu et hectares brûlés par jour, selon la température maximale et l'humidité minimale du jour | C'est la matière pour fixer le nouveau seuil de renforcement (option « prévisions ») |
| **Titres qui portent le message**, calculés à partir des données (« À 20 min ou plus de la caserne, 43 % des feux dépassent 1 ha… ») | Principe de Minto (cours de dataviz). Calculés, pour ne jamais affirmer ce que les données d'un département ne montrent pas |
| **Garde-fous** : alerte sous 30 feux ; un message qui compare des tranches de moins de 30 feux est marqué « à confirmer », et la barre d'une tranche de moins de 30 feux est estompée ; cases de la grille météo et niveaux de la Météo des forêts masqués sous 10 jours ; taux d'échappement « fragile » sous 10 feux de 1 ha ou plus, avec la fourchette « un feu de plus ou de moins » | Petits effectifs : un pourcentage ou un taux sur trop peu de cas est trompeur |

## 5. Données et code

| Décision | Pourquoi |
|---|---|
| **Un script par source** dans `extract/`, avec un module commun (téléchargement avec nouvel essai, journal de chargement) ; les calculs par jour, par commune et par feu sont faits par dbt, l'app ne fait qu'afficher | Chacun retélécharge les données chez lui ; voir `README.md` et `SOURCES.md` |
| **`data/` hors Git** ; seuls les contours de la région et des départements sont suivis dans `main/geo/` | On ne pousse pas de données (voir `choix-techno.md`) |
| **La BDIFF s'exporte par `extract/extract_bdiff.py`**, qui reproduit le formulaire du site ; à la main si le site change (`docs/procedures/bdiff.md`) | Le site passe par un formulaire, sans lien direct |
| **BD Forêt V2 de l'IGN retirée** : plus de couche végétation sur la carte, ni de bouton « Communes de pins » | Données trop anciennes : en Gironde, ses photos aériennes datent de 2009, avant les feux de 2022 et les coupes qui ont suivi. Le Masque Forêt de l'IGN (2021-2023) est récent mais ne donne pas l'essence ; la BD Forêt V3, qui la donnera, n'est encore qu'un jeu de test |
| Le **thème** est dans `main/.streamlit/config.toml`, à côté de l'app | Il s'applique quel que soit le dossier depuis lequel on lance `streamlit run` |
| **Présentation façon Power BI** (depuis le 10 décembre 2026) : police Segoe UI, fond gris clair sous des tuiles blanches (tuiles sombres en thème sombre), accent vert pin, barres d'une seule teinte orange, celle des feux de la carte. Titre de la commande (« Saison feux 2027 ») et une ligne de contexte (pour qui, rendu, statut), sans bandeau ni cartouche ; onglets dans l'ordre Tableau de bord, Carte, Méthode et données, Sources et mentions (sources, licences et mentions à reproduire, au même endroit) ; pas de bouton Deploy | La direction lit d'abord la synthèse. Le nom du projet, « Allumez le feu », passe dans l'équipe |

## 6. Limites connues

- **Deux saisons de Météo des forêts** (2024 et 2025) : le seuil actuel et le nouveau doivent être confirmés sur plusieurs étés.
- **Lieu du feu approché** par le centre de la commune, sauf pour les feux dont on a le contour ; la météo est la moyenne d'un panel fixe de stations du département.
- **Surfaces surtout estimées** dans la BDIFF : un feu de 0,9 ou 1,1 ha peut changer de côté du seuil de 1 ha.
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
| Nouveau seuil de renforcement | Le fixer à partir de la grille température × humidité, et le comparer au seuil actuel, affiché juste au-dessus dans la même section |
| Le seuil actuel est-il vraiment obsolète ? | En 2025, les niveaux de la Météo des forêts séparent bien les jours à risque (voir section 4). À confirmer avec le SDIS et sur plusieurs années avant de l'écarter |
