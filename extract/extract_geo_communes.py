"""Centre et intercommunalité de chaque commune de France -> data/raw/geo/.

Source : API Découpage administratif (geo.api.gouv.fr), qui suit le COG en vigueur.
Le centre sert à placer chaque feu sur la carte (la BDIFF ne donne pas de coordonnées) et
au calcul du temps de trajet ; l'intercommunalité (EPCI) sert à regrouper les communes.

Toute la France est téléchargée (un seul appel) : le mart des feux garde la France entière
pour le benchmark. La réponse JSON est déposée telle quelle.

Les contours de la région et des départements de la carte (main/geo/) restent hors pipeline.

Usage : python extract/extract_geo_communes.py
"""

from commun import deposer_dans_raw

URL = "https://geo.api.gouv.fr/communes?fields=code,nom,codeDepartement,codeRegion,centre,epci&format=json"


def main():
    print("Centre et intercommunalité des communes (geo.api.gouv.fr)")
    deposer_dans_raw("geo", "communes.json", URL)


if __name__ == "__main__":
    main()
