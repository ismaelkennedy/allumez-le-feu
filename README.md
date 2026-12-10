# Feux de forêt en Gironde : où, quand et à quel niveau de danger un départ de feu risque-t-il de devenir géant ?

Projet de données sur 1 380 départs de feu en Gironde (2016-2025). Il s'adresse au directeur du SDIS 33 et à la
préfecture, qui décident des renforts, du placement des moyens et des patrouilles. Le projet va des sources
publiques jusqu'à des recommandations chiffrées en temps et en euros.

## La problématique

> Dans les forêts de pins de Gironde, très fréquentées l'été, dans quels massifs et à quel niveau de danger un
> départ de feu risque-t-il le plus de devenir géant, et comment le SDIS 33 peut-il adapter son intervention et sa
> prévention pour l'arrêter avant 1 hectare ?

## L'équipe

| Membre | Rôle |
|---|---|
| Kennedy | Chef de projet |
| Isayah | Gestionnaire de la BD |
| Melissa | Data engineer |
| Rim | Data quality |
| Hoa | Data analyst |

## Ce qu'on a trouvé

Le 22 juillet 2026, le feu de Saumos a brûlé ~39 800 ha, plus que les 31 793 ha brûlés en Gironde de 2016 à 2025.
Pourtant **78 %** des départs de feu sont éteints avant 1 ha : le taux d'échappement, notre KPI de décision, est de
**21,6 %**. Ces feux qui passent 1 ha font 99,5 % de la surface brûlée, et trois feux de 2022 (Landiras deux fois,
La Teste-de-Buch) en font à eux seuls 79 %.

Les feux qui passent 1 ha ont une adresse, une heure et un seuil :

| | Résultat (Gironde) | Probabilité que l'écart soit dû au hasard |
|---|---|---|
| **Où** | 3 zones (sud du massif landais, Médoc, nord du Bassin) : 23 communes à 15 min ou plus des secours. **30 %** des feux y passent 1 ha, contre 20 % ailleurs | 0,3 % |
| **Quand** | Juin à septembre, 12 h-20 h : **52 %** des feux qui passent 1 ha ; 25 % d'échappement, contre 19 % le reste du temps | 0,6 % |
| **À quel danger** | IFM ≥ 21,3, environ 39 jours par an : **53 %** des feux qui passent 1 ha ; 24 % d'échappement, contre 15 % (2016-2019) | 0,5 % |
| **Points d'eau** | Pas moins d'échappement près d'un point d'eau : 27 % à moins de 1 km, contre 21 % ailleurs | 17 % : écart non significatif |

## Ce qu'on recommande

Un hectare brûlé coûte au moins **2 661 à 4 661 €** d'argent public. Les feux coûtent **8,5 à 14,8 M€ par an** en
Gironde, et Saumos 2026 à lui seul 106 à 186 M€.

| Mesure, par priorité | Coût par an | Se rembourse dès |
|---|---|---|
| **1** · Patrouilles d'été dans les 23 communes isolées, 12 h-20 h, de juin à septembre (976 h) | 34 à 41 k€ | 7 à 15 ha évités |
| **2** · Alerte rouge : les 39 jours où l'IFM dépasse 21,3, une colonne de renfort dans les 3 zones isolées | 177 à 272 k€ | 38 à 102 ha évités |
| **3** · Géolocaliser chaque départ et noter sa cause : indispensable pour mesurer l'effet du plan | faible | — |
| **4** · Arrêter de créer des points d'eau sur le seul critère de distance : aucun effet mesuré | économie | — |

Le plan (mesures 1 + 2) coûte **0,21 à 0,31 M€ par an**, environ 2 % du coût des feux. Éviter 1 % de Saumos
(~400 ha) en paie 3 à 9 ans.

Après le feu : un hectare brûlé garde jusqu'à ~5 100 € de bois s'il est récolté vite, et peut porter ~5 600 € de
certificats carbone, plus que le coût de sa replantation.

Chaque chiffre renvoie à sa source (BDIFF, Copernicus, Cour des comptes, Sénat...) et à son calcul dans
[docs/kpi/methode_calculs.md](docs/kpi/methode_calculs.md).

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

## Limites

- l'IFM n'est chargé que pour 2016-2019 (2020-2025 en cours) ;
- chaque feu est placé au centre de sa commune ;
- les résultats sont des corrélations, pas des preuves de cause ;
- la BDIFF 2024 est incomplète (chaque KPI est vérifié sans 2024) ;
- le feu de Saumos (juillet 2026, ~39 800 ha) n'est pas dans les données : la BDIFF s'arrête en 2025.

## Lancer le pipeline

Prérequis : Python 3.11 à 3.13. Toutes les commandes se lancent **depuis la racine du dépôt** (c'est là que se
trouve `profiles.yml`), environnement activé.

```bash
# 1. Créer l'environnement (une seule fois)
python3 -m venv .venv              # Windows : python -m venv .venv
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

Le pipeline s'arrête à la première étape en échec. Les scripts sont idempotents : relancer ne réécrit que ce qui a
changé chez le producteur, et le chargement remplace les tables `raw` en une transaction. Les contours partent des
feux de la base puis y reviennent (ils placent les feux au centre de la surface brûlée) : quand ils sont téléchargés
(EFFIS) ou calculés (Sentinel-2), le pipeline recharge la base une seconde fois.

### Contrôles

- `dbt build` lance aussi les tests : contraintes des colonnes, cohérence entre couches, volumes minimaux de chaque
  source (`tests/staging/assert_volumes_sources.sql` : une source vide ou tronquée fait échouer le build) et un test
  unitaire du rattachement des feux aux communes (`models/intermediate/_intermediate.yml`).
- `dbt source freshness` : avertit si la base n'a pas été rechargée depuis plus de 7 jours.
- `snapshots.snap_bdiff_incendies` garde l'historique des corrections de la BDIFF (une version par changement d'un
  feu), à partir du premier `dbt build`. Il est stocké dans la base : supprimer la base efface cet historique.

### Le détail des étapes

`pipeline.py` lance ces scripts dans cet ordre. On peut aussi les lancer un par un. Les scripts de `extract/` déposent
les sources telles quelles dans `data/raw/`, puis `charger_raw.py` les copie dans le schéma `raw` de la base (une
table par source, tout en texte, avec `_loaded_at`), d'où partent les modèles dbt :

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
python extract/extract_ifm.py                 # IFM journalier Copernicus : pas lancé par pipeline.py (voir plus bas)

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

`extract_ifm.py` n'est pas lancé par `pipeline.py` : il demande un compte Copernicus EWDS (clé dans `~/.cdsapirc`).
`python extract/telecharger_sources.py` télécharge toutes les sources, IFM compris, sans charger la base
(`--liste` pour les voir, `--sources calendrier,sdis` pour n'en lancer que certaines).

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

| Fichier ou dossier | Contenu |
|---|---|
| `pipeline.py` | Lance tout le pipeline dans l'ordre (extraction, chargement, `dbt build`, contours) |
| `profiles.yml` | Connexion dbt à la base DuckDB (aucun secret) |
| `extract/` | Scripts Python qui téléchargent les sources vers `data/raw/`, et `charger_raw.py` qui les charge dans la base |
| `data/raw/` | Fichiers sources tels quels (**non versionnés**) |
| `data/warehouse/` | Base DuckDB `feux.duckdb` : schémas `raw`, `staging`, `intermediate`, `marts`, `snapshots` (**non versionnée**) |
| `models/staging/` | Une vue par source : typée, renommée, colonnes utiles seulement |
| `models/intermediate/` | Consolidation : tables de correspondance, rejets |
| `models/marts/` | Schéma en étoile : faits et dimensions, lus par l'app |
| `main/` | App Streamlit : carte (`app.py`), tableau de bord (`tableau_de_bord.py`), lecture des marts (`donnees.py`) |
| `seeds/` | Petits référentiels saisis à la main (CSV versionnés) |
| `snapshots/` | Historique (SCD2) des feux de la BDIFF |
| `tests/` | Tests dbt : cohérence de chaque couche (`staging/`, `intermediate/`, `marts/`) et règles qualité (`qualite/`) |
| `macros/` | Macros dbt |
| `notebooks/` | Analyse des KPI et des recommandations (`analyse_kpi.ipynb`) |
| `docs/` | KPI et calculs (`kpi/`), modèle de données (`modele/`), présentation (`presentation/`), fiches sources, décisions |

Aucune donnée ni fichier `.duckdb` n'est poussé sur GitHub.

## Historique des branches

Chaque fonctionnalité a été développée sur sa propre branche, puis fusionnée dans `dev` par une pull request (PR).
Une fois la PR fusionnée, sa branche est supprimée pour garder un dépôt lisible. Rien n'est perdu : les commits
sont dans `dev`, et GitHub garde chaque PR avec tout son contenu.

## Licence

Le code est sous licence MIT ([LICENSE](LICENSE)). Les données gardent la licence de leur producteur :
voir [SOURCES.md](SOURCES.md).

## Diagramme d'architecture


[![Architecture diagram of ismaelkennedy/allumez-le-feu](https://gitdiagram.com/ismaelkennedy/allumez-le-feu/diagram.png)](https://gitdiagram.com/ismaelkennedy/allumez-le-feu?utm_source=readme&utm_medium=picture)


