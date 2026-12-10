# **Feux de forêt en Gironde : où, quand et à quel niveau de danger un départ de feu risque-t-il de devenir géant ?**

Projet de données sur 1 380 départs de feu en Gironde (2016-2025). Il s'adresse au directeur du SDIS 33 et à la
préfecture, qui décident des renforts, du placement des moyens et des patrouilles. Le projet va des sources
publiques jusqu'à des recommandations chiffrées en temps et en euros.

## La problématique

> **Dans les forêts de pins de Gironde, très fréquentées l'été, dans quels massifs et à quel niveau de danger un
> départ de feu risque-t-il le plus de devenir géant, et comment le SDIS 33 peut-il adapter son intervention et sa
> prévention pour l'arrêter avant 1 hectare ?**


## L'équipe

| Membre | Rôle |
|---|---|
| Kennedy | Chef de projet |
| Isayah | Gestionnaire de la BD |
| Melissa | Data engineer |
| Rim | Data quality |
| Hoa | Data analyst |

## Ce qu'on a trouvé

Les lettres viennent de la méthode des KPI : **D** = KPI de **décision**, le chiffre qu'on veut faire baisser ;
**P** = KPI de **pilotage**, qui disent quand, où et à quelle heure agir ; **T** = **test** d'une idée, ici
rejetée.

| KPI | Résultat (Gironde) | Ce qu'on en fait |
|---|---|---|
| **D** · Taux d'échappement | **21,6 %** des feux atteignent 1 ha, et font 99,5 % de la surface brûlée | Le chiffre à faire baisser |
| **P1** · Quand : seuil d'IFM | Au-dessus d'un IFM de **21,3** : 2,5 fois plus de départs ; ~39 jours par an qui regroupent 53 % des feux échappés | Renforcer ces jours-là |
| **P2** · Où : distance aux secours | 25,7 % d'échappement à 15 min ou plus d'une caserne, contre 18,8 % sous 10 min ; **39 communes** | Avancer des moyens près d'elles |
| **P3** · À quelle heure | Juin à septembre, 12 h-20 h : 45 % des départs, **52 %** des feux échappés | Patrouiller sur ce créneau |
| **T** · Points d'eau | Pas moins d'échappement près d'un point d'eau | Ne pas en créer sur ce seul critère |

**D** = KPI de **décision**
**P** = KPI de **pilotage**
**T** = **test** d'une idée


## Ce qu'on recommande

Un hectare brûlé coûte au moins **2 661 à 4 661 €** d'argent public, et les feux coûtent **8,5 à 14,8 M€ par an**
en Gironde.

| Recommandation | Coût par an | Se rembourse dès |
|---|---|---|
| **R3** · Patrouilles de juin à septembre, 12 h-20 h | 34 à 41 k€ | 7 à 15 ha évités |
| **R1** · Colonne de renfort quand l'IFM dépasse 21,3 | 177 à 272 k€ | 38 à 102 ha évités |
| **R2** · Groupe près des 39 communes isolées, fusionné avec R1 | inclus dans R1 | — |
| **R4** · Pas de nouveau point d'eau sur le seul critère de distance | 0 € | — |

**Ensemble : 0,21 à 0,31 M€ par an, environ 2 % du coût des feux.** Il se rembourse dès 45 à 118 ha évités par an.

**Ouverture, après le feu** : un hectare brûlé garde jusqu'à ~5 100 € de bois s'il est récolté vite, et peut porter
~5 600 € de certificats carbone, plus que le coût de sa replantation.

Chaque chiffre est relié à sa source (BDIFF, Copernicus, Cour des comptes, Sénat...) et à son calcul : rien n'est
donné sans explication.

## Où trouver quoi

| Je veux... | Document |
|---|---|
| Comprendre les KPI et les recommandations | [docs/kpi/kpi.md](docs/kpi/kpi.md) |
| Refaire chaque calcul pas à pas, avec ses sources | [docs/kpi/methode_calculs.md](docs/kpi/methode_calculs.md) |
| Voir les calculs et les graphiques | [notebooks/analyse_kpi.ipynb](notebooks/analyse_kpi.ipynb) |
| Lire l'ouverture « après le feu » | [docs/kpi/ouverture_apres_feu.md](docs/kpi/ouverture_apres_feu.md) |
| Connaître les sources et leurs licences | [SOURCES.md](SOURCES.md) |
| Comprendre le modèle de données | [docs/modele/](docs/modele/) : catalogue, glossaire, généalogie, diagramme UML |
| Savoir pourquoi ces outils | [docs/decisions/choix-techno.md](docs/decisions/choix-techno.md) |
| Préparer la présentation orale | [docs/presentation/guide_presentation.md](docs/presentation/guide_presentation.md) |

**Limites principales** :
- l'IFM n'est chargé que pour 2016-2019 ;
- chaque feu est placé au centre de sa commune ;
- les résultats sont des corrélations, pas des preuves de cause ;
- la BDIFF 2024 est incomplète (chaque KPI est vérifié sans 2024) ;
- le mégafeu de juillet 2026 n'est pas dans les données.

## Lancer le pipeline

Prérequis : Python 3.11 à 3.13.

```bash
# 1. Créer l'environnement (une seule fois)
python3 -m venv .venv              # Windows : python3 -m venv .venv 
source .venv/bin/activate          # Windows : .venv\Scripts\activate
pip install -r requirements.txt

# 2. Vérifier la connexion à la base
dbt debug

# 3. Télécharger les sources, les charger dans la base, construire et tester toutes les couches
python pipeline.py                        # première fois : longue (météo ~290 Mo, temps de trajet ~5 min)
python pipeline.py --sans-telechargement  # repartir des fichiers déjà dans data/raw/ (~30 s)
python pipeline.py --contours             # ajoute les contours Sentinel-2 et les images après feu (long)
python pipeline.py --annees 2022 2025     # années des contours (EFFIS, Sentinel-2) ; 2022 et 2025 par défaut
```

Toutes les commandes se lancent **depuis la racine du dépôt** (c'est là que se trouve `profiles.yml`).
Le pipeline s'arrête à la première étape en échec. Les scripts sont idempotents : relancer ne réécrit que ce qui a
changé chez le producteur, et le chargement remplace les tables `raw` en une transaction. Les contours partent des
feux de la base puis y reviennent (ils placent les feux au centre de la surface brûlée) : quand ils sont calculés,
le pipeline recharge la base une seconde fois.

### Contrôles

- `dbt build` lance aussi les tests : contraintes des colonnes, cohérence entre couches, volumes minimaux de chaque
  source (`tests/staging/assert_volumes_sources.sql` : une source vide ou tronquée fait échouer le build) et un test
  unitaire du rattachement des feux aux communes (`models/intermediate/_intermediate.yml`).
- `dbt source freshness` : avertit si la base n'a pas été rechargée depuis plus de 7 jours.
- `snapshots.snap_bdiff_incendies` garde l'historique des corrections de la BDIFF (une version par changement d'un
  feu), à partir du premier `dbt build`. Il vit dans la base : la supprimer le perd.

### Le détail des étapes

`pipeline.py` lance ces scripts dans cet ordre. On peut aussi les lancer un par un. Les scripts de `extract/` déposent
les sources telles quelles dans `data/raw/`, puis `charger_raw.py` les copie dans le schéma `raw` de la base (une
table par source, tout en texte, avec `_loaded_at`), d'où partent les modèles dbt :

`extract_ifm.py` n'est pas lancé par `pipeline.py` : il demande un compte Copernicus (clé dans `~/.cdsapirc`).
`python extract/telecharger_sources.py` télécharge toutes les sources, IFM compris, sans charger la base
(`--liste` pour les voir, `--sources calendrier,sdis` pour n'en lancer que certaines).

```bash
# 1. Sources indépendantes (dans n'importe quel ordre)
python extract/extract_communes.py            # référentiel des communes (COG INSEE)
python extract/extract_bdiff.py               # feux de forêt (voir docs/procedures/bdiff.md)
python extract/extract_meteo_des_forets.py    # niveau de danger
python extract/extract_meteo_quotidienne.py   # température max et humidité min (~290 Mo, une fois)
python extract/extract_geo_communes.py        # centre et intercommunalité des communes
python extract/extract_osm.py                 # casernes et points d'eau
python extract/extract_pei.py                 # points d'eau des SDIS 16, 24, 64 et 86 (PIGMA)
python extract/extract_calendrier.py          # vacances scolaires et jours fériés
python extract/extract_sdis_interventions.py  # interventions des SDIS (contrôle de volume)
python extract/extract_boisement.py           # taux de boisement communal (IGN), pour les massifs
python extract/extract_zones_exposees.py      # zones exposées au feu de forêt (ARDFCI, PIGMA)
python extract/extract_ifm.py                 # IFM journalier Copernicus (compte EWDS, clé dans ~/.cdsapirc)

# 2. Calcul qui a besoin des communes (geo) et des casernes (OSM) : ~5 min, seulement si elles ont changé
python extract/calculer_temps_trajet.py

# 3. Chargement dans la base (schéma raw), puis construction et tests
python extract/charger_raw.py
dbt build

# 4. Contours et images des feux (ils partent des feux de la base)
python extract/extract_effis.py 2022 2025
python extract/calculer_contours_feux.py 2022 2025   # long : une dizaine de secondes par feu
python extract/extract_images_apres.py               # image Sentinel-2 après chaque feu dont on a cherché le contour

# 5. Les contours dans la base : position des feux
python extract/charger_raw.py
dbt build
```

### Relancer l'analyse

```bash
jupyter nbconvert --to notebook --execute --inplace notebooks/analyse_kpi.ipynb
```

Le notebook lit les tables `marts` de la base en lecture seule : lancer le pipeline avant.

### Lancer l'app

```bash
streamlit run main/app.py
```

L'app (carte et tableau de bord) lit les tables `marts` de `data/warehouse/feux.duckdb`, en lecture seule, et les
contours et images des feux dans `data/raw/`. Les tables sont gardées en cache : après un nouveau `dbt build`,
relancer l'app pour les relire.

## Organisation

| Dossier | Contenu |
|---|---|
| `pipeline.py` | Lance tout le pipeline dans l'ordre (extraction, chargement, `dbt build`, contours) |
| `extract/` | Scripts Python qui téléchargent les sources vers `data/raw/`, et `charger_raw.py` qui les charge dans la base |
| `data/raw/` | Fichiers sources tels quels (**non versionnés**) |
| `data/warehouse/` | Base DuckDB `feux.duckdb` : schémas `raw`, `staging`, `intermediate`, `marts`, `snapshots` (**non versionnée**) |
| `models/staging/` | Une vue par source : typée, renommée, colonnes utiles seulement |
| `models/intermediate/` | Consolidation : tables de correspondance, rejets |
| `models/marts/` | Schéma en étoile : faits et dimensions, lus par l'app |
| `main/` | App Streamlit : carte (`app.py`), tableau de bord (`tableau_de_bord.py`), lecture des marts (`donnees.py`) |
| `seeds/` | Petits référentiels saisis à la main (CSV versionnés) |
| `snapshots/` | Historique (SCD2) des feux de la BDIFF |
| `notebooks/` | Analyse des KPI et des recommandations (`analyse_kpi.ipynb`) |
| `docs/` | KPI et calculs (`kpi/`), modèle de données (`modele/`), présentation (`presentation/`), fiches sources, décisions |

**Règle :** aucune donnée ni fichier `.duckdb` n'est poussé sur GitHub.

## Historique des branches

Chaque fonctionnalité a été développée sur sa propre branche, puis fusionnée dans `dev` par une pull request (PR).
**Une fois la PR fusionnée, sa branche est supprimée** pour garder un dépôt lisible. Rien n'est perdu : les commits
sont dans `dev`, et GitHub garde chaque PR avec tout son contenu.


