# allumez-le-feu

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
| `docs/` | Analyses, fiches sources, journal des décisions |

Les choix techniques sont expliqués dans [docs/decisions/choix-techno.md](docs/decisions/choix-techno.md). Le modèle de données (catalogue, glossaire, généalogie, diagramme UML) est dans [docs/modele/](docs/modele/), les KPI retenus dans [docs/kpi/kpi.md](docs/kpi/kpi.md).

**Règle :** aucune donnée ni fichier `.duckdb` n'est poussé sur GitHub.
