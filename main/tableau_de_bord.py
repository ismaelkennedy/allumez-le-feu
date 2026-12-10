"""Tableau de bord décisionnel, façon Power BI. En haut, les filtres (territoire, année) ; puis nos 5 KPI en tuiles
(le taux d'échappement, KPI de décision de docs/kpi/kpi.md, puis 3 KPI de KPI.pdf), chacun avec un badge de confiance dont la raison
s'affiche au survol ; puis une grille de graphiques où un clic sur une barre filtre les autres. La lecture critique
(ce que ces chiffres permettent de dire, et ce qu'ils ne permettent pas de dire) et les limites sont repliées en bas.

Problématique : dans quels massifs de pins de Gironde et à quel niveau de danger un départ de feu risque de devenir
géant, et comment le SDIS 33 peut adapter son intervention et sa prévention pour l'arrêter avant 1 hectare.
"""

import altair as alt
import numpy as np
import pandas as pd
import streamlit as st

from donnees import BASE, charger_feux, charger_jours, charger_secours

# La couleur des feux de la carte, entre son orange clair et son rouge sombre : contraste de 4 pour 1 sur les tuiles
# claires comme sombres. Une seule teinte : chaque graphique n'a qu'une série.
COULEUR_FEU = "#d9531e"
# Badge de confiance d'un KPI : couleur et icône, pour que le niveau ne se lise jamais à la couleur seule.
CONFIANCES = {
    "Solide": ("green", ":material/check_circle:"),
    "Fragile": ("orange", ":material/warning:"),
    "Proxy": ("blue", ":material/swap_horiz:"),
    "Non mesuré": ("gray", ":material/block:"),
    "Non calculable": ("gray", ":material/block:"),
}
NIVEAUX = {1: "1 faible", 2: "2 modéré", 3: "3 élevé", 4: "4 très élevé"}  # échelle de la Météo des forêts
DISTANCES = ([0, 1, 3, np.inf], ["moins de 1 km", "1 à 3 km", "3 km ou plus"])  # tranches de kpi.md (T)
TRAJETS = ([0, 10, 15, np.inf], ["moins de 10 min", "10 à 15 min", "15 min ou plus"])  # tranches de kpi.md (P2)
HEURES = ([0, 6, 10, 13, 18, 22, 24], ["0 h à 6 h", "6 h à 10 h", "10 h à 13 h", "13 h à 18 h", "18 h à 22 h", "22 h à 24 h"])
MOIS = ["janv.", "févr.", "mars", "avr.", "mai", "juin", "juil.", "août", "sept.", "oct.", "nov.", "déc."]
TEMPERATURES = ([-np.inf, 20, 25, 30, 35, np.inf], ["moins de 20°", "20 à 25°", "25 à 30°", "30 à 35°", "35° ou plus"])
HUMIDITES = ([0, 30, 40, 50, 60, np.inf], ["moins de 30 %", "30 à 40 %", "40 à 50 %", "50 à 60 %", "60 % ou plus"])
JOURS_MINI = 10  # en dessous, une case de la grille météo (ou un niveau) n'a pas assez de jours pour un taux fiable
FEUX_MINI = 30  # en dessous, un pourcentage calculé sur ces feux est fragile
GRANDS_FEUX_MINI = 10  # en dessous, un feu de plus ou de moins change le taux d'échappement de plus de 10 %
# Colonnes des feux qu'un clic sur un graphique peut filtrer (filtre croisé façon Power BI).
FILTRES = ("mois_lib", "heure_lib", "cause_lib", "intercommunalite")
# Questions GQM mot pour mot, d'après KPI.pdf (partie III, archivé dans docs/kpi/archives/) ; docs/kpi/kpi.md les garde.
Q1 = "Q1 – Les feux sont-ils attaqués assez vite pour rester petits ?"
Q2 = "Q2 – Les pompiers ont-ils de l'eau là où les feux se déclarent ?"
Q3 = "Q3 – Les dégâts diminuent-ils réellement, à météo égale ?"


def fr(x, decimales=0):
    return f"{x:,.{decimales}f}".replace(",", " ").replace(".", ",")


def pc(part, decimales=0):
    return f"{fr(100 * part, decimales)} %"  # espace insécable : « 52 % » ne se coupe pas en fin de ligne


def nombre(n, singulier, pluriel=None, decimales=0):
    """« 0 jour », « 1,7 départ », « 4 jours » : en français, le pluriel commence à 2."""
    return f"{fr(n, decimales)} {singulier if abs(n) < 2 else pluriel or singulier + 's'}"


def liste(mots):
    """« a », « a et b », « a, b et c »."""
    mots = list(mots)
    return ", ".join(mots[:-1]) + " et " + mots[-1] if len(mots) > 1 else "".join(mots)


assert nombre(1, "feu", "feux") == "1 feu" and nombre(4, "jour") == "4 jours" and liste("abc") == "a, b et c"


def fr_format(valeur, format_valeur):
    """Étiquette d'un graphique au format français : Vega écrit « 1.73 », « 1,280 », « 25% »."""
    return format(valeur, format_valeur).replace(",", " ").replace(".", ",").replace("%", " %")


assert [fr_format(0.25, ".0%"), fr_format(1280, ",.0f"), fr_format(1.734, ",.2f")] == ["25 %", "1 280", "1,73"]
# Même passage pour les graduations des axes, écrites par Vega.
AXE_FR = "replace(replace(replace(datum.label, ',', ' '), '.', ','), '%', ' %')"


def choix(cle):
    """Catégories cliquées dans le graphique `cle` : vide tant qu'on n'a pas cliqué."""
    etat = st.session_state.get(cle) or {}
    return [p["categorie"] for p in (etat.get("selection") or {}).get("choix", []) if "categorie" in p]


def barres(df, titre, *, cle=None, horizontal=False, ordonne=False, format_valeur=",.0f", nom_valeur="",
           etiquettes=False, infobulles=(), hauteur=230):
    """Barres de la couleur des feux, axe des valeurs à partir de zéro.

    `df` : colonnes categorie et valeur, triées par valeur sauf si `ordonne`. Pour une part, la colonne n donne les
    feux derrière chaque barre : sous FEUX_MINI feux, la barre est estompée, à confirmer. Avec `cle`, un clic sur une barre
    filtre les autres graphiques (lu par `choix`), et les barres non choisies s'estompent.
    """
    st.markdown(f"**{titre}**")
    df = df.assign(
        opacite=np.where(df["n"] < FEUX_MINI, 0.45, 1.0) if "n" in df else 1.0,
        etiquette=[fr_format(v, format_valeur) for v in df["valeur"]],
    )
    axe_cat, axe_val = (alt.Y, alt.X) if horizontal else (alt.X, alt.Y)
    tri = list(df["categorie"]) if ordonne else ("-x" if horizontal else "-y")
    base = alt.Chart(df).encode(
        # En vertical, Vega masque les étiquettes qui se chevauchent ; en horizontal, toutes restent lisibles.
        axe_cat("categorie:N", sort=tri, title=None,
                axis=alt.Axis(labelAngle=0, labelLimit=200, labelOverlap=not horizontal, ticks=False, domain=False)),
        axe_val("valeur:Q", title=nom_valeur or None,
                # Un compte n'a que des graduations entières : sinon « 0 1 1 2 2 » quand il ne dépasse pas 3.
                axis=alt.Axis(format=format_valeur, labelExpr=AXE_FR, tickCount=5, domain=False, ticks=False,
                              **({"tickMinStep": 1} if format_valeur == ",.0f" else {}))),
        tooltip=[
            alt.Tooltip("categorie:N", title=" "),
            alt.Tooltip("etiquette:N", title=nom_valeur or "Valeur"),
            *([alt.Tooltip("n:Q", title="Feux")] if "n" in df else []),
            *infobulles,
        ],
    )
    opacite = alt.Opacity("opacite:Q", scale=None, legend=None)
    colonnes = base.mark_bar(color=COULEUR_FEU, cornerRadiusEnd=4, cursor="pointer" if cle else "default")
    if cle:
        clic = alt.selection_point(name="choix", fields=["categorie"])
        colonnes = colonnes.add_params(clic).encode(opacity=alt.condition(clic, opacite, alt.value(0.2)))
    else:
        colonnes = colonnes.encode(opacity=opacite)
    graphe = colonnes
    if etiquettes:  # étiquettes de données au bout des barres, comme dans Power BI : peu de barres, lues sans survol
        # Vega écrit en noir quel que soit le thème, et aucun gris n'est lisible (4,5 pour 1) sur les deux fonds.
        # Streamlit dessine en SVG : « currentColor » prend la couleur du texte de la page, celle du thème affiché.
        graphe += base.mark_text(
            align="left" if horizontal else "center", baseline="middle" if horizontal else "bottom",
            dx=4 if horizontal else 0, dy=0 if horizontal else -4, color="currentColor",
        ).encode(text="etiquette:N")
    st.altair_chart(
        graphe.properties(height=max(hauteur, 26 * len(df)) if horizontal else hauteur, background="transparent")
        .configure_view(stroke=None),
        width="stretch",
        on_select="rerun" if cle else "ignore",
        key=cle,
        alt=f"Graphique en barres : {titre}",
    )
    if "n" in df and (df["n"] < FEUX_MINI).any():
        st.caption(f"Barres estompées : moins de {FEUX_MINI} feux, à confirmer.")


def part_au_dessus(feux, colonne, tranches, lieu, selon):
    """Part des feux de 1 ha ou plus par tranche de `colonne` (colonnes categorie, valeur, n), et le titre qui compare
    la dernière tranche à la première, « à confirmer » si l'une des deux a moins de FEUX_MINI feux.

    `lieu` place une tranche dans la phrase (« à {t} de la caserne ») ; `selon` nomme le critère dans le titre par défaut.
    """
    bornes, libelles = tranches
    groupes = (feux["ha"] >= 1).groupby(pd.cut(feux[colonne], bornes, right=False, labels=libelles), observed=False)
    parts = pd.DataFrame({"valeur": groupes.mean(), "n": groupes.size()}).dropna().rename_axis("categorie").reset_index()
    parts["categorie"] = parts["categorie"].astype(str)
    message = f"Part des feux de 1 ha ou plus selon {selon}"
    if len(parts) >= 2:
        premiere, derniere = parts.iloc[0], parts.iloc[-1]
        debut = lieu.format(t=derniere["categorie"])
        message = (
            f"{debut[0].upper()}{debut[1:]}, {pc(derniere['valeur'])} des feux atteignent 1 ha, "
            f"contre {pc(premiere['valeur'])} {lieu.format(t=premiere['categorie'])}"
        )
        petite = min(premiere, derniere, key=lambda t: t["n"])
        if petite["n"] < FEUX_MINI:
            message += f" (seulement {nombre(petite['n'], 'feu', 'feux')} {lieu.format(t=petite['categorie'])} : à confirmer)"
    return parts, message


# Un feu de 1 ha pile compte comme atteignant 1 ha ; la première tranche, vide, est écartée.
assert part_au_dessus(pd.DataFrame({"ha": [1.0, 0.5, 3.0], "km": [1, 1, 6]}), "km", DISTANCES, "à {t}", "")[0][
    "valeur"
].tolist() == [0.5, 1]


def par_niveau(jours):
    """Départs de feu et hectares brûlés par jour, selon le niveau de la Météo des forêts prévu la veille.

    `jours` : lignes de fct_jours_departement. Les jours sans niveau publié sont écartés, et les niveaux vus moins de
    JOURS_MINI jours ; l'index donne le niveau et son nombre de jours.
    """
    niveaux = (
        jours.groupby("niveau_danger")
        .agg(jours=("nb_departs", "size"), departs=("nb_departs", "mean"), surface=("ha_brules", "mean"))
        .reset_index()
    )
    niveaux = niveaux[niveaux["jours"] >= JOURS_MINI]
    return niveaux.set_index(
        pd.Index([f"{NIVEAUX.get(n, n)} ({nombre(j, 'jour')})" for n, j in zip(niveaux["niveau_danger"], niveaux["jours"])])
    )


# 10 jours au niveau 1 sans feu, 10 jours au niveau 2 avec un feu de 2 ha par jour ; le jour sans niveau ne compte pas.
assert par_niveau(
    pd.DataFrame({"niveau_danger": [1] * 10 + [2] * 10 + [None], "nb_departs": [0] * 10 + [1] * 11,
                  "ha_brules": [0] * 10 + [2.0] * 11})
)[["departs", "surface"]].values.tolist() == [[0, 0], [1, 2]]


def kpi_decision(jours):
    """Surface par jour de danger élevé (fiche 1 de KPI.pdf) : surface brûlée de juin à septembre, jours de danger élevé ou très élevé (niveau 3
    ou plus de la Météo des forêts) et départs de feu ces jours-là. None si aucun niveau n'est publié.

    Les jours sans niveau publié sont exclus, avec leurs feux ; sur la région, on compte des jours-départements.
    """
    jours = jours[jours["niveau_danger"].notna() & jours["date_jour"].dt.month.between(6, 9)]
    if jours.empty:
        return None
    eleves = jours[jours["niveau_danger"] >= 3]
    return jours["ha_brules"].sum(), len(eleves), eleves["nb_departs"].sum()


# 10 jours de juin avec un feu de 2 ha, dont 5 de niveau 3 ; mai (hors saison) et le 25 juin (sans niveau) ne comptent pas.
assert kpi_decision(
    pd.DataFrame({
        "date_jour": pd.to_datetime([*(f"2025-06-{d}" for d in range(11, 21)), "2025-05-15", "2025-06-25"]),
        "niveau_danger": [1] * 5 + [3] * 5 + [4, None],
        "nb_departs": 1,
        "ha_brules": 2.0,
    })
) == (20, 5, 5)


def grille_meteo(jours):
    """Départs de feu et surface brûlée par jour, selon la température et l'humidité du jour dans le département."""
    jours = jours.dropna(subset=["temperature_max", "humidite_min"])
    jours["temperature"] = pd.cut(jours["temperature_max"], TEMPERATURES[0], right=False, labels=TEMPERATURES[1])
    jours["humidite"] = pd.cut(jours["humidite_min"], HUMIDITES[0], right=False, labels=HUMIDITES[1])
    grille = jours.groupby(["temperature", "humidite"], observed=False).agg(
        jours=("nb_departs", "size"), n=("nb_departs", "sum"), ha=("ha_brules", "sum")
    )
    grille = grille.reset_index()
    fiable = grille["jours"] >= JOURS_MINI
    grille["departs"] = np.where(fiable, grille["n"] / grille["jours"].clip(lower=1), np.nan)
    grille["surface"] = np.where(fiable, grille["ha"] / grille["jours"].clip(lower=1), np.nan)
    return grille, jours["nb_departs"].sum() / max(len(jours), 1), jours["ha_brules"].sum() / max(len(jours), 1)


def carte_chaleur(grille, colonne, titre, nom_valeur, format_valeur):
    st.markdown(f"**{titre}**")
    grille = grille.assign(etiquette=[fr_format(v, format_valeur) if pd.notna(v) else "" for v in grille[colonne]])
    # Domaines fixés : la grille garde toutes ses lignes et colonnes, même quand des cases sont vides.
    # Espace entre les cases plutôt qu'un contour blanc : le fond de la tuile (clair ou sombre) passe entre elles.
    base = alt.Chart(grille).transform_filter(f"isValid(datum.{colonne})").encode(
        alt.X("humidite:O", scale=alt.Scale(domain=HUMIDITES[1], paddingInner=0.04), title="Humidité min",
              axis=alt.Axis(labelAngle=0, labelOverlap=False, labelExpr="replace(datum.label, 'moins de ', '< ')",
                            ticks=False, domain=False)),
        alt.Y("temperature:O", scale=alt.Scale(domain=TEMPERATURES[1][::-1], paddingInner=0.06), title="Température max",
              axis=alt.Axis(labelOverlap=False, ticks=False, domain=False)),
    )
    # Une seule teinte, du clair au foncé, celle des feux : plus c'est foncé, plus il y a de feux.
    cases = base.mark_rect(cornerRadius=3).encode(
        alt.Color(f"{colonne}:Q", scale=alt.Scale(scheme="oranges", zero=True), title=nom_valeur, legend=None),
        tooltip=[
            alt.Tooltip("temperature:O", title="Température"),
            alt.Tooltip("humidite:O", title="Humidité"),
            alt.Tooltip("etiquette:N", title=nom_valeur),
            alt.Tooltip("jours:Q", title="Jours-départements"),
        ],
    )
    # La valeur est écrite dans chaque case : la lecture ne dépend pas que de la couleur.
    textes = base.mark_text(fontSize=12).encode(
        alt.Text("etiquette:N"),
        color=alt.condition(f"datum.{colonne} > {grille[colonne].max() / 2}", alt.value("white"), alt.value("#1d3328")),
    )
    st.altair_chart(
        (cases + textes).properties(height=270, background="transparent").configure_view(stroke=None),
        width="stretch",
        alt=f"Grille : {titre}",
    )


def tuile_kpi(cle, nom, valeur, detail, question, confiance, raison, serie=None):
    """Une tuile KPI : la valeur, le détail du calcul, la question servie, et le badge de confiance ; la raison du
    niveau de confiance s'affiche au survol du « ? ». Une courbe montre la valeur année par année quand la base en a
    au moins trois."""
    serie = serie.dropna() if serie is not None else pd.Series(dtype=float)
    tendance = len(serie) >= 3
    with st.container(border=True, key=f"tuile-kpi-{cle}", height="stretch"):
        st.metric(
            nom,
            valeur,
            help=f"{raison[0].upper()}{raison[1:]}."
            + (f" Courbe : la valeur de chaque année, de {serie.index.min()} à {serie.index.max()}." if tendance else ""),
            chart_data=list(serie) if tendance else None,
            chart_type="line",
        )
        couleur, icone = CONFIANCES[confiance]
        st.badge(confiance, icon=icone, color=couleur)
        st.caption((f"{detail}\n\n" if detail else "") + question)


def afficher(noms_departements):
    if not BASE.exists():
        st.info("Construis la base pour afficher le tableau de bord : voir « Lancer le pipeline » dans README.md.")
        return
    toutes = charger_feux()

    # ---- Filtres de la page (slicers) -------------------------------------------------------------
    with st.container(border=True, key="tuile-filtres"):
        gauche, milieu, droite = st.columns([2, 5, 1.5], vertical_alignment="bottom")
        territoires = ["NA", *noms_departements]
        territoire = gauche.selectbox(
            "Territoire",
            territoires,
            index=territoires.index("33") if "33" in territoires else 0,
            format_func=lambda c: noms_departements.get(c, "Nouvelle-Aquitaine"),
            help="La Gironde par défaut : la commande vient du SDIS 33. La région sert à comparer.",
        )
        annees = sorted(int(a) for a in toutes["annee"].unique())
        # Un second clic désélectionne l'année : on revient alors à la plus récente.
        annee = milieu.segmented_control(
            "Année", annees, default=annees[-1], key="annee", help="Années de la BDIFF chargées."
        ) or annees[-1]
        if droite.button("Effacer les filtres", icon=":material/filter_alt_off:", width="stretch",
                         help="Retire les filtres posés en cliquant sur les graphiques."):
            # Une nouvelle clé remet les graphiques à zéro : Streamlit ne laisse pas vider leur sélection.
            st.session_state["version_filtres"] = st.session_state.get("version_filtres", 0) + 1

    nom_territoire = noms_departements.get(territoire, "Nouvelle-Aquitaine")
    codes = list(noms_departements) if territoire == "NA" else [territoire]
    feux_territoire = toutes[toutes["code_departement"].isin(codes)].dropna(subset=["ha"])
    feux = toutes[toutes["code_departement"].isin(codes) & (toutes["annee"] == annee)]
    tous_jours = charger_jours()
    # Première date de la Météo des forêts dans la base : dite à l'écran plutôt qu'écrite en dur.
    debut = tous_jours.loc[tous_jours["niveau_danger"].notna(), "date_jour"].min()
    sans_niveau = f"pas de niveau de la Météo des forêts en {annee} dans la base" + (
        f", qui en a depuis {MOIS[debut.month - 1]} {debut.year}" if pd.notna(debut) else ""
    )
    jours_territoire = tous_jours[tous_jours["code_departement"].isin(codes)]
    jours = jours_territoire[jours_territoire["annee"] == annee]
    # SDIS dont les points d'eau sont dans la base (marts.dim_secours, colonne source « SDIS 16 »...).
    sdis = sorted(s.removeprefix("SDIS ") for s in charger_secours()["source"].unique() if s.startswith("SDIS "))
    sans_surface = feux["ha"].isna().sum()
    feux = feux.dropna(subset=["ha"])  # fiches 1 et 2 : feux sans surface exclus, comptés à part
    if feux.empty:
        st.info("Aucun départ de feu sur ce territoire cette année-là dans la BDIFF.")
        return
    n = len(feux)
    if n < FEUX_MINI:
        st.warning(f"Seulement {nombre(n, 'départ de feu', 'départs de feu')} : les pourcentages sont fragiles.")
    # Part des surfaces estimées parmi les feux dont la précision est renseignée : vide pour beaucoup avant 2022.
    precision = feux["precision_surfaces"].dropna()
    estimees = (precision == "estimées").mean() if len(precision) else np.nan
    sans_precision = n - len(precision)
    surfaces_estimees = (
        (f"{pc(estimees)} des surfaces sont estimées, pas mesurées" if len(precision) else "précision des surfaces non renseignée")
        + (f" (précision non renseignée pour {nombre(sans_precision, 'feu', 'feux')})" if len(precision) and sans_precision else "")
    )
    jour = ("jour-département", "jours-départements") if territoire == "NA" else ("jour", "jours")
    unite = "par jour et par département" if territoire == "NA" else "par jour"

    decision = kpi_decision(jours)
    surface, jours_eleves, departs_eleves = decision or (0, 0, 0)
    echappes = feux.loc[feux["ha"] >= 1, "ha"]
    grands = len(echappes)
    touche = feux["deces_ou_batiments_touches"]
    touches = feux[touche.fillna(False)]  # vide : non renseigné, compté comme non
    eau = (feux["km_point_eau_massif"] < 1).mean()  # vide : aucun point d'eau à 30 km, donc pas couvert

    # ---- Nos KPI : une tuile chacun, avec son niveau de confiance ----------------------------------
    if decision is None:
        valeur_decision, detail_decision, confiance_decision = "—", "", ("Non mesuré", sans_niveau)
    elif not jours_eleves:
        valeur_decision, detail_decision = "—", ""
        confiance_decision = ("Non calculable", f"aucun {jour[0]} de danger élevé de juin à septembre {annee}")
    else:
        valeur_decision = f"{fr(surface / jours_eleves, 1)} ha"
        detail_decision = f"{fr(surface)} ha brûlés de juin à septembre ÷ {nombre(jours_eleves, *jour)} de danger élevé"
        # Peu de jours au dénominateur, ou peu de feux derrière la surface : le ratio est fragile.
        confiance_decision = (
            "Fragile" if jours_eleves < JOURS_MINI or n < FEUX_MINI else "Solide",
            f"{nombre(jours_eleves, *jour)} de danger élevé"
            + (f", moins de {JOURS_MINI}" if jours_eleves < JOURS_MINI else "")
            + (f" ; seulement {nombre(n, 'départ de feu', 'départs de feu')} dans l'année" if n < FEUX_MINI else "")
            + f" ; {surfaces_estimees}",
        )

    # Taux d'échappement : sur peu de grands feux, on montre ce que changerait un feu de plus ou de moins.
    if n < FEUX_MINI:
        confiance_echappement = ("Fragile", f"seulement {nombre(n, 'départ de feu', 'départs de feu')}, moins de {FEUX_MINI}")
    elif grands < GRANDS_FEUX_MINI:
        confiance_echappement = (
            "Fragile",
            (f"{nombre(grands, 'feu', 'feux')} de 1 ha ou plus : un de plus ou de moins donne "
             f"{pc((grands - 1) / n, 1)} ou {pc((grands + 1) / n, 1)}" if grands
             else f"aucun feu de 1 ha ou plus : un seul donnerait {pc(1 / n, 1)}"),
        )
    else:
        confiance_echappement = ("Solide", f"{nombre(grands, 'feu', 'feux')} de 1 ha ou plus sur {fr(n)} départs")

    # Couverture en eau : les points d'eau des SDIS ne sont dans la base que pour quelques départements.
    if territoire == "NA":
        sources_eau = f"OpenStreetMap, et SDIS {liste(sdis)} pour {nombre(len(sdis), 'département')} sur {fr(len(codes))}"
    elif territoire in sdis:
        sources_eau = f"OpenStreetMap et SDIS {territoire}"
    else:
        sources_eau = f"OpenStreetMap seul, aucun point d'eau du SDIS {territoire} dans la base"
    confiance_eau = ("Proxy", f"part des départs de feu, pas de la forêt ; points d'eau : {sources_eau}")

    # Feux touchant les habitations : la case BDIFF est vide certaines années, ce n'est pas un zéro.
    renseignes = touche.notna().sum()
    if not renseignes:
        valeur_habitations, detail_habitations = "—", ""
        confiance_habitations = ("Non mesuré", f"case BDIFF « décès ou bâtiments touchés » vide pour les {fr(n)} départs")
    else:
        valeur_habitations, detail_habitations = fr(len(touches)), f"{pc(len(touches) / n, 1)} des départs"
        confiance_habitations = (
            "Proxy",
            "case BDIFF « décès ou bâtiments touchés », pas les feux à moins de 200 m d'une maison"
            + (f" ; vide pour {nombre(n - renseignes, 'feu', 'feux')}, compté comme non" if renseignes < n else ""),
        )

    # Valeur de chaque année sur le territoire, pour la courbe des tuiles ; une année sans donnée n'a pas de point.
    par_annee = feux_territoire.groupby("annee")
    serie_echappement = par_annee["ha"].apply(lambda s: (s >= 1).mean())
    serie_eau = par_annee["km_point_eau_massif"].apply(lambda s: (s < 1).mean())
    serie_habitations = par_annee["deces_ou_batiments_touches"].apply(
        lambda s: s.fillna(False).sum() if s.notna().any() else np.nan
    )

    # Le taux d'échappement est le KPI de décision (docs/kpi/kpi.md, pptx) : en tête, avec la bordure de la décision.
    colonnes = st.columns([1.3, 1, 1, 1])
    with colonnes[0]:
        tuile_kpi("decision", "Taux d'échappement (1 ha ou plus)", pc(grands / n, 1),
                  f"{nombre(grands, 'feu', 'feux')} de 1 ha ou plus sur {fr(n)} départs", Q1, *confiance_echappement,
                  serie=serie_echappement)
    with colonnes[1]:
        tuile_kpi("surface", f"Surface brûlée par {jour[0]} de danger élevé", valeur_decision, detail_decision, Q3,
                  *confiance_decision)
    with colonnes[2]:
        tuile_kpi("eau", "Couverture en eau des massifs", pc(eau), "des départs à moins de 1 km d'un point d'eau", Q2,
                  *confiance_eau, serie=serie_eau)
    with colonnes[3]:
        tuile_kpi("habitations", "Feux touchant les habitations", valeur_habitations, detail_habitations, Q3,
                  *confiance_habitations, serie=serie_habitations)

    # ---- Indicateurs opérationnels et contexte, sous les KPI comme dans l'arbre ---------------------
    def somme(colonne):
        return fr(feux[colonne].sum()) if feux[colonne].notna().any() else "—"  # BDIFF : une colonne vide n'est pas un zéro

    distance_mediane = feux["km_point_eau_massif"].median()
    # BDIFF : décès et bâtiments ne sont remplis que certaines années (2023 et 2024 en Gironde) ; sinon on ne les montre pas.
    bilan = feux[["nb_deces", "nb_batiments_detruits", "nb_batiments_partiellement_detruits"]].notna().any().any()
    with st.container(border=True, key="tuile-operationnels"):
        colonnes = st.columns(7 if bilan else 5)
        colonnes[0].metric("Départs de feu", fr(n), help="Contexte du taux d'échappement : départs de l'année civile, "
                           f"feux sans surface exclus ({nombre(sans_surface, 'feu', 'feux')}).")
        colonnes[1].metric(
            f"Départs par {jour[0]} de danger élevé", fr(departs_eleves / jours_eleves, 1) if jours_eleves else "—",
            help=(f"Contexte de la surface par {jour[0]} de danger élevé : {fr(departs_eleves)} départs ÷ "
                  f"{nombre(jours_eleves, *jour)} de niveau 3 ou plus, de juin à septembre." if jours_eleves
                  else f"Contexte de la surface par {jour[0]} de danger élevé : {sans_niveau}."),
        )
        colonnes[2].metric("Éteints à moins de 1 ha", pc((feux["ha"] < 1).mean()),
                           help="Opérationnel du taux d'échappement : feux maîtrisés avant 1 ha.")
        colonnes[3].metric("Grands feux de plus de 100 ha", fr((feux["ha"] > 100).sum()),
                           help="Opérationnel du taux d'échappement et des feux touchant les habitations.")
        colonnes[4].metric("Point d'eau de massif le plus proche",
                           f"{fr(distance_mediane, 1)} km" if pd.notna(distance_mediane) else "—",
                           help=f"Opérationnel de la couverture en eau : distance médiane. Points d'eau : {sources_eau}.")
        if bilan:
            colonnes[5].metric("Bâtiments détruits / endommagés",
                               f"{somme('nb_batiments_detruits')} / {somme('nb_batiments_partiellement_detruits')}",
                               help="Opérationnel des feux touchant les habitations (BDIFF).")
            colonnes[6].metric("Décès", somme("nb_deces"), help="BDIFF.")

    # ---- Filtre croisé : un clic sur une barre filtre les autres graphiques -------------------------
    feux = feux.assign(
        mois_lib=feux["date_heure_alerte"].dt.month.map(dict(enumerate(MOIS, start=1))),
        heure_lib=pd.cut(feux["date_heure_alerte"].dt.hour, HEURES[0], right=False, labels=HEURES[1]).astype(str),
        cause_lib=feux["cause"].fillna("Inconnue"),
    )
    # La clé change avec le territoire, l'année et « Effacer les filtres » : un choix ne survit pas à un autre contexte.
    cles = {col: f"{col}-{territoire}-{annee}-{st.session_state.get('version_filtres', 0)}" for col in FILTRES}
    selection = {col: choix(cle) for col, cle in cles.items()}

    def filtre(sauf=None):
        """Les feux qui passent tous les filtres cliqués, sauf celui du graphique `sauf` (qui garde toutes ses barres)."""
        garde = pd.Series(True, index=feux.index)
        for col, valeurs in selection.items():
            if valeurs and col != sauf:
                garde &= feux[col].isin(valeurs)
        return feux[garde]

    actifs = [v for valeurs in selection.values() for v in valeurs]
    st.caption(
        ":material/touch_app: Clique sur une barre orange pour filtrer les autres graphiques, Maj + clic pour en garder "
        "plusieurs. Les KPI restent sur toute l'année."
        + (f" **Filtre : {liste(actifs)}.**" if actifs else "")
    )
    filtres = filtre()
    if filtres.empty:
        st.info("Aucun départ de feu ne combine ces filtres : clique sur « Effacer les filtres ».")
        return
    mois_choisis = [MOIS.index(m) + 1 for m in selection["mois_lib"]]
    jours_vus = jours[jours["date_jour"].dt.month.isin(mois_choisis)] if mois_choisis else jours

    # ---- Quand et pourquoi les feux partent (prévention) --------------------------------------------
    colonnes = st.columns(3)
    with colonnes[0], st.container(border=True, key="tuile-mois", height="stretch"):
        f = filtre("mois_lib")
        mois = f["mois_lib"].value_counts().reindex(MOIS, fill_value=0)
        pic = [m for m in MOIS if m in mois[mois > 0].nlargest(2).index]  # mois avec départs, dans l'ordre du calendrier
        barres(mois.rename_axis("categorie").reset_index(name="valeur"),
               f"{liste(pic).capitalize()} : {pc(mois[pic].sum() / max(len(f), 1))} des départs", cle=cles["mois_lib"],
               ordonne=True, nom_valeur="Départs de feu")
    with colonnes[1], st.container(border=True, key="tuile-heure", height="stretch"):
        f = filtre("heure_lib")
        heures = f["heure_lib"].value_counts().reindex(HEURES[1], fill_value=0)
        barres(heures.rename_axis("categorie").reset_index(name="valeur"),
               f"{heures.idxmax()} : {pc(heures.max() / max(len(f), 1))} des départs", cle=cles["heure_lib"],
               ordonne=True, horizontal=True, etiquettes=True, nom_valeur="Départs de feu")
    with colonnes[2], st.container(border=True, key="tuile-cause", height="stretch"):
        f = filtre("cause_lib")
        causes = f["cause_lib"].value_counts()
        connues = causes.drop("Inconnue", errors="ignore")
        titre = f"{pc(causes.get('Inconnue', 0) / max(len(f), 1))} de causes inconnues"
        if not connues.empty:
            titre = f"{connues.index[0]} : première cause connue ({nombre(connues.iloc[0], 'départ')}), {titre}"
        barres(causes.rename_axis("categorie").reset_index(name="valeur"), titre, cle=cles["cause_lib"],
               horizontal=True, etiquettes=True, nom_valeur="Départs de feu")

    # ---- Ce qui fait grandir un feu : danger, trajet, eau --------------------------------------------
    colonnes = st.columns(3)
    with colonnes[0], st.container(border=True, key="tuile-niveau", height="stretch"):
        avec_niveau = filtres.dropna(subset=["niveau_danger"])
        if avec_niveau.empty:
            st.markdown("**Part des feux de 1 ha ou plus selon le niveau de danger**")
            st.info(
                f"Aucun départ de feu un jour de niveau publié en {annee}." if jours["niveau_danger"].notna().any()
                else f"{sans_niveau[0].upper()}{sans_niveau[1:]}."
            )
        else:
            parts, message = part_au_dessus(
                avec_niveau, "niveau_danger", ([1, 2, 3, 4, 5], list(NIVEAUX.values())), "au niveau {t}",
                "le niveau de la Météo des forêts",
            )
            barres(parts, message, ordonne=True, etiquettes=True, format_valeur=".0%", nom_valeur="Feux de 1 ha ou plus")
    with colonnes[1], st.container(border=True, key="tuile-trajet", height="stretch"):
        parts, message = part_au_dessus(
            filtres, "minutes_trajet", TRAJETS, "à {t} de la caserne", "le temps de trajet depuis la caserne"
        )
        barres(parts, message, ordonne=True, etiquettes=True, format_valeur=".0%", nom_valeur="Feux de 1 ha ou plus")
    with colonnes[2], st.container(border=True, key="tuile-eau", height="stretch"):
        parts, message = part_au_dessus(
            filtres, "km_point_eau_massif", DISTANCES, "à {t} d'un point d'eau de massif",
            "la distance au point d'eau de massif",
        )
        barres(parts, message, ordonne=True, etiquettes=True, format_valeur=".0%", nom_valeur="Feux de 1 ha ou plus")

    # ---- Où : massifs et végétation -----------------------------------------------------------------
    gauche, droite = st.columns([3, 2])
    with gauche, st.container(border=True, key="tuile-massif", height="stretch"):
        f = filtre("intercommunalite")
        massifs = (
            f.groupby("intercommunalite")
            .agg(departs=("id_feu", "size"), valeur=("ha", lambda s: (s >= 1).sum()), ha=("ha", "sum"))
            .reset_index()
            .rename(columns={"intercommunalite": "categorie"})
            .sort_values(["valeur", "ha"], ascending=False)
        )
        if not massifs.empty and massifs["valeur"].iloc[0] > 0:
            premier = massifs.iloc[0]
            titre = (
                f"{premier['categorie']} : {nombre(premier['valeur'], 'feu', 'feux')} de 1 ha ou plus sur "
                f"{nombre(premier['departs'], 'départ')}, le plus parmi "
                f"{nombre(len(massifs), 'intercommunalité touchée', 'intercommunalités touchées')}"
            )
            barres(massifs.head(10), titre, cle=cles["intercommunalite"], horizontal=True, etiquettes=True,
                   nom_valeur="Feux de 1 ha ou plus",
                   infobulles=[alt.Tooltip("departs:Q", title="Départs de feu"),
                               alt.Tooltip("ha:Q", title="Hectares brûlés", format=",.1f")])
            st.caption("Massif approché par l'intercommunalité de la commune ; les 10 premières.")
        else:
            st.markdown("**Aucun départ de feu de 1 ha ou plus dans une intercommunalité connue.**")
    with droite, st.container(border=True, key="tuile-vegetation", height="stretch"):
        types = {
            "surface_foret_ha": "Forêt",
            "surface_maquis_garrigues_ha": "Maquis et garrigues",
            "surface_autres_naturelles_ha": "Espaces naturels hors forêt",
            "surface_agricole_ha": "Surfaces agricoles",
            "surface_autres_ha": "Autres surfaces",
        }
        brule = filtres[list(types)].sum().rename(index=types)
        brule = brule[brule > 0].sort_values(ascending=False)
        if brule.empty:
            st.markdown("**Végétation brûlée : non renseignée pour ces feux.**")
        else:
            barres(brule.rename_axis("categorie").reset_index(name="valeur"),
                   f"{brule.index[0]} : {pc(brule.iloc[0] / brule.sum())} de la surface brûlée", horizontal=True,
                   etiquettes=True, format_valeur=",.1f", nom_valeur="Hectares brûlés")
            st.caption("Répartition déclarée dans la BDIFF ; le type d'arbres n'y est pas renseigné.")

    # ---- Le seuil : niveau de danger actuel et grille météo pour le redéfinir -----------------------
    mesure = st.segmented_control(
        "Seuil de renforcement, par jour", ["Départs de feu", "Hectares brûlés"], default="Départs de feu",
        key="mesure", help="Ce que comptent les deux graphiques du seuil, par jour.",
    ) or "Départs de feu"
    colonne, quoi, decimales = ("departs", "départ de feu", 2) if mesure == "Départs de feu" else ("surface", "ha brûlés", 1)
    niveaux = par_niveau(jours_vus)
    gauche, droite = st.columns(2)
    with gauche, st.container(border=True, key="tuile-seuil", height="stretch"):
        if niveaux.empty:
            st.markdown(f"**{mesure} {unite} selon le niveau de la Météo des forêts**")
            st.info(f"{sans_niveau[0].upper()}{sans_niveau[1:]}." if not jours["niveau_danger"].notna().any()
                    else f"Aucun niveau vu au moins {JOURS_MINI} {jour[1]} sur cette période.")
        else:
            haut, bas = niveaux.iloc[-1], niveaux.iloc[0]
            titre = (
                f"Niveau {NIVEAUX.get(int(haut['niveau_danger']))} : {fr(haut[colonne], decimales)} {quoi} {unite}, "
                f"contre {fr(bas[colonne], decimales)} au niveau {NIVEAUX.get(int(bas['niveau_danger']))}"
                if len(niveaux) > 1 else f"{mesure} {unite} selon le niveau de la Météo des forêts"
            )
            barres(niveaux[colonne].rename_axis("categorie").reset_index(name="valeur"), titre, ordonne=True,
                   etiquettes=True, format_valeur=f",.{decimales}f", nom_valeur=f"{mesure} {unite}")
            st.caption(f"Niveau prévu la veille ; niveaux vus moins de {JOURS_MINI} {jour[1]} non affichés.")
    with droite, st.container(border=True, key="tuile-grille", height="stretch"):
        grille, moyenne_departs, moyenne_surface = grille_meteo(jours_vus)
        moyenne = moyenne_departs if colonne == "departs" else moyenne_surface
        if not grille[colonne].max() > 0:  # sans case fiable avec des feux, il n'y a pas de « pire case » à citer
            st.markdown("**Redéfinir le seuil : chaleur et humidité**")
            periode = f"sur les mois choisis de {annee}" if mois_choisis else f"en {annee}"
            st.info(f"Pas assez de jours mesurés ou de départs de feu {periode} pour croiser les feux avec la météo : "
                    f"une case demande au moins {JOURS_MINI} jours.")
        else:
            pire = grille.loc[grille[colonne].idxmax()]
            carte_chaleur(
                grille, colonne,
                f"À {pire['temperature']} et {pire['humidite']} d'humidité : {fr(pire[colonne], decimales)} {quoi} "
                f"{unite}, contre {fr(moyenne, decimales)} en moyenne",
                f"{mesure} par jour", f",.{decimales}f",
            )
            st.caption(f"Moyennes des stations Météo-France du département ; cases vides : moins de {JOURS_MINI} jours.")
    if any(selection[col] for col in ("heure_lib", "cause_lib", "intercommunalite")):
        st.caption("Les deux graphiques du seuil ne suivent que le filtre des mois : un jour n'a ni heure, ni cause, ni massif.")

    # ---- Où renforcer : communes loin des secours (le « Où » du pptx, cible des patrouilles et de la colonne) -----
    with st.container(border=True, key="tuile-communes"):
        loin = (
            filtres[filtres["minutes_trajet"] >= 15]
            .groupby(["nom_commune", "code_departement"])
            .agg(
                departs=("id_feu", "size"),
                plus_1ha=("ha", lambda s: (s >= 1).sum()),
                ha=("ha", "sum"),
                km_eau=("km_point_eau_massif", "min"),
                minutes=("minutes_trajet", "min"),
            )
            .reset_index()
            .sort_values(["plus_1ha", "departs", "ha"], ascending=False)
        )
        if loin.empty:
            st.markdown("**Aucun départ de feu à 15 min ou plus des secours.**")
        else:
            st.markdown(
                f"**Où renforcer en priorité ? {nombre(len(loin), 'commune')} avec un départ de feu à 15 min ou plus "
                "des secours, celles aux feux les plus étendus d'abord**"
            )
            st.dataframe(
                loin.head(15).assign(code_departement=lambda d: d["code_departement"].map(noms_departements)),
                hide_index=True,
                width="stretch",
                column_config={
                    "nom_commune": "Commune",
                    "code_departement": "Département",
                    "departs": st.column_config.NumberColumn("Départs de feu"),
                    "plus_1ha": st.column_config.ProgressColumn(
                        "Feux de 1 ha ou plus", format="%d", min_value=0, max_value=int(loin["plus_1ha"].max()) or 1
                    ),
                    "ha": st.column_config.NumberColumn("Surface brûlée (ha)", format="%.1f"),
                    "km_eau": st.column_config.NumberColumn("Point d'eau de massif le plus proche (km)", format="%.1f"),
                    "minutes": st.column_config.NumberColumn("Trajet depuis la caserne (min)", format="%.0f"),
                },
            )
            st.caption("Trajet par la route depuis la caserne la plus proche.")

    if not touches.empty:
        with st.expander(f"Les {nombre(len(touches), 'feu', 'feux')} ayant touché des habitations (BDIFF)"):
            st.dataframe(
                touches.assign(date=touches["date_heure_alerte"].dt.strftime("%d/%m/%Y"))[
                    ["nom_commune", "date", "ha", "nb_batiments_detruits", "nb_batiments_partiellement_detruits", "nb_deces"]
                ],
                hide_index=True,
                width="stretch",
                column_config={
                    "nom_commune": "Commune",
                    "date": "Date",
                    "ha": st.column_config.NumberColumn("Surface brûlée (ha)", format="%.1f"),
                    "nb_batiments_detruits": st.column_config.NumberColumn("Bâtiments détruits"),
                    "nb_batiments_partiellement_detruits": st.column_config.NumberColumn("Bâtiments endommagés"),
                    "nb_deces": st.column_config.NumberColumn("Décès"),
                },
            )

    # ---- Lecture critique : tout est calculé, rien n'est causal -------------------------------------
    with st.expander("Lecture critique : ce que ces chiffres permettent de dire, et ce qu'ils ne permettent pas de dire",
                     icon=":material/fact_check:"):
        dire = [
            f"En {annee}, {nom_territoire} : {nombre(n, 'départ de feu', 'départs de feu')}, dont "
            f"{pc((feux['ha'] < 1).mean())} restés sous 1 ha et {fr((feux['ha'] > 10).sum())} de plus de 10 ha.",
            f"{pc(feux['date_heure_alerte'].dt.dayofweek.isin([5, 6]).mean())} des départs ont lieu le samedi ou le "
            f"dimanche, contre {pc(2 / 7)} (2 jours sur 7) s'ils étaient répartis au hasard.",
        ]
        pas_dire = []
        if n < FEUX_MINI:
            pas_dire.append(f"Des pourcentages fiables : {nombre(n, 'départ de feu', 'départs de feu')}, moins de {FEUX_MINI}.")
        if decision and jours_eleves >= JOURS_MINI:
            dire.append(
                f"De juin à septembre : {fr(surface)} ha brûlés pour {nombre(jours_eleves, *jour)} de danger élevé ou très "
                f"élevé, et {nombre(departs_eleves / jours_eleves, 'départ de feu', 'départs de feu', 1)} par {jour[0]} de "
                "ce niveau."
            )
        niveaux_annee = par_niveau(jours)
        if len(niveaux_annee) >= 2:
            haut, bas = niveaux_annee.iloc[-1], niveaux_annee.iloc[0]
            dire.append(
                f"Jours de niveau {NIVEAUX.get(int(haut['niveau_danger']))} : "
                f"{nombre(haut['departs'], 'départ de feu', 'départs de feu', 2)} et {fr(haut['surface'], 1)} ha brûlés "
                f"{unite} en moyenne ({nombre(haut['jours'], *jour)}), contre {fr(bas['departs'], 2)} et "
                f"{fr(bas['surface'], 1)} ha au niveau {NIVEAUX.get(int(bas['niveau_danger']))} ({nombre(bas['jours'], *jour)})."
            )
        elif jours["niveau_danger"].notna().any():
            pas_dire.append(
                f"À partir de quel niveau déclencher : moins de deux niveaux de la Météo des forêts vus au moins "
                f"{JOURS_MINI} {jour[1]} en {annee}."
            )
        else:
            pas_dire.append(f"À partir de quel niveau déclencher : {sans_niveau}.")
        # La surface par jour de danger élevé se lit d'une saison à l'autre : il faut au moins deux saisons solides.
        saisons = {a: kpi_decision(j) for a, j in jours_territoire.groupby("annee")}
        solides = [a for a, k in saisons.items() if k and k[1] >= JOURS_MINI]
        if len(solides) >= 2:
            dire.append(
                f"Surface par {jour[0]} de danger élevé des saisons d'au moins {JOURS_MINI} {jour[1]} de ce niveau : "
                + liste(f"{a} : {fr(saisons[a][0] / saisons[a][1], 1)} ha" for a in solides) + "."
            )
        else:
            pas_dire.append(
                f"Si les dégâts baissent à météo égale : il faut au moins deux saisons d'au moins {JOURS_MINI} {jour[1]} "
                "de danger élevé ; " + (f"la base en a {fr(len(solides))} ({liste(str(a) for a in solides)})." if solides
                                        else "la base n'en a aucune.")
            )
        pas_dire += [
            "Combien de minutes compte l'intervention entière : le trajet depuis la caserne est mesuré, pas l'alerte ni "
            "le départ.",
            "Quelle part de la forêt est couverte en eau : on mesure la part des départs de feu près d'un point d'eau.",
            "Qu'une option (prévisions, points d'eau, débroussaillement) réduit les surfaces : aucun chiffre ici ne compare "
            "des feux avec et sans l'option. Un écart entre feux proches et loin d'une caserne ou d'un point d'eau est une "
            "corrélation, pas une preuve.",
        ]
        gauche, droite = st.columns(2)
        gauche.markdown("**Permettent de dire**\n" + "\n".join(f"- {phrase}" for phrase in dire))
        droite.markdown("**Ne permettent pas de dire**\n" + "\n".join(f"- {phrase}" for phrase in pas_dire))
        st.caption(
            f"{nom_territoire}, {annee}. Confiance : **solide**, au moins {FEUX_MINI} départs, {JOURS_MINI} jours de danger "
            f"élevé ou {GRANDS_FEUX_MINI} feux de 1 ha ou plus derrière le chiffre ; **fragile**, en dessous ; **proxy**, "
            "une autre mesure remplace celle de la fiche ; **non mesuré**, la donnée manque. Surface par jour de danger "
            "élevé : niveau prévu la veille, jours sans niveau publié exclus avec leurs feux"
            + (" ; sur la région, un jour compte une fois par département." if territoire == "NA" else ".")
            + f" {surfaces_estimees[0].upper()}{surfaces_estimees[1:]} ; {nombre(sans_surface, 'feu', 'feux')} sans "
            "surface, exclus. Surface brûlée ≈ départs × taux d'échappement × surface moyenne d'un feu de 1 ha ou plus"
            + (f" : {fr(n)} × {pc(grands / n, 1)} × {fr(echappes.mean())} ha ≈ {fr(echappes.sum())} ha, sur "
               f"{fr(feux['ha'].sum())} ha brûlés dans l'année." if grands else ".")
        )

    with st.expander("Options de la décision et limites", icon=":material/info:"):
        st.markdown(
            "| Option | Branche de l'arbre | Pourquoi |\n|---|---|---|\n"
            "| Prévisions | Taux d'échappement | "
            "Savoir où et quand le risque est fort permet de placer les pompiers à l'avance et d'arriver plus vite. |\n"
            "| Création de points d'eau | Couverture en eau des massifs | "
            "Aucun effet mesuré en Gironde : près d'un point d'eau, les feux ne passent pas moins souvent 1 ha "
            "(onglet Synthèse, mesure 4). |\n"
            "| Débroussaillement | Feux touchant les habitations, grands feux de plus de 100 ha | "
            "Moins de végétation : le feu se propage moins vite et atteint moins les maisons. |"
        )
        causes_annee = feux["cause"].fillna("Inconnue").value_counts()
        st.markdown(
            "- **Feux géants** : il en faut plusieurs pour savoir à quel niveau ils partent. La Météo des forêts n'est "
            + (f"dans la base que depuis {MOIS[debut.month - 1]} {debut.year}" if pd.notna(debut) else "pas dans la base")
            + " : pour les années d'avant, la remplacer par l'IFM (fiche 1).\n"
            "- **Massifs** : approchés par l'intercommunalité ; la liste des massifs DFCI est à demander.\n"
            "- **Pins** : pas de carte récente des essences. La BD Forêt V2 de l'IGN est antérieure aux feux de 2022 en "
            "Gironde ; la BD Forêt V3 n'est encore qu'un jeu de test.\n"
            f"- **Cause** : inconnue pour {pc(causes_annee.get('Inconnue', 0) / n)} des départs dans la BDIFF.\n"
            f"- **Surfaces estimées** : {surfaces_estimees}. Un feu de 0,9 ou 1,1 ha peut changer de côté du seuil de "
            "1 ha selon l'estimation.\n"
            f"- **Petits effectifs** : {nombre(grands, 'feu', 'feux')} de 1 ha ou plus en {annee} ; lisser sur 3 à 5 ans.\n"
            "- **Lieu du feu** : la BDIFF ne donne que la commune. La distance au point d'eau part du centre de la surface "
            "brûlée quand on a le contour du feu (surtout les grands feux), sinon du centre de la commune ; le trajet part "
            "toujours du centre de la commune.\n"
            "- **Temps de trajet** : itinéraire en voiture (OSRM), sans le temps d'alerte ni de départ ; un camion roule "
            "moins vite sur les pistes forestières.\n"
            f"- **Points d'eau et casernes** : OpenStreetMap, incomplet en forêt. Points d'eau complétés par ceux des SDIS "
            f"{liste(sdis)} ; ailleurs, à remplacer par les données DFCI et SDIS.\n"
            "- **Météo** : moyenne des stations du département, pas la météo exacte au lieu du feu.\n"
            "- **Corrélation** : un lien entre distance et taille du feu ne prouve pas que l'un cause l'autre."
        )
    st.caption(
        "Sources : BDIFF (feux, dégâts, causes), Météo-France (Météo des forêts, température, humidité), "
        f"OpenStreetMap (casernes, points d'eau), SDIS {liste(sdis)} par PIGMA (points d'eau), OSRM (temps de trajet), "
        "geo.api.gouv.fr (communes, intercommunalités). Arbre et fiches des indicateurs : KPI.pdf."
    )
