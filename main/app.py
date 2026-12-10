import calendar
import json
from pathlib import Path
from urllib.parse import quote

import numpy as np
import pandas as pd
import pydeck as pdk
import streamlit as st

import tableau_de_bord
from donnees import (
    BASE,
    charger_contours,
    charger_feux,
    charger_images_apres,
    charger_jours,
    charger_secours,
    charger_vent,
)

ICI = Path(__file__).parent
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"]
# Une seule teinte, du clair au foncé, pour les zones : le rouge reste réservé aux feux.
BLEUS = ["#cde2fb", "#86b6ef", "#3987e5", "#1c5cab", "#0d366b"]
# Couche de zones : colonne, bornes des classes, unité de l'étiquette.
COUCHES = {
    "Température max": ("temperature_max", [20, 25, 30, 35], "°"),
    "Humidité min": ("humidite_min", [30, 40, 50, 60], " %"),
}
EAU = [0, 145, 199]  # points d'eau
# Vue de départ sur la Gironde (la commande vient du SDIS 33) : ses 155 km tiennent dans les 640 pixels de la carte.
# La région reste visible en dézoomant.
VUE = {"latitude": 44.88, "longitude": -0.47, "zoom": 7.7}
TYPES_EAU = {"water_tank": "citerne", "suction_point": "point d'aspiration", "fire_water_pond": "réserve d'eau"}
# Fond : mosaïque Sentinel-2 sans nuages de 2025 (EOX), sans clé. 10 m par pixel : au-delà du zoom 14, la carte agrandit
# les tuiles au lieu d'en demander. Streamlit n'accepte qu'une chaîne pour map_style : le style MapLibre passe donc
# en URL data:.
FOND_SENTINEL = "data:application/json," + quote(json.dumps({
    "version": 8,
    "sources": {"s2": {
        "type": "raster", "tileSize": 256, "maxzoom": 14,
        "attribution": "Sentinel-2 cloudless 2025 by EOX (CC BY-NC-SA 4.0)",
        "tiles": ["https://tiles.maps.eox.at/wmts/1.0.0/s2cloudless-2025_3857/default/g/{z}/{y}/{x}.jpg"],
    }},
    "layers": [{"id": "s2", "type": "raster", "source": "s2"}],
}))
# D'où vient le vent, par secteur de 45° depuis le nord.
VENANT = ["du nord", "du nord-est", "de l'est", "du sud-est", "du sud", "du sud-ouest", "de l'ouest", "du nord-ouest"]
# Feux dessinés à taille réelle à partir de ce seuil, les autres en point fixe : la légende sous la carte les reprend.
HA_TAILLE_REELLE = 1
PIXELS_FEU = 3

st.set_page_config(page_title="Saison feux 2027, SDIS 33", page_icon=":material/local_fire_department:", layout="wide")
st.html(f"<style>{(ICI / 'style.css').read_text(encoding='utf-8')}</style>")


@st.cache_data
def charger_geo(nom):
    return json.loads((ICI / "geo" / f"{nom}.geojson").read_text(encoding="utf-8"))


def voile_hors(zone):
    # Un grand rectangle percé à la forme de la zone (MultiPolygon) : tout ce qui est autour est voilé.
    cadre = [[-30, 25], [30, 25], [30, 65], [-30, 65], [-30, 25]]
    trous = [polygone[0] for polygone in zone["geometry"]["coordinates"]]
    return {"type": "Feature", "geometry": {"type": "Polygon", "coordinates": [cadre, *trous]}}


def couleur_feu(jour):
    # Orange clair en début de mois, rouge sombre en fin de mois : on suit l'évolution des feux jour après jour.
    a = (jour - 1) / 30
    return [int(229 - 107 * a), int(140 - 124 * a), int(69 - 53 * a)]


@st.cache_data
def charger_feux_carte():
    feux = charger_feux()
    feux["mois"] = feux["date_heure_alerte"].dt.month
    feux["j"] = feux["date_heure_alerte"].dt.day
    feux["date"] = feux["date_heure_alerte"].dt.strftime("%d/%m/%Y à %Hh%M")
    # Taille réelle : le rond a la surface brûlée (rayon en mètres). 67 ha font un rond de 460 m de rayon.
    feux["rayon"] = np.sqrt(feux.ha * 10_000 / np.pi)
    feux["couleur"] = [[*couleur_feu(j), 220] for j in feux.j]
    images = charger_images_apres()
    # Surface telle que la BDIFF la donne (4 décimales au plus) : arrondie à 2, un feu de quelques m² affichait « 0,0 ha ».
    # itertuples et pas iterrows : 5 fois plus rapide sur les 4 000 feux.
    feux["info"] = [
        f"{commune}\n{date}\n"
        + (f"{ha:.4f}".rstrip("0").rstrip(".").replace(".", ",") + " ha brûlés" if pd.notna(ha) else "Surface inconnue")
        + (f"\nCaserne la plus proche : {minutes:.0f} min par la route" if pd.notna(minutes) else "")
        + (f"\nImage satellite après le feu : {images[id_feu][1][8:]}/{images[id_feu][1][5:7]}" if id_feu in images else "")
        for id_feu, commune, date, ha, minutes in feux[
            ["id_feu", "nom_commune", "date", "ha", "minutes_trajet"]
        ].itertuples(index=False)
    ]
    return feux[["id_feu", "annee", "code_departement", "mois", "j", "lon", "lat", "ha", "rayon", "couleur", "info"]]


@st.cache_data
def charger_secours_carte():
    """Casernes, et points d'eau des massifs : les 50 000 poteaux incendie des bourgs seraient illisibles à cette échelle."""
    secours = charger_secours().fillna({"nom": ""})
    casernes = secours[secours["categorie"] == "caserne"]
    eau = secours[secours["type"].isin(TYPES_EAU)]
    casernes = casernes.assign(info=[f"Caserne de pompiers\n{n}".strip() for n in casernes["nom"]])
    eau = eau.assign(
        info=[f"Point d'eau : {TYPES_EAU[t]}\n{n}\n{s}".replace("\n\n", "\n") for t, n, s in zip(eau["type"], eau["nom"], eau["source"])]
    )
    return casernes[["lon", "lat", "info"]], eau[["lon", "lat", "info"]]


def classes(couche):
    """Teintes et libellés des classes d'une couche de zones."""
    _, bornes, unite = COUCHES[couche]
    libelles = [f"moins de {bornes[0]}{unite}", *[f"{a} à {b}{unite}" for a, b in zip(bornes, bornes[1:])]]
    return BLEUS, [*libelles, f"{bornes[-1]}{unite} ou plus"]


def zones(departements, valeurs, couche):
    """Départements colorés selon `valeurs` (indexées par code), et l'étiquette de la valeur au centre de chacun."""
    _, bornes, unite = COUCHES[couche]
    teintes, _ = classes(couche)
    entites, etiquettes = [], []
    for d in departements["features"]:
        valeur = valeurs.get(d["properties"]["code"])
        if valeur is None or pd.isna(valeur):
            continue  # pas de mesure ce jour-là : la zone reste vide
        teinte = teintes[int(np.digitize(valeur, bornes))]
        rvb = [int(teinte[k : k + 2], 16) for k in (1, 3, 5)]
        entites.append({**d, "properties": {**d["properties"], "couleur": [*rvb, 190]}})
        coordonnees = d["geometry"]["coordinates"]
        polygones = coordonnees if d["geometry"]["type"] == "MultiPolygon" else [coordonnees]
        contour = max((p[0] for p in polygones), key=len)
        etiquettes.append(
            {
                "position": np.mean(contour, axis=0).tolist(),
                "texte": f"{valeur:.0f}{unite}",
                # Texte blanc sur les bleus foncés, vert pin sur les clairs.
                "couleur": [255, 255, 255] if BLEUS.index(teinte) >= 2 else [29, 51, 40],
            }
        )
    return {"type": "FeatureCollection", "features": entites}, etiquettes


def legende(titre, teintes, libelles):
    cases = "".join(
        f'<span style="display:inline-flex;align-items:center;gap:.35rem;margin-right:1rem">'
        f'<span style="width:14px;height:14px;border-radius:3px;background:{t}"></span>{l}</span>'
        for t, l in zip(teintes, libelles)
    )
    st.markdown(f'<p style="font-size:.875rem;margin-bottom:.25rem">{titre} : {cases}</p>', unsafe_allow_html=True)


def a_rediger(texte):
    st.markdown(f'<p class="a-rediger">À rédiger : {texte}</p>', unsafe_allow_html=True)


st.title("Saison feux 2027", anchor=False)
st.caption(
    "Aide à la décision pour le SDIS de la Gironde : où concentrer les moyens, et à partir de quel niveau de la "
    "Météo des forêts déclencher le dispositif renforcé. Rendu le 11 décembre 2026. Prototype, chiffres à valider."
)

# L'arbre de KPI d'abord : c'est ce que lit la direction. Le code remplit les onglets dans un autre ordre (la carte
# charge les contours des départements dont le tableau de bord a besoin), ce qui ne change pas leur ordre à l'écran.
tableau, carte, presentation, mentions = st.tabs(["Tableau de bord", "Carte", "Méthode et données", "Sources et mentions"])

with carte:
    departements = charger_geo("departements-nouvelle-aquitaine")
    zones_fond, zones_texte, secours, points_feux, apres, vent = [], [], [], [], [], []
    # Base absente ou sans feu : pas de mois à proposer (mode() d'une table vide n'a pas de valeur).
    feux = charger_feux_carte() if BASE.exists() else pd.DataFrame()
    if not feux.empty:
        annee = int(feux["annee"].max())
        de_l_annee = feux[feux["annee"] == annee]
        # Par défaut, le mois qui compte le plus de départs l'année affichée, pas toutes années confondues.
        mois = st.select_slider(
            "Mois", options=list(range(1, 13)), value=int(de_l_annee.mois.mode()[0]), format_func=lambda m: MOIS[m - 1],
            help=f"Départs de feu de {annee}, la dernière année présente dans la base.",
        )
        du_mois = de_l_annee[de_l_annee.mois == mois]
        if du_mois.empty:
            st.markdown(f"Aucun départ de feu en Nouvelle-Aquitaine en {MOIS[mois - 1]} {annee}.")
        else:
            n33 = (du_mois["code_departement"] == "33").sum()
            st.markdown(
                f"**{n33} départ{'s' if n33 > 1 else ''} de feu en Gironde** en {MOIS[mois - 1]} {annee}, "
                f"sur {len(du_mois)} en Nouvelle-Aquitaine."
            )
        # Jour après jour : les feux s'accumulent depuis le 1er, ceux du jour choisi ressortent.
        gauche, droite = st.columns([3, 2])
        fin = calendar.monthrange(annee, mois)[1]
        jour = gauche.slider(
            "Jour",
            1,
            fin,
            int(du_mois.j.mode()[0]) if not du_mois.empty else 15,
            help="Déplace le curseur pour faire défiler le mois : les feux s'ajoutent jour après jour.",
        )
        couche = droite.segmented_control(
            "Zones", [*COUCHES, "Aucune"], default="Aucune",
            help="Colore chaque département selon la météo du jour choisi : moyenne des stations Météo-France du département.",
        )
        # Couches éteintes au départ : la carte s'ouvre sur les feux seuls.
        afficher = droite.pills(
            "Afficher", ["Après le feu", "Vent", "Casernes", "Points d'eau"], selection_mode="multi", default=[],
            help="Couches à superposer aux feux ; le vent est celui du jour choisi. Légende sous la carte.",
        )
        visibles = du_mois[du_mois.j <= jour].copy()
        visibles["couleur"] = [c[:3] + [255 if j == jour else 80] for c, j in zip(visibles.couleur, visibles.j)]
        du_jour = visibles[visibles.j == jour]
        n33 = (du_jour["code_departement"] == "33").sum()
        st.markdown(
            f"Le {jour}{'er' if jour == 1 else ''} {MOIS[mois - 1]} : **{n33} départ{'s' if n33 > 1 else ''} de feu "
            f"en Gironde** ({len(du_jour)} en Nouvelle-Aquitaine), {(visibles['code_departement'] == '33').sum()} en "
            "Gironde depuis le 1er."
        )
        if not visibles.empty:
            # Les teintes affichées sont celles de la carte, calculées pour quelques jours du mois choisi.
            reperes = [*range(1, fin, 10), fin]
            legende(
                "Départs de feu, selon le jour",
                [f"rgb{tuple(couleur_feu(j))}" for j in reperes],
                [f"le {j}{'er' if j == 1 else ''}" for j in reperes],
            )
        date_choisie = pd.Timestamp(annee, mois, jour)

        if couche in COUCHES:
            jours = charger_jours()
            valeurs = jours[jours["date_jour"] == date_choisie].set_index("code_departement")[COUCHES[couche][0]]
            if valeurs.dropna().empty:
                st.caption(f"Pas de donnée « {couche.lower()} » ce jour-là.")
            else:
                entites, etiquettes = zones(departements, valeurs, couche)
                zones_fond.append(pdk.Layer("GeoJsonLayer", entites, get_fill_color="properties.couleur", stroked=False))
                zones_texte.append(
                    pdk.Layer(
                        "TextLayer",
                        etiquettes,
                        get_position="position",
                        get_text="texte",
                        get_color="couleur",
                        get_size=14,
                        font_family="'sans-serif'",  # guillemets : sinon pydeck le lit comme une expression
                        font_weight=600,
                        character_set="'auto'",  # accents et « ° »
                    )
                )
                legende(couche, *classes(couche))

        # Image Sentinel-2 prise après chaque feu de Gironde affiché : un carré de 10 km où l'on voit la zone brûlée.
        if "Après le feu" in afficher:
            images = charger_images_apres()
            for id_feu in visibles.loc[visibles["code_departement"] == "33", "id_feu"]:
                if id_feu in images:
                    image, _, coins = images[id_feu]
                    # Entre apostrophes : sinon pydeck lit la chaîne comme une expression.
                    apres.append(pdk.Layer("BitmapLayer", image=f"'{image}'", bounds=coins))
            if not images:
                st.caption("Pas d'image après les feux : lance `python extract/extract_images_apres.py`.")
            else:
                # Tous les feux n'ont pas d'image : le compte évite de croire la couche vide ou complète.
                n_gironde = (visibles["code_departement"] == "33").sum()
                st.caption(
                    f"Feux de Gironde affichés : {n_gironde}, dont {len(apres)} avec une image après le feu."
                    if n_gironde else "Aucun feu de Gironde affiché, donc pas d'image après le feu."
                )
        if "Vent" in afficher:
            # Sans vitesse ou sans direction, pas de flèche possible (et round(NaN) planterait).
            du_jour_vent = charger_vent().query("date_mesure == @date_choisie").dropna(
                subset=["vent_max_ms", "direction_vent_max"]
            )
            # La flèche part dans le sens où souffle le vent : la direction dit d'où il vient. Angle de deck.gl : sens
            # inverse des aiguilles d'une montre, et « ↑ » pointe au nord.
            du_jour_vent = du_jour_vent.assign(
                fleche="↑",
                angle=-(du_jour_vent["direction_vent_max"] + 180),
                taille=14 + 2 * du_jour_vent["vent_max_ms"],
                info=[
                    f"Station {n.title()}\nVent le plus fort du jour : {f * 3.6:.0f} km/h, venant "
                    f"{VENANT[round(d / 45) % 8]}"
                    for n, f, d in zip(
                        du_jour_vent["nom_station"], du_jour_vent["vent_max_ms"], du_jour_vent["direction_vent_max"]
                    )
                ],
            )
            vent.append(
                pdk.Layer(
                    "TextLayer", du_jour_vent, get_position=["lon", "lat"], get_text="fleche", get_angle="angle",
                    get_size="taille", get_color=[255, 255, 255], font_settings={"sdf": True}, outline_width=3,
                    outline_color=[29, 51, 40], character_set="'auto'", pickable=True,
                )
            )
            if du_jour_vent.empty:
                st.caption("Pas de mesure du vent ce jour-là.")
        casernes, points_eau = charger_secours_carte()
        if "Points d'eau" in afficher:
            secours.append(
                pdk.Layer(
                    "ScatterplotLayer", points_eau, get_position=["lon", "lat"], get_radius=1.8,
                    radius_units="'pixels'", get_fill_color=EAU, pickable=True,
                )
            )
        if "Casernes" in afficher:
            secours.append(
                pdk.Layer(
                    "ScatterplotLayer", casernes, get_position=["lon", "lat"], get_radius=2.5,
                    radius_units="'pixels'", get_fill_color=[255, 255, 255], stroked=True,
                    get_line_color=[29, 51, 40], line_width_min_pixels=1, pickable=True,
                )
            )
        # Feux au contour satellite fiable : la surface brûlée réelle, à son vrai emplacement, à la place du rond.
        # Le trait de 2 pixels la garde visible quand on dézoome.
        contours = charger_contours()
        avec_contour = visibles["id_feu"].isin(contours.keys())
        surfaces = [
            {"type": "Feature", "geometry": contours[n], "properties": {"couleur": c}, "info": i}
            for n, c, i in visibles.loc[avec_contour, ["id_feu", "couleur", "info"]].itertuples(index=False)
        ]
        # Autres feux de 1 ha ou plus à l'échelle de la carte, sans plafond : ils grossissent quand on zoome et gardent
        # leur emprise sur le terrain. Les plus petits (et ceux sans surface) restent un point fixe de 3 pixels, par-dessus.
        grands = (visibles["ha"] >= HA_TAILLE_REELLE) & ~avec_contour
        petits = ~(visibles["ha"] >= HA_TAILLE_REELLE)
        style_feu = dict(
            get_position=["lon", "lat"], get_fill_color="couleur", stroked=True, get_line_color=[255, 255, 255],
            line_width_min_pixels=0.5, pickable=True,
        )
        points_feux += [
            pdk.Layer(
                "GeoJsonLayer", surfaces, get_fill_color="properties.couleur", get_line_color="properties.couleur",
                line_width_min_pixels=2, pickable=True,
            ),
            pdk.Layer(
                "ScatterplotLayer", visibles[grands], get_radius="rayon",
                radius_units="'meters'",  # guillemets internes : sinon pydeck lit « meters » comme une expression
                radius_min_pixels=PIXELS_FEU,  # dézoomé au-delà de la vue de départ, ils restent visibles
                **style_feu,
            ),
            pdk.Layer("ScatterplotLayer", visibles[petits], get_radius=PIXELS_FEU, radius_units="'pixels'", **style_feu),
        ]
    else:
        st.info("Pour afficher les départs de feu, construis la base : voir « Lancer le pipeline » dans README.md.")

    region = charger_geo("region-nouvelle-aquitaine")
    fond, trait = [16, 24, 20], [255, 255, 255]  # sur la photo : voile sombre autour de la Gironde, contours blancs
    # Contours blancs, pas rouges : le rouge est réservé aux données (feux, danger élevé).
    # La Gironde en avant (la commande vient du SDIS 33) : un voile sombre, posé tout en haut, estompe les autres
    # départements avec leurs feux ; il n'est pas cliquable, les infobulles passent à travers.
    gironde = [d for d in departements["features"] if d["properties"]["code"] == "33"]
    autres = [d for d in departements["features"] if d["properties"]["code"] != "33"]
    st.pydeck_chart(
        pdk.Deck(
            layers=[  # de bas en haut
                *apres,
                pdk.Layer("GeoJsonLayer", voile_hors(region), get_fill_color=[*fond, 215]),
                *zones_fond,
                *secours,
                *zones_texte,
                pdk.Layer("GeoJsonLayer", departements, filled=False, get_line_color=[*trait, 140], line_width_min_pixels=1),
                pdk.Layer("GeoJsonLayer", region, filled=False, get_line_color=trait, line_width_min_pixels=2),
                *points_feux,
                *vent,
                pdk.Layer("GeoJsonLayer", autres, get_fill_color=[*fond, 120], stroked=False),
                pdk.Layer("GeoJsonLayer", gironde, filled=False, get_line_color=trait, line_width_min_pixels=3),
            ],
            initial_view_state=pdk.ViewState(**VUE, min_zoom=5),
            map_provider="carto",
            map_style=FOND_SENTINEL,
            # Infobulle en texte simple : les retours à la ligne passent, et aucun nom venu d'un fichier n'est lu comme du HTML.
            tooltip={
                "text": "{info}",
                "style": {"backgroundColor": "#1d3328", "color": "#f3f4f0", "fontFamily": "sans-serif"},
            },
        ),
        height=640,
    )
    st.caption(
        "La Gironde est mise en avant, les autres départements sont estompés. "
        "Points orange à rouges : départs de feu, placés au centre de la surface brûlée quand on a leur contour, sinon au "
        f"centre de leur commune (la BDIFF ne donne pas l'emplacement exact). Les feux de {HA_TAILLE_REELLE} ha ou plus sont à taille réelle : le rond a la surface brûlée, ou le contour vu par satellite "
        "quand on l'a (le nôtre tracé sur Sentinel-2 s'il est fiable, sinon celui d'EFFIS), à son vrai emplacement. "
        f"Zoome pour les voir, dézoomés ils restent un point de {PIXELS_FEU} pixels. "
        "Leur couleur va de "
        "l'orange clair (début du mois) au "
        "rouge sombre (fin du mois). Les feux du jour choisi sont pleins, ceux des jours précédents estompés."
    )
    st.caption(
        "Bouton « Après le feu » : pour les feux de Gironde affichés qui en ont une (le compte s'affiche au-dessus de la carte), l'image Sentinel-2 prise après le feu, autour du centre de sa commune (date au survol du feu) ; la zone brûlée y apparaît en brun sombre. "
        "Flèches blanches : vent le plus fort du jour mesuré par les stations Météo-France, dans le sens où il souffle ; plus la flèche est grande, plus il est fort (vitesse au survol). "
        "Ronds blancs cerclés de vert : casernes de pompiers. Points bleus : points d'eau des massifs (citernes, réserves, "
        "points d'aspiration), sans les poteaux incendie des bourgs. Le temps de trajet affiché au survol "
        "d'un feu est calculé en voiture depuis la caserne la plus proche : ce n'est pas le délai d'intervention réel, "
        "qui compte aussi l'alerte et le départ. Sources : BDIFF (https://bdiff.agriculture.gouv.fr), IGN, Météo-France, "
        "OpenStreetMap, OSRM, INSEE, geo.api.gouv.fr, france-geojson. Fond : Sentinel-2 cloudless 2025 by EOX (Contains modified Copernicus Sentinel data 2025), CC BY-NC-SA 4.0 ; une mosaïque de l'année sans nuages, où les feux de l'été n'apparaissent pas toujours. "
        "Contours des feux : contient des données Copernicus Sentinel modifiées (2025) ; "
        "EFFIS © Union européenne (CC BY 4.0), contours rattachés par nous aux feux de la BDIFF. "
        "Licences et mentions : onglet « Sources et mentions »."
    )

with presentation:
    st.header("La commande")
    st.markdown(
        "Le SDIS 33 ne peut pas couvrir tout le département tout l'été. Il doit choisir où concentrer "
        "ses moyens et à partir de quel niveau de la Météo des forêts déclencher le dispositif renforcé. "
        "Rendu à la direction le 11 décembre."
    )
    # Chiffres de cet onglet calculés sur la base à chaque lancement (tables en cache, déjà lues par la carte) :
    # ils suivent les données quand le pipeline est relancé.
    feux_na = charger_feux() if BASE.exists() else pd.DataFrame()
    st.header("Contexte")
    if not feux_na.empty:
        niveaux = charger_jours().dropna(subset=["niveau_danger"])
        st.markdown(
            "La **Météo des forêts** de Météo-France prévoit la veille un niveau de danger de feu par département, de 1 "
            "(faible) à 4 (très élevé), en saison seulement. Un seul niveau vaut pour toute la Gironde. Jours où le "
            "niveau prévu en Gironde a atteint chaque seuil :\n\n"
            "| Été | Période | Jours avec un niveau | Niveau 2 ou plus | Niveau 3 ou plus | Niveau 4 |\n"
            "|---|---|---|---|---|---|\n"
            + "".join(
                f"| {a} | du {j['date_jour'].min():%d/%m} au {j['date_jour'].max():%d/%m} | {len(j)} | "
                f"{(j['niveau_danger'] >= 2).sum()} | {(j['niveau_danger'] >= 3).sum()} | {(j['niveau_danger'] == 4).sum()} |\n"
                for a, j in niveaux[niveaux["code_departement"] == "33"].groupby("annee")
            )
        )
    a_rediger(
        "les feux de l'été 2026"
        + (f" (les données de feux s'arrêtent en {feux_na['annee'].max()})" if not feux_na.empty else "")
        + ", les moyens actuels du SDIS 33, ce qui entre dans le calcul du niveau de la Météo des forêts."
    )
    st.header("Les données")
    st.markdown(
        "- **Départs de feu** : BDIFF, départements de Nouvelle-Aquitaine. Commune, date de l'alerte, surface brûlée "
        "par type de végétation, cause, bâtiments détruits.\n"
        "- **Seuil actuel** : archives de la Météo des forêts (Météo-France), niveau de danger prévu la veille pour "
        "chaque département, en saison seulement.\n"
        "- **Météo** : température maximale et humidité minimale du jour, moyennées par département sur les stations "
        "Météo-France qui ont mesuré au moins 90 % des jours ; vent le plus fort du jour par station (carte).\n"
        "- **Moyens** : casernes et points d'eau d'OpenStreetMap ; temps de trajet par la route calculé avec OSRM. Les "
        "points d'eau publiés par les SDIS de Charente, Dordogne, Pyrénées-Atlantiques et Vienne s'ajoutent à ceux d'OpenStreetMap, sur la "
        "carte et dans les distances ; ceux du SDIS de la Gironde n'y sont pas.\n"
        "- **Massifs** : approchés par l'intercommunalité de chaque commune (geo.api.gouv.fr), faute de la liste des "
        "massifs DFCI.\n"
        "- **Contours des feux** : tracés par nous sur les images Sentinel-2 (avant et après l'alerte), gardés s'ils "
        "sont fiables ; sinon ceux d'EFFIS (Copernicus)."
    )
    if not feux_na.empty:
        texte = (
            f"**Dans la base** : {f'{len(feux_na):,}'.replace(',', ' ')} départs de feu de {feux_na['annee'].min()} à "
            f"{feux_na['annee'].max()}, dans {feux_na['code_departement'].nunique()} départements. Surface estimée pour "
            f"{100 * (feux_na['precision_surfaces'] == 'estimées').mean():.0f} % des feux, mesurée pour "
            f"{100 * (feux_na['precision_surfaces'] == 'mesurées').mean():.0f} %, non précisée pour les autres."
        )
        if not niveaux.empty:
            texte += f" Niveau de la Météo des forêts de {niveaux['annee'].min()} à {niveaux['annee'].max()}."
        feux_1ha = feux_na[feux_na["ha"] >= 1]
        a_contour = feux_1ha["id_feu"].isin(charger_contours().keys())
        if a_contour.any():
            annees_contours = sorted(feux_1ha.loc[a_contour, "annee"].unique())
            derniere = feux_1ha["annee"] == annees_contours[-1]
            texte += (
                f" Contours pour les feux de {', '.join(map(str, annees_contours))} ; en {annees_contours[-1]}, "
                f"{(a_contour & derniere).sum()} des {derniere.sum()} feux de 1 ha ou plus en ont un, dont "
                f"{(a_contour & derniere & (feux_1ha['code_departement'] == '33')).sum()} en Gironde."
            )
        st.markdown(texte)
    st.markdown(
        "**Limites** : un feu sans contour est placé au centre de sa commune ; les surfaces sont plus souvent "
        "estimées que mesurées ; OpenStreetMap est incomplet en forêt ; le temps de trajet n'est pas le délai "
        "d'intervention réel. Licences et mentions dans l'onglet « Sources et mentions »."
    )
    st.header("La méthode")
    st.markdown(
        "1. Chaque départ de feu est rattaché à **un département et un jour**.\n"
        "2. Pour chaque jour et chaque département, on compte les **départs de feu** et les **hectares brûlés**.\n"
        "3. On compare ces jours selon le **niveau de la Météo des forêts** prévu la veille (le seuil actuel), puis "
        "selon la **température** et l'**humidité** du jour (la matière du nouveau seuil).\n"
        "4. On divise par le **nombre de jours** de chaque catégorie : sans cela, les catégories fréquentes "
        "paraîtraient plus dangereuses.\n"
        "5. Pour chaque niveau de danger, chaque massif, chaque tranche de temps de trajet depuis la caserne et de "
        "distance au point d'eau, on calcule aussi la **part des départs qui atteignent 1 ha** : l'objectif est "
        "d'arrêter chaque départ avant.\n\n"
        f"**Garde-fous** : une catégorie vue moins de {tableau_de_bord.JOURS_MINI} jours n'entre pas dans les moyennes "
        "par jour ; un écart "
        f"calculé sur moins de {tableau_de_bord.FEUX_MINI} feux est signalé « à confirmer ». Chaque KPI est affiché "
        "avec son niveau de confiance et ses limites. Un lien entre deux mesures ne prouve pas que l'une cause l'autre."
    )
    st.header("L'équipe")
    st.markdown("Projet « Allumez le feu » : Elias, Ismaël, Hoa, Melissa et Rim.")

with mentions:
    # Version lecteur de SOURCES.md : mettre les deux à jour ensemble.
    st.header("Sources des données")
    st.markdown(
        "| Donnée | Source | Producteur | Licence |\n|---|---|---|---|\n"
        "| Départs de feu : commune, date, surface, cause, dégâts | [BDIFF](https://bdiff.agriculture.gouv.fr) | "
        "Ministère chargé de l'agriculture, application gérée par l'IGN | Pas de licence ouverte "
        "([mentions légales du site](https://bdiff.agriculture.gouv.fr/mentions-legales), section 7) : citer la source, "
        "pas d'usage commercial ni publicitaire |\n"
        "| Niveau de danger prévu la veille | [Archives de la Météo des forêts]"
        "(https://www.data.gouv.fr/datasets/archives-de-la-meteo-des-forets) | Météo-France | Licence Ouverte 2.0 |\n"
        "| Température maximale, humidité minimale, vent le plus fort du jour | [Données climatologiques quotidiennes]"
        "(https://www.data.gouv.fr/datasets/donnees-climatologiques-de-base-quotidiennes) | Météo-France | "
        "Licence Ouverte 2.0 |\n"
        "| Casernes, points d'eau | [OpenStreetMap](https://www.openstreetmap.org/copyright) | Contributeurs "
        "OpenStreetMap | ODbL |\n"
        "| Points d'eau de Charente, Dordogne, Pyrénées-Atlantiques et Vienne | [PIGMA](https://www.pigma.org) | "
        "SDIS 16, 24, 64 et 86 | Publiés en accès libre ; licence à vérifier |\n"
        "| Temps de trajet par la route | [OSRM](https://project-osrm.org) | Projet OSRM, routes OpenStreetMap | ODbL |\n"
        "| Communes, départements, régions et fusions de communes | [Code officiel géographique]"
        "(https://www.data.gouv.fr/datasets/code-officiel-geographique-1) | INSEE | Licence Ouverte 2.0 |\n"
        "| Centre des communes et intercommunalités | [API Découpage administratif](https://geo.api.gouv.fr) | État, "
        "INSEE, IGN | Licence Ouverte, à vérifier |\n"
        "| Contours de la région et des départements | [france-geojson](https://github.com/gregoiredavid/france-geojson) "
        "| Grégoire David, d'après l'IGN | À vérifier |\n"
        "| Contours des feux, tracés par nous | [Sentinel-2 niveau 2A](https://earth-search.aws.element84.com/v1) | "
        "Copernicus (Commission européenne, ESA) | Libre, mention obligatoire |\n"
        "| Contours des feux, quand le nôtre n'est pas fiable | [EFFIS](https://forest-fire.emergency.copernicus.eu)"
        " | Copernicus, JRC (Commission européenne) | CC BY 4.0 |\n"
        "| Images après les feux | [Sentinel-2 niveau 2A](https://earth-search.aws.element84.com/v1) | "
        "Copernicus (Commission européenne, ESA) | Libre, mention obligatoire |\n"
        "| Fond de carte : mosaïque Sentinel-2 sans nuages 2025 | [EOX](https://cloudless.eox.at) | "
        "EOX IT Services, données Copernicus Sentinel | CC BY-NC-SA 4.0 (usage non commercial) |"
    )
    st.header("Mentions à reproduire")
    annees_s2 = sorted({date[:4] for _, date, _ in charger_images_apres().values()})
    st.markdown("À reprendre avec toute copie d'un chiffre, d'un graphique ou de la carte (rapport, diaporama).")
    st.code(
        "Départs de feu : BDIFF, https://bdiff.agriculture.gouv.fr. Droits de reproduction réservés et strictement limités.\n"
        "Météo des forêts et données climatologiques : Météo-France, Licence Ouverte 2.0.\n"
        "Casernes et points d'eau : © les contributeurs d'OpenStreetMap, licence ODbL. Temps de trajet calculés avec OSRM.\n"
        "Points d'eau : SDIS de la Charente, de la Dordogne, des Pyrénées-Atlantiques et de la Vienne, publiés sur PIGMA.\n"
        "Communes : Code officiel géographique, INSEE, Licence Ouverte 2.0 ; geo.api.gouv.fr (INSEE, IGN). "
        "Contours : france-geojson, d'après l'IGN.\n"
        # Années des images Sentinel-2 chargées : une image après chaque feu dont on a cherché le contour.
        + (f"Contient des données Copernicus Sentinel modifiées ({', '.join(annees_s2)}).\n" if annees_s2 else "")
        + "Contours EFFIS : © Union européenne, CC BY 4.0 ; modifiés : rattachés par nous aux feux de la BDIFF.\n"
        "Fond de carte : Sentinel-2 cloudless 2025 by EOX IT Services GmbH (Contains modified Copernicus Sentinel data 2025), CC BY-NC-SA 4.0.",
        language=None,
        wrap_lines=True,
    )
    st.header("À propos de ce tableau de bord")
    st.markdown(
        "- **Projet étudiant** « Allumez le feu », réalisé pour le SDIS de la Gironde. Ce n'est pas une publication "
        "officielle du SDIS 33 ni des producteurs des données.\n"
        "- **Prototype** : les chiffres sont à valider avant toute décision.\n"
        "- **Pas d'usage commercial** : les conditions de la BDIFF et la licence du fond de carte (EOX, CC BY-NC-SA) "
        "l'excluent.\n"
        "- **Données transformées** : feux placés au centre de leur commune ou de leur contour, moyennes par département, contours "
        "tracés ou rattachés par nous. Les erreurs de traitement sont les nôtres, pas celles des producteurs."
    )

with tableau:
    tableau_de_bord.afficher({d["properties"]["code"]: d["properties"]["nom"] for d in departements["features"]})
