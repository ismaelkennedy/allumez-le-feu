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

# 3. Construire et tester toutes les couches
dbt build
```

Toutes les commandes `dbt` se lancent **depuis la racine du dépôt** (c'est là que se trouve `profiles.yml`).

### Récupérer les données (avant `dbt build`)

Les scripts de `extract/` déposent les sources telles quelles dans `data/raw/`. L'ordre compte :

```bash
# 1. Sources indépendantes (dans n'importe quel ordre)
python extract/extract_communes.py            # référentiel des communes (COG INSEE)
python extract/extract_bdiff.py               # feux de forêt (voir docs/procedures/bdiff.md)
python extract/extract_meteo_des_forets.py    # niveau de danger
python extract/extract_meteo_quotidienne.py   # température max et humidité min (~290 Mo, une fois)
python extract/extract_geo_communes.py        # centre et intercommunalité des communes
python extract/extract_osm.py                 # casernes et points d'eau

# 2. Calcul qui a besoin des communes (geo) et des casernes (OSM) : ~5 min
python extract/calculer_temps_trajet.py

# 3. Construction de la base
dbt build

# 4. Contours des feux, lus directement par la carte (ils partent des feux de la base)
python extract/extract_effis.py 2022 2025
python extract/calculer_contours_feux.py 2022 2025   # long : une dizaine de secondes par feu
```

## Organisation

| Dossier | Contenu |
|---|---|
| `extract/` | Scripts Python qui téléchargent les sources vers `data/raw/` |
| `data/raw/` | Fichiers sources tels quels (**non versionnés**) |
| `data/warehouse/` | Base DuckDB `feux.duckdb` (**non versionnée**) |
| `models/staging/` | Une vue par source : typée, renommée, colonnes utiles seulement |
| `models/intermediate/` | Consolidation : tables de correspondance, rejets |
| `models/marts/` | Schéma en étoile : faits et dimensions |
| `seeds/` | Petits référentiels saisis à la main (CSV versionnés) |
| `snapshots/` | Dimensions historisées (SCD2) |
| `docs/` | Analyses, fiches sources, journal des décisions |

Les choix techniques sont expliqués dans [docs/decisions/choix-techno.md](docs/decisions/choix-techno.md) (branche `docs/choix-techno`).

**Règle :** aucune donnée ni fichier `.duckdb` n'est poussé sur GitHub.
