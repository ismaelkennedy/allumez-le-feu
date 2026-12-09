"""Contours des feux de 1 ha ou plus de Nouvelle-Aquitaine, tracés sur les images Sentinel-2
-> data/raw/sentinel/contours_feux.geojson (lu directement par la carte, hors dbt).

Pour chaque feu de la BDIFF, on compare une image prise avant la première alerte et une prise après, sur un carré
de 10 km centré sur la commune. L'indice NBR, calculé avec le proche et le moyen infrarouge (bandes B8A et B12),
est haut sur la végétation saine et bas sur ce qui a brûlé. Les pixels où il baisse de plus de 0,27 sont classés
brûlés, et on garde la tache dont la surface est la plus proche de celle de la BDIFF.
Limites : à 20 m par pixel, un feu de moins de 1 ha fait moins de 25 pixels, il n'est pas retenu. Une moisson ou
une coupe rase entre les deux images fait aussi baisser le NBR : pour repérer les contours douteux, le fichier garde
les deux surfaces et le nombre d'autres taches de taille comparable dans le carré. Pour les petits feux en zone
agricole ou côtière, il y en a souvent des dizaines : le contour retenu n'est alors qu'une hypothèse.
Source : Sentinel-2 niveau 2A (Copernicus), par le catalogue Earth Search d'Element 84, sans compte.

Les feux viennent de la base (intermediate.int_feux_communes) : ils y ont leur id_feu (le numéro BDIFF
n'est unique que par année et département) et leur commune actuelle, dont le centre (data/raw/geo/)
sert de point de recherche. À lancer après extract_geo_communes.py et `dbt build`.

Une dizaine de secondes par feu : on commence par quelques années.
Usage : python extract/calculer_contours_feux.py [années, 2022 2025 par défaut]
"""

import json
import os
import sys
import urllib.parse
from concurrent.futures import ThreadPoolExecutor

import numpy as np
import pandas as pd
import rasterio
from rasterio import features, warp, windows

from commun import RACINE, RAW, lire_base, telecharger_contenu

SURFACE_MINI = 1  # ha
DEMI_COTE = 5000  # m : carré de 10 km autour du centre de la commune
JOURS = 30  # images cherchées jusqu'à 30 jours avant et après l'alerte
SEUIL = 0.27  # baisse du NBR à partir de laquelle un pixel est classé brûlé (seuil courant en télédétection)
# Classes du masque SCL écartées : pas de donnée, saturé, eau (la marée y fait varier le NBR), nuages, cirrus.
# Les ombres restent : une zone brûlée, sombre, y est souvent classée.
ECARTEES = [0, 1, 6, 8, 9, 10]
DEGAGE = 0.8  # part du carré sans nuage exigée sur chaque image
# Contours « fiables » écartés après vérification à l'œil sur les images avant et après : ce ne sont pas des feux.
FAUX_POSITIFS = {
    "2025-33-15965": "Lanton, 13/08/2025 : moitié d'un champ irrigué en cercle (pivot), déjà nu avant le feu",
}
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")  # sinon GDAL liste le dossier S3 à chaque image


def date(image):
    return pd.Timestamp(image["properties"]["datetime"]).tz_convert(None)


def images(lon, lat, debut, fin):
    """Images Sentinel-2 qui couvrent le point entre `debut` et `fin`."""
    parametres = {
        "collections": "sentinel-2-l2a",
        "bbox": f"{lon - 0.001},{lat - 0.001},{lon + 0.001},{lat + 0.001}",  # un point seul est refusé
        "datetime": f"{debut:%Y-%m-%dT%H:%M:%SZ}/{fin:%Y-%m-%dT%H:%M:%SZ}",
        "limit": 100,
    }
    url = "https://earth-search.aws.element84.com/v1/search?" + urllib.parse.urlencode(parametres)
    return json.loads(telecharger_contenu(url))["features"]


def nbr(image, lon, lat):
    """NBR du carré centré sur (lon, lat), NaN sous les nuages, avec la géoréférence du carré."""
    bandes = {}
    for cle in ("nir08", "swir22", "scl"):
        with rasterio.open(image["assets"][cle]["href"]) as src:
            (x,), (y,) = warp.transform("EPSG:4326", src.crs, [lon], [lat])
            carre = windows.from_bounds(x - DEMI_COTE, y - DEMI_COTE, x + DEMI_COTE, y + DEMI_COTE, src.transform)
            carre = carre.round_offsets().round_lengths()
            bandes[cle] = src.read(1, window=carre, boundless=True, fill_value=0)
            transform, crs = windows.transform(carre, src.transform), src.crs
    # Réflectance = valeur × 0,0001 − 0,1 (échelle et décalage donnés par Earth Search).
    proche, moyen = (bandes[c] / 10_000 - 0.1 for c in ("nir08", "swir22"))
    with np.errstate(divide="ignore", invalid="ignore"):
        valeur = (proche - moyen) / (proche + moyen)
    return np.where(np.isin(bandes["scl"], ECARTEES), np.nan, valeur), transform, crs


def degagee(candidates, lon, lat):
    """Première image de `candidates` dont le carré est assez dégagé : (NBR, géoréférence, projection, identifiant)."""
    for image in candidates:
        valeur, transform, crs = nbr(image, lon, lat)
        if np.isfinite(valeur).mean() >= DEGAGE:
            return valeur, transform, crs, image["id"]
    return None


def avant_apres(lon, lat, alerte):
    """Images dégagées les plus proches avant et après l'alerte, sur la même tuile pour que les pixels coïncident."""
    trouvees = images(lon, lat, alerte - pd.Timedelta(days=JOURS), alerte + pd.Timedelta(days=JOURS))
    for tuile in sorted({i["properties"]["grid:code"] for i in trouvees}):
        de_la_tuile = [i for i in trouvees if i["properties"]["grid:code"] == tuile]
        # Le lendemain de l'alerte est sauté : le feu peut encore brûler ou fumer.
        apres = degagee(sorted((i for i in de_la_tuile if date(i) > alerte + pd.Timedelta(days=1)), key=date), lon, lat)
        avant = apres and degagee(sorted((i for i in de_la_tuile if date(i) < alerte), key=date, reverse=True), lon, lat)
        if avant:
            return avant, apres
    return None


def aire(polygone):
    """Aire (m²) d'un polygone GeoJSON en mètres, trous déduits."""
    anneaux = [np.array(a) for a in polygone["coordinates"]]
    surfaces = [abs(np.dot(a[:, 0], np.roll(a[:, 1], 1)) - np.dot(a[:, 1], np.roll(a[:, 0], 1))) / 2 for a in anneaux]
    return surfaces[0] - sum(surfaces[1:])


def tache(brule, transform, ha):
    """Tache de pixels brûlés dont la surface est la plus proche de `ha` : son contour, sa surface (ha), et le nombre
    d'autres taches de surface comparable (à un facteur 2 près). S'il y en a, le choix est douteux."""
    masque = brule.astype(np.uint8)
    taches = [(p, aire(p) / 10_000) for p, _ in features.shapes(masque, mask=brule, transform=transform, connectivity=8)]
    if not taches:
        return None
    polygone, surface = min(taches, key=lambda t: abs(np.log(t[1] / ha)))
    comparables = sum(ha / 2 <= s <= 2 * ha for _, s in taches) - (ha / 2 <= surface <= 2 * ha)
    return polygone, surface, comparables


# Taches de 2 × 2 et 1 × 1 pixels de 20 m (0,16 et 0,04 ha) : la plus proche de 0,1 ha est la grande, seule de sa taille.
_brule = np.zeros((5, 5), bool)
_brule[:2, :2] = _brule[4, 4] = True
_, _surface, _comparables = tache(_brule, rasterio.Affine(20, 0, 0, 0, -20, 0), 0.1)
assert abs(_surface - 0.16) < 1e-9 and _comparables == 0


def contour(f):
    """Contour GeoJSON du feu `f` (ligne de la BDIFF), ou None, et la ligne de suivi à afficher."""
    ha = f["surface_parcourue_ha"]
    debut = f"{f['id_feu']} {f['nom_commune']} ({ha:.1f} ha)"
    images_feu = avant_apres(f["lon"], f["lat"], f["date_heure_alerte"])
    if images_feu is None:
        return None, f"{debut} : pas d'image dégagée avant et après"
    (nbr_avant, transform, crs, id_avant), (nbr_apres, _, _, id_apres) = images_feu
    trouvee = tache(np.nan_to_num(nbr_avant - nbr_apres) > SEUIL, transform, ha)
    if trouvee is None:
        return None, f"{debut} : aucun pixel brûlé"
    polygone, ha_satellite, comparables = trouvee
    proportion = ha_satellite / ha
    entite = {
        "type": "Feature",
        "geometry": dict(warp.transform_geom(crs, "EPSG:4326", polygone)),
        "properties": {
            "id_feu": f["id_feu"],
            "code_commune": f["code_commune"],
            "nom_commune": f["nom_commune"],
            "date_heure_alerte": f"{f['date_heure_alerte']:%Y-%m-%d %H:%M}",
            "ha_bdiff": round(ha, 2),
            "ha_satellite": round(ha_satellite, 2),
            "taches_comparables": int(comparables),
            # Fiable : surface à un facteur 2 de la BDIFF, et aucune autre tache de cette taille dans le carré.
            "fiable": bool(comparables == 0 and 0.5 <= proportion <= 2),
            "image_avant": id_avant,
            "image_apres": id_apres,
        },
    }
    return entite, f"{debut} : {ha_satellite:.1f} ha sur l'image, {comparables} autres taches comparables"


def feux_a_tracer(annees):
    """Feux de Nouvelle-Aquitaine de 1 ha ou plus des années demandées, au centre de leur commune actuelle."""
    feux = lire_base(
        f"""
        select id_feu, code_commune, nom_commune, date_heure_alerte, surface_parcourue_ha
        from intermediate.int_feux_communes
        where code_region = '75'
          and surface_parcourue_ha >= {SURFACE_MINI}
          and annee in ({", ".join(map(str, annees))})
        """
    )
    communes = json.loads((RAW / "geo" / "communes.json").read_text(encoding="utf-8"))
    centres = pd.DataFrame(
        [{"code_commune": c["code"], "lon": c["centre"]["coordinates"][0], "lat": c["centre"]["coordinates"][1]}
         for c in communes if c.get("centre")]
    )
    return feux.merge(centres, on="code_commune")


if __name__ == "__main__":
    annees = [int(a) for a in sys.argv[1:]] or [2022, 2025]
    feux = feux_a_tracer(annees)
    print(f"{len(feux)} feux de 1 ha ou plus en Nouvelle-Aquitaine ({', '.join(map(str, annees))})")

    sortie = RAW / "sentinel" / "contours_feux.geojson"
    sortie.parent.mkdir(parents=True, exist_ok=True)
    # Reprise : les feux déjà dans le fichier sont sautés. Supprimer le fichier pour tout recalculer (après un
    # changement de seuil par exemple).
    contours = json.loads(sortie.read_text(encoding="utf-8"))["features"] if sortie.exists() else []
    feux = feux[~feux["id_feu"].isin({c["properties"]["id_feu"] for c in contours})]

    # 8 feux à la fois : le temps passe surtout à attendre les serveurs (une dizaine de secondes par feu).
    with ThreadPoolExecutor(8) as pool:
        for n, (entite, ligne) in enumerate(pool.map(contour, (f for _, f in feux.iterrows())), 1):
            print(f"{n}/{len(feux)} {ligne}", flush=True)
            if entite:
                contours.append(entite)
                # Écrit à chaque contour : un calcul interrompu garde ce qui est fait.
                collection = {"type": "FeatureCollection", "features": contours}
                sortie.write_text(json.dumps(collection, ensure_ascii=False), encoding="utf-8")

    # Les faux positifs s'appliquent aussi aux contours calculés avant leur ajout à la liste.
    for c in contours:
        c["properties"]["fiable"] &= c["properties"]["id_feu"] not in FAUX_POSITIFS
    sortie.write_text(json.dumps({"type": "FeatureCollection", "features": contours}, ensure_ascii=False), encoding="utf-8")
    fiables = sum(c["properties"]["fiable"] for c in contours)
    print(f"{sortie.relative_to(RACINE)} : {len(contours)} contours, dont {fiables} fiables")
