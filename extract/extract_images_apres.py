"""Image Sentinel-2 en couleurs naturelles prise après chaque feu dont on a cherché le contour
-> data/raw/sentinel/apres/<id_feu>.jpg et l'index data/raw/sentinel/images_apres.json (lus directement par la carte).

Même carré de 10 km autour du centre de la commune et même image « après » que calculer_contours_feux.py : la carte
la pose sur le fond, à sa place, pour voir la zone brûlée. Image réduite à 20 m par pixel (500 × 500) pour rester
légère. L'index donne, pour chaque feu, la date de l'image et les 4 coins du carré.
Source : Sentinel-2 niveau 2A (Copernicus), image « visual » du catalogue Earth Search d'Element 84, sans compte.
À lancer après calculer_contours_feux.py.

Usage : python extract/extract_images_apres.py
"""

import json
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import rasterio
from PIL import Image
from rasterio import warp, windows

from calculer_contours_feux import DEMI_COTE
from commun import RACINE, RAW, telecharger_contenu

COTE = 500  # pixels : 10 km à 20 m
DOSSIER = RAW / "sentinel" / "apres"


def image_apres(feu):
    """Enregistre l'image du feu et renvoie (id_feu, date de l'image, coins [lon, lat] du carré)."""
    item = json.loads(telecharger_contenu(
        f"https://earth-search.aws.element84.com/v1/collections/sentinel-2-l2a/items/{feu['image_apres']}"
    ))
    with rasterio.open(item["assets"]["visual"]["href"]) as src:
        (x,), (y,) = warp.transform("EPSG:4326", src.crs, [feu["lon"]], [feu["lat"]])
        carre = windows.from_bounds(x - DEMI_COTE, y - DEMI_COTE, x + DEMI_COTE, y + DEMI_COTE, src.transform)
        # out_shape plus petit que le carré : rasterio lit les aperçus du fichier, pas les pixels de 10 m.
        rvb = src.read(window=carre, out_shape=(3, COTE, COTE), boundless=True, fill_value=0)
        # Coins dans l'ordre attendu par la carte : bas gauche, haut gauche, haut droit, bas droit.
        xs, ys = [x - DEMI_COTE, x - DEMI_COTE, x + DEMI_COTE, x + DEMI_COTE], [y - DEMI_COTE, y + DEMI_COTE, y + DEMI_COTE, y - DEMI_COTE]
        lons, lats = warp.transform(src.crs, "EPSG:4326", xs, ys)
    Image.fromarray(rvb.transpose(1, 2, 0)).save(DOSSIER / f"{feu['id_feu']}.jpg", quality=80)
    jour = item["properties"]["datetime"][:10]
    return feu["id_feu"], jour, [[round(lo, 5), round(la, 5)] for lo, la in zip(lons, lats)]


if __name__ == "__main__":
    contours = json.loads((RAW / "sentinel" / "contours_feux.geojson").read_text(encoding="utf-8"))["features"]
    feux = pd.DataFrame([c["properties"] for c in contours])
    communes = json.loads((RAW / "geo" / "communes.json").read_text(encoding="utf-8"))
    centres = pd.DataFrame(
        [{"code_commune": c["code"], "lon": c["centre"]["coordinates"][0], "lat": c["centre"]["coordinates"][1]}
         for c in communes if c.get("centre")]
    )
    feux = feux.merge(centres, on="code_commune")
    DOSSIER.mkdir(parents=True, exist_ok=True)

    index = {}
    # 8 feux à la fois : le temps passe surtout à attendre les serveurs.
    with ThreadPoolExecutor(8) as pool:
        for id_feu, jour, coins in pool.map(image_apres, (f for _, f in feux.iterrows())):
            index[id_feu] = {"date": jour, "coins": coins}
            print(f"{len(index)}/{len(feux)} feu {id_feu} : image du {jour}", flush=True)
    sortie = RAW / "sentinel" / "images_apres.json"
    sortie.write_text(json.dumps(index), encoding="utf-8")
    print(f"{sortie.relative_to(RACINE)} : {len(index)} images")
