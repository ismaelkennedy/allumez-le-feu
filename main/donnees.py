"""Chargement des données, partagé par la carte et le tableau de bord.

Les tables viennent des marts de la base DuckDB, construite par `dbt build` (voir README.md). Les contours et les
images des feux sont lus dans data/raw/, où les déposent les scripts de extract/.
"""

import base64
import json
from pathlib import Path

import duckdb
import streamlit as st

RACINE = Path(__file__).parent.parent
RAW = RACINE / "data" / "raw"
BASE = RACINE / "data" / "warehouse" / "feux.duckdb"


def lire(requete):
    """Résultat d'une requête sur la base. En lecture seule et fermée aussitôt : sinon `dbt build` est bloqué."""
    with duckdb.connect(str(BASE), read_only=True) as connexion:
        return connexion.sql(requete).df()


@st.cache_data
def charger_feux():
    """Feux BDIFF de Nouvelle-Aquitaine (au centre de leur contour ou de leur commune), avec niveau de danger, trajet et point d'eau."""
    return lire("select * from marts.fct_feux where code_region = '75'").rename(columns={"surface_parcourue_ha": "ha"})


@st.cache_data
def charger_jours():
    """Chaque département de Nouvelle-Aquitaine et chaque jour, avec ou sans feu : niveau de danger, météo, départs."""
    return lire("select * from marts.fct_jours_departement where code_region = '75'")


@st.cache_data
def charger_secours():
    """Casernes et points d'eau incendie d'après OpenStreetMap."""
    return lire("select * from marts.dim_secours")


@st.cache_data
def charger_vent():
    """Vent le plus fort du jour par station (m/s) et direction d'où il vient (degrés depuis le nord)."""
    return lire("select * from marts.fct_vent_stations")


def charger_contours():
    """Contour de chaque feu, par id_feu : le nôtre tracé sur Sentinel-2 s'il est fiable
    (extract/calculer_contours_feux.py), sinon celui d'EFFIS (extract/extract_effis.py).

    Sans cache : le fichier Sentinel-2 se remplit pendant le calcul, et le relire coûte quelques millisecondes.
    """

    def entites(chemin):
        return json.loads(chemin.read_text(encoding="utf-8"))["features"] if chemin.exists() else []

    effis = {e["properties"]["id_feu"]: e["geometry"] for e in entites(RAW / "effis" / "contours_feux.geojson")}
    sentinel = entites(RAW / "sentinel" / "contours_feux.geojson")
    return effis | {e["properties"]["id_feu"]: e["geometry"] for e in sentinel if e["properties"]["fiable"]}


@st.cache_data
def charger_images_apres():
    """Image Sentinel-2 prise après chaque feu (extract/extract_images_apres.py) : {id_feu: (image, date, coins)}.
    L'image en URL data: avec le type « image/jpeg » : celui que pydeck met (« image/jpg ») n'est pas lu par la carte."""
    index = RAW / "sentinel" / "images_apres.json"
    if not index.exists():
        return {}
    images = json.loads(index.read_text(encoding="utf-8"))
    return {
        id_feu: (
            "data:image/jpeg;base64," + base64.b64encode((RAW / "sentinel" / "apres" / f"{id_feu}.jpg").read_bytes()).decode(),
            i["date"],
            i["coins"],
        )
        for id_feu, i in images.items()
    }
