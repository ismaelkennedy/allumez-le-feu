"""Tableau de bord décisionnel. En tête, l'arbre des KPI du projet (KPI.pdf) : le KPI de décision et son contexte,
les 4 KPI de pilotage et leurs indicateurs opérationnels. Ensuite, des analyses qui répondent à la problématique :
dans quels massifs de pins de Gironde et à quel niveau de danger un départ de feu risque de devenir géant, et comment
le SDIS 33 peut adapter son intervention et sa prévention pour l'arrêter avant 1 hectare.

La section « Niveau de danger » montre ce que vaut le seuil actuel (Météo des forêts), puis la grille de température
et d'humidité aide à le redéfinir.
"""

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from donnees import (
    FEUX,
    charger_feux,
    charger_meteo_departements,
    charger_meteo_des_forets,
    charger_pei,
    charger_secours,
    charger_trajets,
    km_au_plus_proche,
)

ROUGE, GRIS = "#b71c1c", "#b9c0b7"  # rouge réservé à ce qu'on veut faire ressortir, le reste en gris
NIVEAUX = {1: "1 faible", 2: "2 modéré", 3: "3 élevé", 4: "4 très élevé"}  # échelle de la Météo des forêts
DISTANCES = ([0, 2, 5, np.inf], ["moins de 2 km", "2 à 5 km", "5 km ou plus"])
TRAJETS = ([0, 10, 20, np.inf], ["moins de 10 min", "10 à 20 min", "20 min ou plus"])
HEURES = ([0, 6, 10, 13, 18, 22, 24], ["0 h à 6 h", "6 h à 10 h", "10 h à 13 h", "13 h à 18 h", "18 h à 22 h", "22 h à 24 h"])
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
TEMPERATURES = ([-np.inf, 20, 25, 30, 35, np.inf], ["moins de 20°", "20 à 25°", "25 à 30°", "30 à 35°", "35° ou plus"])
HUMIDITES = ([0, 30, 40, 50, 60, np.inf], ["moins de 30 %", "30 à 40 %", "40 à 50 %", "50 à 60 %", "60 % ou plus"])
JOURS_MINI = 10  # en dessous, une case de la grille météo (ou un niveau) n'a pas assez de jours pour un taux fiable
FEUX_MINI = 30  # en dessous, un pourcentage calculé sur ces feux est fragile


def fr(x, decimales=0):
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def pc(part, decimales=0):
    return f"{fr(100 * part, decimales)} %"  # espace insécable : « 52 % » ne se coupe pas en fin de ligne


@st.cache_data
def preparer(feux, secours, trajets, pei):
    feux = feux.assign(AAAAMMJJ=feux["Date de première alerte"].dt.strftime("%Y%m%d").astype(int))
    if secours is not None:
        # Points d'eau d'OpenStreetMap et ceux des SDIS 16, 24 et 86 : un point en double ne change pas le plus proche.
        eau = pd.concat([secours[secours["categorie"] == "point d'eau"], pei])  # pei à None : ignoré
        lat, lon = feux["lat"].to_numpy(), feux["lon"].to_numpy()
        feux["km_eau"] = km_au_plus_proche(lat, lon, eau)
        feux["km_eau_massif"] = km_au_plus_proche(lat, lon, eau[eau["type"] != "fire_hydrant"])
    if trajets is not None:
        feux = feux.merge(trajets[["Code INSEE", "minutes"]], on="Code INSEE", how="left")
    return feux


def barres(valeurs, titre, *, rouges=(), horizontal=False, ordonne=False, format_valeur=",.0f", nom_valeur=""):
    """Barres grises, en rouge les catégories `rouges` ; axe des valeurs à partir de zéro.

    `valeurs` est une Series : l'index donne les catégories, dans l'ordre si `ordonne`, sinon triées par valeur.
    """
    st.markdown(f"**{titre}**")
    df = valeurs.rename_axis("categorie").reset_index(name="valeur")
    df["couleur"] = np.where(df["categorie"].isin(rouges), ROUGE, GRIS)
    axe_cat, axe_val = (alt.Y, alt.X) if horizontal else (alt.X, alt.Y)
    tri = list(df["categorie"]) if ordonne else ("-x" if horizontal else "-y")
    graphe = (
        alt.Chart(df)
        .mark_bar()
        .encode(
            # En vertical, Vega masque les étiquettes qui se chevauchent ; en horizontal, toutes restent lisibles.
            axe_cat("categorie:N", sort=tri, title=None, axis=alt.Axis(labelAngle=0, labelLimit=220, labelOverlap=not horizontal)),
            axe_val("valeur:Q", title=nom_valeur, axis=alt.Axis(format=format_valeur, tickCount=6)),
            color=alt.Color("couleur:N", scale=None),
            tooltip=[
                alt.Tooltip("categorie:N", title=" "),
                alt.Tooltip("valeur:Q", title=nom_valeur, format=format_valeur),
            ],
        )
        .properties(height=max(220, 32 * len(df)) if horizontal else 240)
    )
    st.altair_chart(graphe, width="stretch", alt=f"Graphique en barres : {titre}")


def part_au_dessus(feux, colonne, tranches, lieu, selon):
    """Part des feux de 1 ha ou plus par tranche de `colonne`, le message qui compare la dernière tranche à la
    première, et la barre à mettre en rouge : aucune si l'une des deux a moins de FEUX_MINI feux.

    `lieu` place une tranche dans la phrase (« à {t} de la caserne ») ; `selon` nomme le critère dans le titre par défaut.
    """
    bornes, libelles = tranches
    groupes = (feux["ha"] >= 1).groupby(pd.cut(feux[colonne], bornes, right=False, labels=libelles), observed=False)
    parts, effectifs = groupes.mean().dropna(), groupes.size()
    message, fiable = f"Part des feux de 1 ha ou plus selon {selon}", False
    if len(parts) >= 2:
        premiere, derniere = parts.index[0], parts.index[-1]
        debut = lieu.format(t=derniere)
        message = (
            f"{debut[0].upper()}{debut[1:]}, {pc(parts.iloc[-1])} des feux atteignent 1 ha, "
            f"contre {pc(parts.iloc[0])} {lieu.format(t=premiere)}"
        )
        petite = min(premiere, derniere, key=lambda t: effectifs[t])
        fiable = effectifs[petite] >= FEUX_MINI
        if not fiable:
            message += f" (seulement {effectifs[petite]} feux {lieu.format(t=petite)} : à confirmer)"
    parts.index = [f"{t} ({effectifs[t]} feux)" for t in parts.index]
    return parts, message, [parts.index[-1]] if fiable else []


# Un feu de 1 ha pile compte comme atteignant 1 ha ; la tranche du milieu, vide, est écartée.
assert part_au_dessus(pd.DataFrame({"ha": [1.0, 0.5, 3.0], "km": [1, 1, 6]}), "km", DISTANCES, "à {t}", "")[0].tolist() == [0.5, 1]


def jours_avec_feux(jours, feux, codes):
    """Jours-départements de `jours` pris sur le territoire et l'année des feux, avec leurs départs et hectares brûlés."""
    jours = jours[jours["Département"].isin(codes) & (jours["AAAAMMJJ"] // 10000 == feux["Année"].iloc[0])]
    par_jour = feux.groupby(["Département", "AAAAMMJJ"]).agg(n=("id", "size"), ha=("ha", "sum")).reset_index()
    return jours.merge(par_jour, on=["Département", "AAAAMMJJ"], how="left").fillna({"n": 0, "ha": 0})


def par_niveau(feux, mdf, codes):
    """Départs de feu et hectares brûlés par jour, selon le niveau de la Météo des forêts prévu la veille.

    Les niveaux vus moins de JOURS_MINI jours sont écartés ; l'index donne le niveau et son nombre de jours.
    """
    jours = jours_avec_feux(mdf, feux, codes)
    niveaux = jours.groupby("niveau").agg(jours=("n", "size"), departs=("n", "mean"), surface=("ha", "mean")).reset_index()
    niveaux = niveaux[niveaux["jours"] >= JOURS_MINI]
    return niveaux.set_index(pd.Index([f"{NIVEAUX.get(n, n)} ({j} jours)" for n, j in zip(niveaux["niveau"], niveaux["jours"])]))


# 10 jours au niveau 1 sans feu, puis 10 jours au niveau 2 avec un feu de 2 ha par jour.
assert par_niveau(
    pd.DataFrame({"id": range(10), "Département": "33", "Année": 2025, "AAAAMMJJ": range(20250611, 20250621), "ha": 2.0}),
    pd.DataFrame({"Département": "33", "AAAAMMJJ": range(20250601, 20250621), "niveau": [1] * 10 + [2] * 10}),
    ["33"],
)[["departs", "surface"]].values.tolist() == [[0, 0], [1, 2]]


def kpi_decision(feux, mdf, codes):
    """KPI de décision (fiche 1) : surface brûlée de juin à septembre, jours de danger élevé ou très élevé (niveau 3
    ou plus de la Météo des forêts) et départs de feu ces jours-là. None si aucun niveau n'est publié.

    Les jours sans niveau publié sont exclus, avec leurs feux ; sur la région, on compte des jours-départements.
    """
    jours = jours_avec_feux(mdf, feux, codes)
    jours = jours[(jours["AAAAMMJJ"] // 100 % 100).between(6, 9)]
    if jours.empty:
        return None
    eleves = jours[jours["niveau"] >= 3]
    return jours["ha"].sum(), len(eleves), eleves["n"].sum()


# 10 feux de 2 ha en juin, dont 5 les jours de niveau 3 ; mai (hors saison) et le 25 juin (sans niveau) ne comptent pas.
assert kpi_decision(
    pd.DataFrame({"id": range(12), "Département": "33", "Année": 2025, "ha": 2.0,
                  "AAAAMMJJ": [*range(20250611, 20250621), 20250515, 20250625]}),
    pd.DataFrame({"Département": "33", "AAAAMMJJ": [*range(20250611, 20250621), 20250515], "niveau": [1] * 5 + [3] * 5 + [4]}),
    ["33"],
) == (20, 5, 5)


def grille_meteo(feux, meteo, codes):
    """Départs de feu et surface brûlée par jour, selon la température et l'humidité du jour dans le département."""
    jours = jours_avec_feux(meteo.dropna(subset=["TX", "UN"]), feux, codes)
    jours["temperature"] = pd.cut(jours["TX"], TEMPERATURES[0], right=False, labels=TEMPERATURES[1])
    jours["humidite"] = pd.cut(jours["UN"], HUMIDITES[0], right=False, labels=HUMIDITES[1])
    grille = jours.groupby(["temperature", "humidite"], observed=False).agg(jours=("n", "size"), n=("n", "sum"), ha=("ha", "sum"))
    grille = grille.reset_index()
    fiable = grille["jours"] >= JOURS_MINI
    grille["departs"] = np.where(fiable, grille["n"] / grille["jours"].clip(lower=1), np.nan)
    grille["surface"] = np.where(fiable, grille["ha"] / grille["jours"].clip(lower=1), np.nan)
    return grille, jours["n"].sum() / max(len(jours), 1), jours["ha"].sum() / max(len(jours), 1)


def carte_chaleur(grille, colonne, titre, nom_valeur, format_valeur):
    st.markdown(f"**{titre}**")
    # Domaines fixés : la grille garde toutes ses lignes et colonnes, même quand des cases sont vides.
    # Espace entre les cases plutôt qu'un contour blanc : le fond du thème (clair ou sombre) passe entre elles.
    base = alt.Chart(grille).transform_filter(f"isValid(datum.{colonne})").encode(
        alt.X("humidite:O", scale=alt.Scale(domain=HUMIDITES[1], paddingInner=0.04), title="Humidité min",
              axis=alt.Axis(labelAngle=0, labelOverlap=False, labelExpr="replace(datum.label, 'moins de ', '< ')")),
        alt.Y("temperature:O", scale=alt.Scale(domain=TEMPERATURES[1][::-1], paddingInner=0.06), title="Température max",
              axis=alt.Axis(labelOverlap=False)),
    )
    cases = base.mark_rect(cornerRadius=3).encode(
        alt.Color(f"{colonne}:Q", scale=alt.Scale(scheme="reds", zero=True), title=nom_valeur, legend=None),
        tooltip=[
            alt.Tooltip("temperature:O", title="Température"),
            alt.Tooltip("humidite:O", title="Humidité"),
            alt.Tooltip(f"{colonne}:Q", title=nom_valeur, format=format_valeur),
            alt.Tooltip("jours:Q", title="Jours-départements"),
        ],
    )
    # La valeur est écrite dans chaque case : la lecture ne dépend pas que de la couleur.
    textes = base.mark_text(fontSize=12).encode(
        alt.Text(f"{colonne}:Q", format=format_valeur),
        color=alt.condition(f"datum.{colonne} > {grille[colonne].max() / 2}", alt.value("white"), alt.value("#1d3328")),
    )
    st.altair_chart((cases + textes).properties(height=300), width="stretch", alt=f"Grille : {titre}")


def afficher(noms_departements):
    st.markdown(
        "Dans les forêts de pins de Gironde, très fréquentées l'été, **dans quels massifs** et **à quel niveau de "
        "danger** un départ de feu risque-t-il le plus de devenir géant, et comment le SDIS 33 peut-il adapter son "
        "**intervention** et sa **prévention** pour l'arrêter **avant 1 hectare** ?"
    )
    if not FEUX.exists():
        st.info("Ajoute l'export BDIFF dans data/Incendies.csv (voir sources/README.md).")
        return
    secours, trajets = charger_secours(), charger_trajets()
    feux = preparer(charger_feux(), secours, trajets, charger_pei())

    gauche, milieu, _ = st.columns([2, 1, 1], vertical_alignment="bottom")
    territoires = ["NA", *noms_departements]
    territoire = gauche.selectbox(
        "Territoire",
        territoires,
        index=territoires.index("33") if "33" in territoires else 0,
        format_func=lambda c: noms_departements.get(c, "Nouvelle-Aquitaine"),
        help="La Gironde par défaut : la commande vient du SDIS 33. La région sert à comparer.",
    )
    annee = milieu.selectbox("Année", sorted(feux["Année"].unique(), reverse=True), help="Années de l'export BDIFF.")
    codes = list(noms_departements) if territoire == "NA" else [territoire]
    feux = feux[feux["Département"].isin(codes) & (feux["Année"] == annee)]
    sans_surface = feux["ha"].isna().sum()
    feux = feux.dropna(subset=["ha"])  # fiches 1 et 2 : feux sans surface exclus, comptés à part
    if feux.empty:
        st.info("Aucun départ de feu sur ce territoire cette année-là dans l'export BDIFF.")
        return
    if len(feux) < FEUX_MINI:
        st.warning(f"Seulement {len(feux)} départs de feu : les pourcentages sont fragiles.")
    estimees = (feux["Précision des surfaces"] == "Estimées").mean()

    # ---- Arbre des KPI (KPI.pdf) : décision, puis pilotage, puis opérationnels -----------------
    st.header("Arbre des KPI", anchor=False)

    # KPI de décision (Q3, fiche 1) et ses deux indicateurs de contexte.
    st.subheader("KPI de décision : surface brûlée rapportée à la météo", anchor=False)
    st.caption("Q3. Les dégâts diminuent-ils réellement, à météo égale ?")
    mdf = charger_meteo_des_forets()
    decision = kpi_decision(feux, mdf, codes) if mdf is not None else None
    surface, jours_eleves, departs_eleves = decision or (0, 0, 0)
    jours = "jours-départements" if territoire == "NA" else "jours"
    with st.container(border=True):
        if decision is None:
            st.info(
                f"Pas de niveau de la Météo des forêts pour {annee} : lance "
                f"`python sources/telecharger_meteo_des_forets.py {annee}` (archives depuis juin 2024)."
            )
        colonnes = st.columns(3)
        colonnes[0].metric(
            "Surface brûlée par jour de danger élevé",
            f"{fr(surface / jours_eleves, 1)} ha" if jours_eleves else "—",
            help="Fiche 1 : surface brûlée de juin à septembre ÷ nombre de jours où la Météo des forêts prévoyait "
            "un danger élevé ou très élevé (niveau 3 ou 4). Si ce chiffre baisse d'une saison à l'autre, les dégâts "
            "diminuent vraiment, et pas seulement parce que l'été a été moins sec.",
        )
        colonnes[1].metric("Surface brûlée de juin à septembre", f"{fr(surface)} ha" if decision else "—")
        colonnes[2].metric(
            f"{jours.capitalize()} de danger élevé ou très élevé",
            fr(jours_eleves) if decision else "—",
            help="Niveau 3 ou 4 de la Météo des forêts, prévu la veille. Sur la région, un jour compte une fois par "
            "département.",
        )
        st.markdown("**Contexte** (ne se pilote pas, mais explique le KPI de décision)")
        colonnes = st.columns(3)
        colonnes[0].metric("Nombre de départs de feu", fr(len(feux)), help="Sur l'année civile.")
        colonnes[1].metric(
            "Feux par jour de danger élevé",
            fr(departs_eleves / jours_eleves, 1) if jours_eleves else "—",
            help="Départs de feu les jours de niveau 3 ou 4, divisés par le nombre de ces jours.",
        )
        st.caption(
            "Jours sans niveau publié exclus, avec leurs feux. "
            + (f"Seulement {fr(jours_eleves)} {jours} de danger élevé : ratio fragile, à suivre sur plusieurs saisons. "
               if decision and jours_eleves < JOURS_MINI else "")
            + f"{pc(estimees)} des surfaces sont estimées, pas mesurées ; {fr(sans_surface)} feux sans surface, exclus."
        )

    # Les 4 KPI de pilotage, chacun avec ses indicateurs opérationnels, comme dans l'arbre.
    st.subheader("KPI de pilotage", anchor=False)
    echappes = feux.loc[feux["ha"] > 10, "ha"]
    st.caption(
        "Surface brûlée ≈ départs × taux d'échappement × surface moyenne d'un feu de plus de 10 ha"
        + (f" : {fr(len(feux))} × {pc(len(echappes) / len(feux), 1)} × {fr(echappes.mean())} ha ≈ "
           f"{fr(echappes.sum())} ha, sur {fr(feux['ha'].sum())} ha brûlés dans l'année. " if len(echappes) else ". ")
        + "Délai d'intervention = alerte → départ + départ → arrivée."
    )
    touches = feux[feux["Décès ou bâtiments touchés"] == "Oui"]
    cartes = st.columns(4)
    with cartes[0], st.container(border=True, height="stretch"):
        st.metric(
            "Taux d'échappement",
            pc(len(echappes) / len(feux), 1),
            help="Fiche 2 : part des départs de feu qui brûlent plus de 10 ha, sur l'année civile. À lisser sur "
            "3 ans : peu de feux dépassent 10 ha.",
        )
        st.caption(f"Q1 · {fr(len(echappes))} feux de plus de 10 ha · options : prévisions, points d'eau")
        st.markdown(
            f"- Feux maîtrisés, éteints à moins de 1 ha : **{pc((feux['ha'] < 1).mean())}**\n"
            f"- Grands feux de plus de 100 ha : **{fr((feux['ha'] > 100).sum())}**"
        )
    with cartes[1], st.container(border=True, height="stretch"):
        st.metric(
            "Délai d'intervention",
            "—",
            help="Heures d'alerte, de départ et d'arrivée : données du SDIS 33, non publiées.",
        )
        st.caption("Q1 · non mesuré, données du SDIS · option : prévisions")
        trajet = f"**{fr(feux['minutes'].median())} min** (trajet estimé)" if "minutes" in feux else "à calculer"
        st.markdown(f"- Alerte → départ : données du SDIS\n- Départ → arrivée : {trajet}")
    with cartes[2], st.container(border=True, height="stretch"):
        st.metric(
            "Couverture en eau des massifs",
            pc((feux["km_eau_massif"] < 2).mean()) if secours is not None else "—",
            help="Proxy de la fiche 3 : part des départs de feu à moins de 2 km d'un point d'eau de massif (citerne, "
            "bassin, point d'aspiration ; poteaux incendie exclus), au lieu de la part de la forêt.",
        )
        st.caption("Q2 · part des feux, pas de la forêt · option : création de points d'eau")
        if secours is not None:
            st.markdown(f"- Points d'eau à proximité des feux : **{fr(feux['km_eau_massif'].median(), 1)} km** en médiane")
    with cartes[3], st.container(border=True, height="stretch"):
        st.metric(
            "Feux touchant les habitations",
            fr(len(touches)),
            help="BDIFF : feux ayant touché des bâtiments ou causé un décès. La fiche vise les feux passés à moins de "
            "200 m d'une maison : il faudrait leurs contours. Nombre de bâtiments renseigné pour "
            f"{fr(feux['Nombre de bâtiments totalement détruits'].notna().sum())} feux sur {fr(len(feux))}.",
        )
        st.caption(f"Q3 · {pc(len(touches) / len(feux), 1)} des départs · option : débroussaillement")
        st.markdown(
            f"- Bâtiments détruits : **{fr(feux['Nombre de bâtiments totalement détruits'].sum())}**, "
            f"endommagés : **{fr(feux['Nombre de bâtiments partiellement détruits'].sum())}**\n"
            f"- Décès : **{fr(feux['Nombre de décès'].sum())}**"
        )

    # Ce que les opérationnels expliquent : la part des feux qui atteignent 1 ha selon le trajet et l'eau.
    gauche, droite = st.columns(2)
    with gauche:
        if "minutes" in feux:
            parts, message, rouges = part_au_dessus(
                feux, "minutes", TRAJETS, "à {t} de la caserne", "le temps de trajet depuis la caserne"
            )
            barres(parts, message, rouges=rouges, ordonne=True, format_valeur=".0%", nom_valeur="Feux de 1 ha ou plus")
            st.caption(
                "Départ → arrivée : trajet en voiture par la route depuis la caserne la plus proche du centre de la "
                "commune (OSRM), sans l'alerte ni le départ."
            )
        else:
            st.info("Lance `python sources/calculer_temps_trajet.py` pour estimer les temps de trajet depuis les casernes.")
    with droite:
        if secours is None:
            st.info("Lance `python sources/telecharger_osm.py` pour situer les points d'eau.")
        else:
            parts, message, rouges = part_au_dessus(
                feux, "km_eau_massif", DISTANCES, "à {t} d'un point d'eau de massif", "la distance au point d'eau de massif"
            )
            barres(parts, message, rouges=rouges, ordonne=True, format_valeur=".0%", nom_valeur="Feux de 1 ha ou plus")
            st.caption(
                "Points d'eau d'OpenStreetMap, incomplet en forêt, et ceux publiés par les SDIS de Charente, Dordogne "
                "et Vienne ; le SDIS de la Gironde ne publie pas les siens. Ne pas comparer les départements entre eux "
                "sur ce point."
            )

    if secours is not None:
        colonnes_table = {"departs": ("id", "size"), "plus_1ha": ("ha", lambda s: (s >= 1).sum()), "ha": ("ha", "sum"),
                          "km_eau": ("km_eau_massif", "min")}
        if "minutes" in feux:
            colonnes_table["minutes"] = ("minutes", "min")
        loin = (
            feux[feux["km_eau_massif"] >= 2]
            .groupby(["Nom de la commune", "Département"])
            .agg(**colonnes_table)
            .reset_index()
            .sort_values(["plus_1ha", "departs", "ha"], ascending=False)
        )
        st.markdown(
            f"**Où créer des points d'eau en priorité ? {fr(len(loin))} communes ont eu un départ de feu à 2 km ou plus "
            "d'un point d'eau de massif, celles aux feux les plus étendus d'abord**"
        )
        st.dataframe(
            loin.head(15).assign(Département=lambda d: d["Département"].map(noms_departements)),
            hide_index=True,
            width="stretch",
            column_config={
                "Nom de la commune": "Commune",
                "departs": st.column_config.NumberColumn("Départs de feu"),
                "plus_1ha": st.column_config.NumberColumn("Feux de 1 ha ou plus"),
                "ha": st.column_config.NumberColumn("Surface brûlée (ha)", format="%.1f"),
                "km_eau": st.column_config.NumberColumn("Point d'eau de massif le plus proche (km)", format="%.1f"),
                "minutes": st.column_config.NumberColumn("Trajet depuis la caserne (min)", format="%.0f"),
            },
        )

    if not touches.empty:
        with st.expander(f"Les {fr(len(touches))} feux ayant touché des habitations (BDIFF)"):
            st.dataframe(
                touches.assign(date=touches["Date de première alerte"].dt.strftime("%d/%m/%Y"))[
                    ["Nom de la commune", "date", "ha", "Nombre de bâtiments totalement détruits",
                     "Nombre de bâtiments partiellement détruits", "Nombre de décès"]
                ],
                hide_index=True,
                width="stretch",
                column_config={
                    "Nom de la commune": "Commune",
                    "date": "Date",
                    "ha": st.column_config.NumberColumn("Surface brûlée (ha)", format="%.1f"),
                    "Nombre de bâtiments totalement détruits": st.column_config.NumberColumn("Bâtiments détruits"),
                    "Nombre de bâtiments partiellement détruits": st.column_config.NumberColumn("Bâtiments endommagés"),
                    "Nombre de décès": st.column_config.NumberColumn("Décès"),
                },
            )

    # ---- Analyses complémentaires : hors de l'arbre, elles répondent à la problématique ---------
    st.header("Analyses complémentaires", anchor=False)

    # ---- Massifs (problématique) ---------------------------------------------------------------
    st.subheader("Massifs : où les départs de feu atteignent-ils 1 ha ?")
    colonnes_massifs = {
        "departs": ("id", "size"),
        "plus_1ha": ("ha", lambda s: (s >= 1).sum()),
        "plus_10ha": ("ha", lambda s: (s > 10).sum()),
        "ha": ("ha", "sum"),
    }
    if "km_eau_massif" in feux:
        colonnes_massifs["eau"] = ("km_eau_massif", lambda s: (s < 2).mean())
    if "minutes" in feux:
        colonnes_massifs["minutes"] = ("minutes", "median")
    massifs = feux.groupby("Intercommunalité").agg(**colonnes_massifs).reset_index()
    massifs.insert(3, "part_1ha", massifs["plus_1ha"] / massifs["departs"])
    massifs = massifs.sort_values(["plus_1ha", "ha"], ascending=False)
    premier = massifs.iloc[0]
    st.markdown(
        f"**{premier['Intercommunalité']} : {fr(premier['plus_1ha'])} feux de 1 ha ou plus sur {fr(premier['departs'])} "
        f"départs, le plus de feux de 1 ha ou plus parmi {fr(len(massifs))} intercommunalités touchées**"
    )
    st.dataframe(
        # Parts en pourcentage pour l'affichage.
        massifs.head(15).assign(**{c: massifs[c] * 100 for c in ("part_1ha", "eau") if c in massifs}),
        hide_index=True,
        width="stretch",
        column_config={
            "Intercommunalité": "Massif (intercommunalité)",
            "departs": st.column_config.NumberColumn("Départs"),
            "plus_1ha": st.column_config.NumberColumn("1 ha ou plus", help="Feux de 1 ha ou plus"),
            "part_1ha": st.column_config.NumberColumn("Part", format="%.0f %%", help="Part des départs qui atteignent 1 ha"),
            "plus_10ha": st.column_config.NumberColumn("Plus de 10 ha", help="Feux de plus de 10 ha"),
            "ha": st.column_config.NumberColumn("Surface (ha)", format="%.1f", help="Surface brûlée"),
            "eau": st.column_config.NumberColumn(
                "Eau à 2 km", format="%.0f %%",
                help="Feux à moins de 2 km d'un point d'eau de massif (OpenStreetMap, et SDIS de Charente, Dordogne, Vienne)",
            ),
            "minutes": st.column_config.NumberColumn(
                "Trajet (min)", format="%.0f", help="Trajet médian par la route depuis la caserne la plus proche (OSRM)"
            ),
        },
    )
    st.caption(
        "Massif approché par l'intercommunalité de la commune (geo.api.gouv.fr) : la liste des massifs DFCI est à "
        "demander au SDIS ou à la DFCI. Intercommunalités triées par nombre de feux de 1 ha ou plus, les 15 premières."
    )

    # ---- Prévention (problématique) ------------------------------------------------------------
    st.subheader("Prévention : quand et pourquoi les feux partent-ils ?")
    alerte = feux["Date de première alerte"]
    mois = alerte.dt.month.value_counts().reindex(range(1, 13), fill_value=0).set_axis(MOIS)
    pic = [m for m in MOIS if m in mois.nlargest(2).index]  # dans l'ordre du calendrier
    heures = pd.cut(alerte.dt.hour, HEURES[0], right=False, labels=HEURES[1]).value_counts().reindex(HEURES[1])
    causes = feux["Nature"].fillna("Inconnue").value_counts()
    connues = causes.drop("Inconnue", errors="ignore")
    colonnes = st.columns(3)
    with colonnes[0]:
        barres(mois, f"{pic[0].capitalize()} et {pic[1]} : {pc(mois[pic].sum() / len(feux))} des départs", rouges=pic,
               ordonne=True, horizontal=True, nom_valeur="Départs de feu")
    with colonnes[1]:
        barres(heures, f"{heures.idxmax()} : {pc(heures.max() / len(feux))} des départs", rouges=[heures.idxmax()],
               ordonne=True, horizontal=True, nom_valeur="Départs de feu")
    with colonnes[2]:
        titre = f"{pc(causes.get('Inconnue', 0) / len(feux))} de causes inconnues"
        if not connues.empty:
            titre = f"{connues.index[0]} : première cause connue ({fr(connues.iloc[0])} départs), {titre}"
        barres(causes, titre, rouges=list(connues.index[:1]), horizontal=True, nom_valeur="Départs de feu")
    st.caption(
        f"Heure et jour de la première alerte (BDIFF). {pc(alerte.dt.dayofweek.isin([5, 6]).mean())} des départs ont lieu "
        "le samedi ou le dimanche, contre 29 % (2 jours sur 7) s'ils étaient répartis au hasard. Cause déclarée dans la "
        "BDIFF (« Nature »). Aucune donnée ouverte ne mesure la fréquentation des massifs : les mois et les heures des "
        "départs en donnent une idée, pour placer les patrouilles, fermer les massifs et cibler la sensibilisation."
    )

    # ---- Végétation touchée ---------------------------------------------------------------------
    st.subheader("Végétation : qu'est-ce qui brûle ?")
    types = {
        "Surface forêt (m2)": "Forêt",
        "Surface maquis garrigues (m2)": "Maquis et garrigues",
        "Autres surfaces naturelles hors forêt (m2)": "Espaces naturels hors forêt",
        "Surfaces agricoles (m2)": "Surfaces agricoles",
        "Autres surfaces (m2)": "Autres surfaces",
    }
    brule = (feux[[c for c in types if c in feux]].sum() / 10_000).rename(index=types)
    brule = brule[brule > 0].sort_values(ascending=False)
    if not brule.empty:
        barres(brule, f"{brule.index[0]} : {pc(brule.iloc[0] / brule.sum())} de la surface brûlée",
               rouges=[brule.index[0]], horizontal=True, nom_valeur="Hectares brûlés")
    st.caption(
        "Répartition déclarée dans la BDIFF. Le type d'arbres touchés (pins, feuillus) n'y est pas renseigné, "
        "et la BD Forêt de l'IGN, qui le donne, date de 2009 en Gironde : elle n'est pas utilisée."
    )

    # ---- Niveau de danger (prévisions) ---------------------------------------------------------
    st.subheader("Niveau de danger : à quel niveau un départ de feu devient-il grand ?")
    unite = "par jour et par département" if territoire == "NA" else "par jour"

    # Le seuil actuel d'abord : la commande demande à partir de quel niveau de la Météo des forêts déclencher.
    mdf = charger_meteo_des_forets()
    niveaux = par_niveau(feux, mdf, codes) if mdf is not None else pd.DataFrame()
    avec_niveau = feux.merge(mdf, on=["Département", "AAAAMMJJ"]) if mdf is not None else pd.DataFrame()
    if avec_niveau.empty:
        st.info(
            f"Lance `python sources/telecharger_meteo_des_forets.py {annee}` pour comparer avec le seuil actuel "
            "de la Météo des forêts (archives depuis 2024)."
        )
    else:

        def par_niveau_au_dela(seuil):
            n = avec_niveau[avec_niveau["ha"] > seuil].groupby("niveau").size()
            return ", ".join(f"{fr(k)} au niveau {NIVEAUX.get(int(v), v)}" for v, k in n.items()) or "aucun"

        st.markdown(
            f"Feux de plus de 10 ha : {par_niveau_au_dela(10)}. "
            f"Feux géants de plus de 100 ha : {par_niveau_au_dela(100)}."
        )
        colonnes = st.columns(3)
        with colonnes[0]:
            parts, message, rouges = part_au_dessus(
                avec_niveau, "niveau", ([1, 2, 3, 4, 5], list(NIVEAUX.values())), "au niveau {t}",
                "le niveau de la Météo des forêts",
            )
            barres(parts, message, rouges=rouges, ordonne=True, format_valeur=".0%", nom_valeur="Feux de 1 ha ou plus")
        graphes = [("departs", "départ de feu", "Départs de feu", 2), ("surface", "ha brûlés", "Hectares brûlés", 1)]
        for colonne, (col, quoi, nom_valeur, decimales) in zip(colonnes[1:] if not niveaux.empty else [], graphes):
            haut, bas = niveaux.iloc[-1], niveaux.iloc[0]
            nom_haut, nom_bas = NIVEAUX.get(int(haut["niveau"])), NIVEAUX.get(int(bas["niveau"]))
            with colonne:
                titre = (
                    f"Niveau {nom_haut} : {fr(haut[col], decimales)} {quoi} {unite}, "
                    f"contre {fr(bas[col], decimales)} au niveau {nom_bas}"
                    if len(niveaux) > 1
                    else f"{nom_valeur} {unite} selon le niveau de la Météo des forêts"
                )
                barres(
                    niveaux[col], titre, rouges=list(niveaux.index[-1:]) if len(niveaux) > 1 else [], ordonne=True,
                    format_valeur=f".{decimales}f", nom_valeur=nom_valeur,
                )
        st.caption(
            "Le seuil actuel : niveau de la Météo des forêts prévu la veille par Météo-France (1 faible à 4 très élevé), "
            "un seul niveau par département. Publié de juin à septembre : les feux hors saison ne sont pas comptés. "
            "La part des feux de 1 ha ou plus se lit par feu, tous niveaux affichés ; départs et hectares par jour : "
            f"niveaux vus moins de {JOURS_MINI} jours dans l'année non affichés."
        )

    st.markdown("**Redéfinir le seuil : dans quelles conditions de chaleur et d'humidité les feux partent-ils ?**")
    meteo = charger_meteo_departements()
    grille, moyenne_departs, moyenne_surface = grille_meteo(feux, meteo, codes)
    if grille["departs"].notna().sum() == 0:
        st.info("Lance `python sources/telecharger_meteo.py` pour croiser les feux avec la température et l'humidité.")
    else:
        pire = grille.loc[grille["departs"].idxmax()]
        st.markdown(
            f"Quand il fait **{pire['temperature']}** et que l'humidité est à **{pire['humidite']}**, "
            f"on compte **{fr(pire['departs'], 2)} départ de feu {unite}**, "
            f"contre {fr(moyenne_departs, 2)} en moyenne sur l'année."
        )
        gauche, droite = st.columns(2)
        with gauche:
            carte_chaleur(grille, "departs", f"Départs de feu {unite}", "Départs par jour", ".2f")
        with droite:
            carte_chaleur(grille, "surface", f"Hectares brûlés {unite}", "Hectares par jour", ".1f")
        st.caption(
            f"Chaque case regroupe les jours-départements de {annee} qui ont eu cette température maximale et cette "
            "humidité minimale (moyennes des stations Météo-France du département). Cases vides : moins de "
            f"{JOURS_MINI} jours, taux trop instable. Le nouveau seuil peut se placer là où les départs et les surfaces "
            "décollent ; à confirmer sur plusieurs années."
        )

    with st.expander("Options de la décision et branches de l'arbre"):
        st.markdown(
            "| Option | Branche de l'arbre | Pourquoi |\n|---|---|---|\n"
            "| Prévisions | Délai d'intervention, puis taux d'échappement | "
            "Savoir où et quand le risque est fort permet de placer les pompiers à l'avance et d'arriver plus vite. |\n"
            "| Création de points d'eau | Couverture en eau des massifs, puis taux d'échappement | "
            "De l'eau à proximité permet d'éteindre le feu avant qu'il dépasse 10 ha. |\n"
            "| Débroussaillement | Feux touchant les habitations, grands feux de plus de 100 ha | "
            "Moins de végétation : le feu se propage moins vite et atteint moins les maisons. |"
        )
    with st.expander("Limites"):
        st.markdown(
            f"- **Une seule année** ({annee}) : il faut exporter les autres années de la BDIFF pour comparer.\n"
            "- **Feux géants** : il en faut plusieurs pour savoir à quel niveau ils partent. Exporter la BDIFF sur "
            "plusieurs années, 2022 comprise ; avant juin 2024, remplacer la Météo des forêts par l'IFM (fiche 1).\n"
            "- **Massifs** : approchés par l'intercommunalité ; la liste des massifs DFCI est à demander.\n"
            "- **Pins** : pas de carte récente des essences. La BD Forêt V2 de l'IGN date de 2009 en Gironde, avant les "
            "feux de 2022 ; la BD Forêt V3 n'est encore qu'un jeu de test.\n"
            "- **Cause** : inconnue pour une bonne part des départs dans la BDIFF.\n"
            f"- **Surfaces estimées** : {pc(estimees)} des surfaces sont estimées. Un feu de 9 ou 11 ha peut changer "
            "de côté du seuil de 10 ha selon l'estimation.\n"
            "- **Petits effectifs** : peu de feux de plus de 10 ha ; lisser sur 3 à 5 ans.\n"
            "- **Lieu du feu** : la BDIFF ne donne que la commune ; distances et trajets partent du centre de la commune.\n"
            "- **Temps de trajet** : itinéraire en voiture (OSRM), sans le temps d'alerte ni de départ ; un camion roule "
            "moins vite sur les pistes forestières.\n"
            "- **Points d'eau et casernes** : OpenStreetMap, incomplet en forêt. Points d'eau complétés par ceux des SDIS "
            "de Charente, Dordogne et Vienne ; en Gironde, à remplacer par les données DFCI et SDIS.\n"
            "- **Météo** : moyenne des stations du département, pas la météo exacte au lieu du feu.\n"
            "- **Corrélation** : un lien entre distance et taille du feu ne prouve pas que l'un cause l'autre."
        )
    st.caption(
        "Sources : BDIFF (feux, dégâts, causes), Météo-France (Météo des forêts, température, humidité), "
        "OpenStreetMap (casernes, points d'eau), SDIS 16, 24 et 86 par PIGMA (points d'eau), OSRM (temps de trajet), "
        "geo.api.gouv.fr (communes, intercommunalités). "
        "Arbre et fiches des indicateurs : KPI.pdf."
    )
