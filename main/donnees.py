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
    try:
        with duckdb.connect(str(BASE), read_only=True) as connexion:
            return connexion.sql(requete).df()
    except (duckdb.IOException, duckdb.CatalogException) as erreur:
        # Fichier pris par un autre processus, illisible ou sans la table : l'erreur de DuckDB en clair, pas une trace.
        # Le toast se voit depuis tous les onglets : l'onglet ouvert au départ n'est pas celui qui charge les données.
        message = f"La base {BASE.name} n'a pas pu être lue. Si un `dbt build` est en cours, recharge la page quand il est fini."
        st.toast(message, icon=":material/error:", duration="infinite")
        st.error(f"{message}\n\nErreur DuckDB : {erreur}")
        st.stop()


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
    # Sans les identifiants, inutiles à la carte : 18,7 Mo en cache au lieu de 30,4, et une lecture plus courte.
    return lire("select * exclude (id_mesure, code_station) from marts.fct_vent_stations")


def charger_contours():
    """Contour de chaque feu, par id_feu : le nôtre tracé sur Sentinel-2 s'il est fiable
    (extract/calculer_contours_feux.py), sinon celui d'EFFIS (extract/extract_effis.py).

    Sans cache : le fichier Sentinel-2 se remplit pendant le calcul, et le relire coûte quelques millisecondes.
    """

    def entites(chemin):
        if not chemin.exists():
            return []
        try:
            return json.loads(chemin.read_text(encoding="utf-8"))["features"]
        except (ValueError, KeyError, TypeError) as erreur:
            # Fichier à moitié écrit (extract/ l'écrit sans fichier temporaire) ou abîmé : la carte garde les ronds.
            st.warning(f"Contours ignorés : {chemin.relative_to(RACINE).as_posix()} illisible ({erreur!r}).")
            return []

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
    try:
        images = json.loads(index.read_text(encoding="utf-8"))
    except ValueError as erreur:
        st.warning(f"Images après les feux ignorées : {index.relative_to(RACINE).as_posix()} illisible ({erreur!r}).")
        return {}
    dossier = RAW / "sentinel" / "apres"
    # Une image listée mais absente ne doit pas faire tomber la carte : on la saute et on le dit.
    manquantes = [id_feu for id_feu in images if not (dossier / f"{id_feu}.jpg").exists()]
    if manquantes:
        st.warning(f"Images listées dans images_apres.json mais absentes de {dossier.relative_to(RACINE).as_posix()} : {', '.join(manquantes)}.")
    return {
        id_feu: (
            "data:image/jpeg;base64," + base64.b64encode((dossier / f"{id_feu}.jpg").read_bytes()).decode(),
            i["date"],
            i["coins"],
        )
        for id_feu, i in images.items()
        if id_feu not in manquantes
    }
