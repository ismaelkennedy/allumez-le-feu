"""Temps de trajet par la route entre chaque commune de Nouvelle-Aquitaine et la caserne la plus proche
-> data/raw/osrm/temps_trajet_communes.csv.

Estimation du délai d'arrivée des pompiers, en attendant les vrais délais du SDIS (qui comptent aussi
le traitement de l'alerte et le départ de la caserne). Itinéraire en voiture sur les routes
d'OpenStreetMap, depuis le centre de la commune : un camion roule moins vite sur les pistes forestières.

Toutes les communes de la région sont calculées, pas seulement celles qui ont brûlé : le résultat
ne dépend pas des feux et sert pour toutes les années.

Méthode : pour chaque commune, les 3 casernes les plus proches à vol d'oiseau sont départagées par
la durée de trajet (une rivière sans pont peut rendre la plus proche plus lente).

Source : serveur de démonstration OSRM (router.project-osrm.org) : 1 requête par seconde au plus.
À lancer après extract_geo_communes.py et extract_osm.py.
Ne recalcule rien si les communes et les casernes sont les mêmes qu'au dernier calcul (empreinte gardée dans
data/raw/osrm/entrees.sha256) : la réponse d'Overpass change à chaque appel, pas forcément les casernes.
Pour forcer le calcul : supprimer ce fichier.

Usage : python extract/calculer_temps_trajet.py
"""

import io
import json
import time

import numpy as np
import pandas as pd

from commun import RAW, deposer_contenu, empreinte, telecharger_contenu

URL_OSRM = "https://router.project-osrm.org/table/v1/driving/"
CANDIDATES = 3  # casernes les plus proches à vol d'oiseau, départagées par la route
PAQUET = 20  # communes par requête : le serveur de démonstration limite le nombre de points
SORTIE = RAW / "osrm" / "temps_trajet_communes.csv"
EMPREINTE_ENTREES = RAW / "osrm" / "entrees.sha256"


def communes_nouvelle_aquitaine():
    communes = json.loads((RAW / "geo" / "communes.json").read_text(encoding="utf-8"))
    return pd.DataFrame(
        [
            {"code_commune": c["code"], "lon": c["centre"]["coordinates"][0], "lat": c["centre"]["coordinates"][1]}
            for c in communes
            if c.get("codeRegion") == "75" and c.get("centre")
        ]
    )


def casernes_osm():
    elements = json.loads((RAW / "osm" / "secours_nouvelle_aquitaine.json").read_text(encoding="utf-8"))["elements"]
    lignes = []
    for e in elements:
        if e["tags"].get("amenity") != "fire_station":
            continue
        position = e if "lat" in e else e["center"]  # un bâtiment a un centre, pas une position
        lignes.append({"caserne": e["tags"].get("name", ""), "lat": position["lat"], "lon": position["lon"]})
    return pd.DataFrame(lignes)


def main():
    communes = communes_nouvelle_aquitaine()
    casernes = casernes_osm()
    # Triées : l'ordre des éléments renvoyés par Overpass peut changer sans que les casernes changent.
    entrees = empreinte(
        (communes.sort_values("code_commune").to_csv(index=False) + casernes.sort_values(["lat", "lon"]).to_csv(index=False)).encode()
    )
    if SORTIE.exists() and EMPREINTE_ENTREES.exists() and EMPREINTE_ENTREES.read_text() == entrees:
        print("Communes et casernes inchangées depuis le dernier calcul : temps de trajet conservés.")
        return
    print(f"{len(communes)} communes, {len(casernes)} casernes")

    # Distance à vol d'oiseau approchée (degrés de longitude raccourcis par cos(latitude)).
    dlat = communes["lat"].to_numpy()[:, None] - casernes["lat"].to_numpy()[None, :]
    dlon = (communes["lon"].to_numpy()[:, None] - casernes["lon"].to_numpy()[None, :]) * np.cos(
        np.radians(communes["lat"].to_numpy())
    )[:, None]
    candidates = np.argsort(dlat**2 + dlon**2, axis=1)[:, :CANDIDATES]

    lignes = []
    for debut in range(0, len(communes), PAQUET):
        lot = communes.iloc[debut : debut + PAQUET]
        stations = sorted(set(candidates[debut : debut + PAQUET].ravel()))
        points = [*zip(casernes.loc[stations, "lon"], casernes.loc[stations, "lat"]), *zip(lot["lon"], lot["lat"])]
        coordonnees = ";".join(f"{lon:.5f},{lat:.5f}" for lon, lat in points)
        sources = ";".join(map(str, range(len(stations))))
        destinations = ";".join(map(str, range(len(stations), len(points))))
        reponse = json.loads(
            telecharger_contenu(
                f"{URL_OSRM}{coordonnees}?sources={sources}&destinations={destinations}&annotations=duration,distance"
            )
        )
        # None (pas d'itinéraire) devient l'infini pour ne jamais être retenu.
        duree = np.nan_to_num(np.array(reponse["durations"], dtype=float), nan=np.inf)
        distance = np.array(reponse["distances"], dtype=float)
        for j, code in enumerate(lot["code_commune"]):
            i = min((stations.index(c) for c in candidates[debut + j]), key=lambda k: duree[k, j])
            if np.isfinite(duree[i, j]):
                lignes.append(
                    {
                        "code_commune": code,
                        "caserne": casernes.loc[stations[i], "caserne"],
                        "km_route": round(distance[i, j] / 1000, 1),
                        "minutes": round(duree[i, j] / 60, 1),
                    }
                )
        print(f"  {min(debut + PAQUET, len(communes))}/{len(communes)} communes", flush=True)
        time.sleep(1)  # serveur de démonstration : pas plus d'une requête par seconde

    trajets = pd.DataFrame(lignes)
    sans_trajet = len(communes) - len(trajets)
    print(f"Trajet médian {trajets['minutes'].median():.0f} min, le plus long {trajets['minutes'].max():.0f} min"
          f"{f', {sans_trajet} communes sans itinéraire' if sans_trajet else ''}")

    tampon = io.StringIO()
    trajets.to_csv(tampon, index=False)
    deposer_contenu("osrm", SORTIE.name, tampon.getvalue().encode("utf-8"), URL_OSRM)
    EMPREINTE_ENTREES.write_text(entrees)


if __name__ == "__main__":
    main()
