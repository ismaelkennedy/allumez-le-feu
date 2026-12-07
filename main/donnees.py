"""Chargement des données, partagé par la carte et le tableau de bord."""

import json
from pathlib import Path

import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

ICI = Path(__file__).parent
DATA = ICI.parent / "data"  # rempli par les scripts du dossier sources/ (voir sources/README.md)
FEUX = DATA / "Incendies.csv"  # export BDIFF, téléchargé à la main


@st.cache_data
def charger_feux():
    """Feux BDIFF de Nouvelle-Aquitaine, placés au centre de leur commune."""
    # Export BDIFF : 2 lignes de métadonnées avant les en-têtes, séparateur « ; ».
    feux = pd.read_csv(
        FEUX, sep=";", skiprows=2, dtype={"Département": str, "Code INSEE": str}, parse_dates=["Date de première alerte"]
    )
    communes = pd.read_csv(ICI / "geo" / "communes-nouvelle-aquitaine.csv", dtype={"Code INSEE": str})
    # Jointure interne : ne garde que les communes de Nouvelle-Aquitaine (et écarte les codes INSEE inconnus).
    feux = feux.merge(communes, on="Code INSEE").reset_index(names="id")
    feux["ha"] = feux["Surface parcourue (m2)"] / 10_000
    return feux


@st.cache_data
def charger_trajets():
    """Temps de trajet par la route depuis la caserne la plus proche, par commune (sources/calculer_temps_trajet.py)."""
    chemin = DATA / "osrm" / "temps_trajet_communes.csv"
    return pd.read_csv(chemin, dtype={"Code INSEE": str}) if chemin.exists() else None


@st.cache_data
def charger_secours():
    """Casernes et points d'eau incendie d'après OpenStreetMap."""
    chemin = DATA / "osm" / "secours_nouvelle_aquitaine.csv"
    return pd.read_csv(chemin) if chemin.exists() else None


def charger_contours():
    """Contour de chaque feu, par numéro BDIFF : le nôtre tracé sur Sentinel-2 s'il est fiable
    (sources/calculer_contours_feux.py), sinon celui d'EFFIS (sources/telecharger_effis.py).

    Sans cache : le fichier Sentinel-2 se remplit pendant le calcul, et le relire coûte quelques millisecondes.
    """

    def lire(chemin):
        return json.loads(chemin.read_text(encoding="utf-8"))["features"] if chemin.exists() else []

    effis = {e["properties"]["Numéro"]: e["geometry"] for e in lire(DATA / "effis" / "contours_feux.geojson")}
    sentinel = lire(DATA / "sentinel" / "contours_feux.geojson")
    return effis | {e["properties"]["Numéro"]: e["geometry"] for e in sentinel if e["properties"]["fiable"]}


@st.cache_data
def charger_meteo_departements():
    """Température maximale et humidité minimale, moyennes des stations de chaque département, jour par jour."""

    def lire(groupe, colonne):
        fichiers = sorted((DATA / "meteo").glob(f"Q_*_{groupe}.csv.gz"))
        colonnes = ["NUM_POSTE", "AAAAMMJJ", colonne]
        if not fichiers:
            return pd.DataFrame(columns=colonnes)
        return pd.concat(pd.read_csv(f, sep=";", usecols=colonnes, dtype={"NUM_POSTE": str}) for f in fichiers)

    meteo = lire("RR-T-Vent", "TX").merge(lire("autres-parametres", "UN"), on=["NUM_POSTE", "AAAAMMJJ"], how="outer")
    meteo["Département"] = meteo["NUM_POSTE"].str[:2]  # les 2 premiers chiffres du numéro de station
    return meteo.groupby(["Département", "AAAAMMJJ"])[["TX", "UN"]].mean().reset_index()


@st.cache_data
def charger_meteo_des_forets():
    """Niveau de la Météo des forêts (1 faible à 4 très élevé) par département et par jour, de juin à septembre."""
    fichiers = sorted((DATA / "meteo_des_forets").glob("mdf_*.csv.gz"))
    if not fichiers:
        return None
    mdf = pd.concat(pd.read_csv(f, usecols=["date", "num_dep", "niveau_j1"], dtype={"num_dep": str}) for f in fichiers)
    # Le bulletin émis un jour (vers 17 h) donne le niveau du lendemain : on range ce niveau au jour où il s'applique.
    jour = pd.to_datetime(mdf["date"].str[:10]) + pd.Timedelta(days=1)
    mdf = mdf.assign(Département=mdf["num_dep"].str.zfill(2), AAAAMMJJ=jour.dt.strftime("%Y%m%d").astype(int))
    mdf = mdf.drop_duplicates(["Département", "AAAAMMJJ"], keep="last")  # bulletin corrigé : on garde le dernier
    return mdf[["Département", "AAAAMMJJ"]].assign(niveau=mdf["niveau_j1"])


def km_au_plus_proche(lat, lon, points):
    """Distance (km) de chaque position au plus proche des `points` (colonnes lat, lon). Approximation plane."""
    plat, plon = points["lat"].to_numpy(), points["lon"].to_numpy()
    distances = np.empty(len(lat))
    for debut in range(0, len(lat), 100):  # par paquets : 500 feux × 30 000 poteaux ne tiennent pas en mémoire d'un coup
        la, lo = lat[debut : debut + 100, None], lon[debut : debut + 100, None]
        dlon = (lo - plon[None, :]) * np.cos(np.radians(la))
        distances[debut : debut + 100] = 111 * np.sqrt((la - plat[None, :]) ** 2 + dlon**2).min(axis=1)
    return distances


# 1 degré de latitude ≈ 111 km.
assert abs(km_au_plus_proche(np.array([45.0]), np.array([0.0]), pd.DataFrame({"lat": [46.0, 50.0], "lon": [0.0, 0.0]}))[0] - 111) < 1e-9


def mercator(lon, lat):
    """Coordonnées Web Mercator (m), la projection de l'image de végétation."""
    return 6378137 * np.radians(lon), 6378137 * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))


def moyenne_carre(masque, lignes, colonnes, k):
    """Moyenne de `masque` dans le carré de 2k+1 pixels centré sur chaque (ligne, colonne) ; hors image compte 0."""
    somme = np.pad(np.pad(masque, k).cumsum(0).cumsum(1), ((1, 0), (1, 0)))  # somme[i, j] = total de masque[:i, :j]
    haut, gauche, bas, droite = lignes, colonnes, lignes + 2 * k + 1, colonnes + 2 * k + 1
    return (somme[bas, droite] - somme[haut, droite] - somme[bas, gauche] + somme[haut, gauche]) / (2 * k + 1) ** 2


masque_test = np.zeros((5, 5))
masque_test[0, 0] = 1
assert moyenne_carre(masque_test, np.array([0, 4]), np.array([0, 4]), 1).tolist() == [1 / 9, 0]


def part_resineux(lat, lon):
    """Part des résineux et landes (BD Forêt, sources/telecharger_foret.py) dans un carré de 15 pixels d'environ 300 m,
    soit 4,5 km, la taille d'une commune de Gironde, autour de chaque position. None sans l'image."""
    image, legende = DATA / "ign" / "foret_nouvelle_aquitaine.png", DATA / "ign" / "foret.json"
    if not image.exists():
        return None
    legende = json.loads(legende.read_text(encoding="utf-8"))
    pixels = np.asarray(Image.open(image).convert("RGBA"))
    teinte = [int(legende["classes"][0]["couleur"][i : i + 2], 16) for i in (1, 3, 5)]  # 1re classe : résineux et landes
    pins = (pixels[..., :3] == teinte).all(axis=2) & (pixels[..., 3] > 0)
    ouest, sud, est, nord = legende["bornes"]
    (x0, x1), (y0, y1) = mercator(np.array([ouest, est]), np.array([sud, nord]))
    x, y = mercator(lon, lat)
    hauteur, largeur = pins.shape
    lignes = np.clip(((y1 - y) / (y1 - y0) * hauteur).astype(int), 0, hauteur - 1)
    colonnes = np.clip(((x - x0) / (x1 - x0) * largeur).astype(int), 0, largeur - 1)
    return moyenne_carre(pins.astype(int), lignes, colonnes, 7)
