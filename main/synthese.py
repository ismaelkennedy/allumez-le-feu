"""Synthèse pour les métiers : les 3 diapos du pptx « Feux de forêt en Gironde KPI et recommandations » (version du
10 décembre 2026), qui fait foi (textes, ordre). Chaque chiffre tiré de la base est recalculé ici, avec la logique de
notebooks/analyse_kpi.ipynb ; les constantes externes viennent du même notebook (cellules 27, 31 et 34) et de
docs/kpi/methode_calculs.md.
"""

import math

import streamlit as st

from donnees import BASE, charger_feux, charger_jours
from tableau_de_bord import fr, pc

SEUIL_IFM = 21.3                      # début de la classe « élevé » d'EFFIS
ANNEES_IFM = (2016, 2019)             # période de l'IFM citée par le pptx (diapo 2)
# Résultats IFM 2016-2019 du notebook (docs/kpi/methode_calculs.md, P1) : 156 jours d'IFM ≥ 21,3 en 4 ans, qui
# comptent 67 des 126 feux de 1 ha ou plus ; par feu, 65 feux de 1 ha ou plus sur 269 au-dessus du seuil, 61 sur 395
# en dessous. shortcut: utilisés tant que la base locale n'a pas l'IFM (compte Copernicus) ; ensuite tout est recalculé.
IFM_NOTEBOOK = {"jours": 156, "ans": 4, "echappes_haut": 67, "echappes": 126, "haut": (65, 269), "bas": (61, 395)}
# Les 3 zones isolées du pptx (notes de la diapo 2) : intercommunalités des communes à 15 min ou plus des secours.
ZONES = {
    "sud du massif landais": ["CC du Sud Gironde", "CC du Bazadais", "CC Convergence Garonne", "CC du Val de l'Eyre"],
    "Médoc": ["CC Médoc Atlantique", "CC Médoc Coeur de Presqu'île"],
    "nord du Bassin": ["CA du Bassin d'Arcachon Nord (COBAN)"],
}
SAUMOS_HA = 39_800                    # feu de Saumos, 22 juillet 2026 : ministère de l'Agriculture, 6 août 2026 [C8]
# Coût public d'un hectare (notebook, cellule 27) : Cour des comptes 2023 [C1], Sénat n° 856 [C2].
COUT_HA = (517 + 144 + 2000, 517 + 144 + 4000)                   # €/ha
COLONNE, HEURE_SPV = (4529, 6964), (8.61, 10.43)                 # €/jour [C1], €/h (arrêté du 26/09/2023) [C3]
HEURES_PATROUILLE, EQUIPE = 122 * 8, 4   # juin-septembre (122 jours) de 12 h à 20 h, équipe de 4 (cellule 31)
# Après le feu (cellule 34) : 2 M m³ brûlés sur 20 800 ha en 2022 [C2] à 53 €/m³ [C7] ; 1,02 Mt de CO₂ sur
# 5 000 ha, rabais de 22 %, 35 €/t [C6].
BOIS_HA = 2_000_000 / 20_800 * 53
CARBONE_HA = 1_020_000 / 5_000 * (1 - 0.22) * 35


def creneau(alertes):
    """Juin à septembre, de 12 h à 20 h : alertes de 12:00 à 19:59."""
    return alertes.dt.month.between(6, 9) & alertes.dt.hour.between(12, 19)


def hasard(a, n1, b, n2):
    """Probabilité que l'écart entre deux taux (a sur n1, b sur n2) soit dû au hasard : khi² 2 × 2 sans correction,
    1 degré de liberté, p = erfc(√(khi² ÷ 2))."""
    c, d = n1 - a, n2 - b
    khi2 = (n1 + n2) * (a * d - c * b) ** 2 / (n1 * n2 * (a + b) * (c + d))
    return math.erfc(math.sqrt(khi2 / 2))


def eviter(cout):
    """Hectares à éviter par an pour se rembourser : coût ÷ coût d'un hectare (sans hypothèse d'efficacité)."""
    return cout[0] / COUT_HA[1], cout[1] / COUT_HA[0]


def calculer(feux, jours):
    """Tous les chiffres des 3 diapos. feux et jours : Gironde seulement."""
    e = feux["ha"] >= 1
    ecart = lambda g: hasard(e[g].sum(), g.sum(), e[~g].sum(), (~g).sum())  # noqa: E731
    n_ans = feux["annee"].nunique()
    ha_an = feux["ha"].sum() / n_ans
    zone = (feux["minutes_trajet"] >= 15) & feux["intercommunalite"].isin([i for z in ZONES.values() for i in z])
    dans = creneau(feux["date_heure_alerte"])
    eau = feux["km_point_eau_massif"] < 1
    heures = HEURES_PATROUILLE * EQUIPE
    c = {
        "periode": f"{feux['annee'].min()}-{feux['annee'].max()}", "departs": len(feux), "eteints": 1 - e.mean(),
        "top3": feux["ha"].nlargest(3).sum() / feux["ha"].sum(),
        "cout_feux": (ha_an * COUT_HA[0], ha_an * COUT_HA[1]), "saumos": (SAUMOS_HA * COUT_HA[0], SAUMOS_HA * COUT_HA[1]),
        "communes_zones": feux.loc[zone, "code_commune"].nunique(), "taux_zones": e[zone].mean(),
        "taux_ailleurs": e[~zone].mean(), "p_zones": ecart(zone),
        "creneau_echappes": e[dans].sum() / e.sum(), "taux_creneau": e[dans].mean(), "taux_hors": e[~dans].mean(),
        "p_creneau": ecart(dans),
        "taux_eau": e[eau].mean(), "taux_loin_eau": e[~eau].mean(),
        "patrouilles": (heures * HEURE_SPV[0], heures * HEURE_SPV[1]),
    }

    # La colonne ifm existe dès le dbt build, mais reste vide tant que l'IFM n'est pas téléchargé.
    periode = lambda t: t[t["annee"].between(*ANNEES_IFM) & t["ifm"].notna()] if "ifm" in t.columns else t.iloc[:0]  # noqa: E731
    j, f = periode(jours), periode(feux)
    if j.empty:
        n = IFM_NOTEBOOK
        jours_haut, ans, echappes_haut, echappes, haut, bas = (
            n["jours"], n["ans"], n["echappes_haut"], n["echappes"], n["haut"], n["bas"])
    else:
        ef, fort = f["ha"] >= 1, f["ifm"] >= SEUIL_IFM
        jours_haut, ans = (j["ifm"] >= SEUIL_IFM).sum(), j["annee"].nunique()
        echappes_haut, echappes = j.loc[j["ifm"] >= SEUIL_IFM, "nb_departs_1ha"].sum(), j["nb_departs_1ha"].sum()
        haut, bas = (ef[fort].sum(), fort.sum()), (ef[~fort].sum(), (~fort).sum())
    jours_an = round(jours_haut / ans)   # le notebook arrondit au jour avant de chiffrer la colonne
    colonne = (jours_an * COLONNE[0], jours_an * COLONNE[1])
    # Plan = mesures 1 + 2, en k€ arrondis comme docs/kpi/methode_calculs.md (34 + 177 = 211 k€).
    plan = [round(c["patrouilles"][i] / 1e3) * 1e3 + round(colonne[i] / 1e3) * 1e3 for i in (0, 1)]
    un_pc = SAUMOS_HA / 100
    c.update(
        jours_an=jours_an, colonne=colonne, plan=plan, part_echappes=echappes_haut / echappes,
        taux_haut=haut[0] / haut[1], taux_bas=bas[0] / bas[1], p_ifm=hasard(*haut, *bas),
        part_plan=sum(plan) / sum(c["cout_feux"]),   # « environ 2 % » : milieu du plan ÷ milieu du coût des feux
        un_pc=un_pc, ans_plan=(un_pc * COUT_HA[0] / plan[1], un_pc * COUT_HA[1] / plan[0]),
    )
    return c


assert eviter((COUT_HA[1], COUT_HA[0])) == (1, 1)
# Même taux dans les deux groupes : aucun écart, p = 1 ; 10 sur 10 contre 0 sur 10 : p < 0,1 %.
assert hasard(1, 2, 5, 10) == 1
assert hasard(10, 10, 0, 10) < 0.001


# ---- Affichage : du HTML simple, stylé par style.css sous .st-key-synthese -----------------------------------
def k_euros(cout):
    return f"{fr(cout[0] / 1e3)} à {fr(cout[1] / 1e3)} k€"  # insécable : l'unité reste avec son chiffre


def m_euros(cout, decimales=1):
    return f"{fr(cout[0] / 1e6, decimales)} à {fr(cout[1] / 1e6, decimales)} M€"


def diapo(surtitre, corps, source, titre="", sous_titre="", classe=""):
    st.html(
        f'<section class="syn-diapo {classe}"><p class="syn-surtitre">{surtitre}</p>'
        + (f'<h2 class="syn-titre">{titre}</h2>' if titre else "")
        + (f'<p class="syn-sous-titre">{sous_titre}</p>' if sous_titre else "")
        + f'{corps}<p class="syn-source">{source}</p></section>'
    )


def carte(chiffre, texte, etiquette="", principal=False, kpi=""):
    return (f'<div class="syn-carte{" syn-principal" if principal else ""}">'
            + (f'<p class="syn-kpi">KPI · {kpi}</p>' if kpi else "")
            + (f'<p class="syn-etiquette">{etiquette}</p>' if etiquette else "")
            + f'<p class="syn-chiffre">{chiffre}</p><p class="syn-legende">{texte}</p></div>')


def afficher():
    if not BASE.exists():
        st.info("Construis la base pour afficher la synthèse : voir « Lancer le pipeline » dans README.md.")
        return
    feux, jours = charger_feux(), charger_jours()
    c = calculer(feux[feux["code_departement"] == "33"], jours[jours["code_departement"] == "33"])
    eco, eco_colonne = eviter(c["patrouilles"]), eviter(c["colonne"])
    zones = ", ".join(ZONES)
    pmax = max(c["p_zones"], c["p_creneau"], c["p_ifm"])
    hasard_txt = (f"moins de {pc(0.01)}" if pmax < 0.01 else f"moins de {pc(0.05)}" if pmax < 0.05
                  else f"jusqu'à {pc(pmax)}")

    with st.container(key="synthese"):
        diapo(
            "LE PARADOXE · 22 JUILLET 2026, SAUMOS",
            '<div class="syn-cartes syn-cartes-d">'
            + carte(pc(c["eteints"]), "des départs de feu sont éteints avant 1 ha : le SDIS 33 gagne presque toujours"
                    f'<b class="syn-kpi-nom">KPI de décision : le taux d\'échappement, {pc(1 - c["eteints"], 1)} '
                    f"(1 feu sur {round(1 / (1 - c['eteints']))})</b>", principal=True)
            + carte("3 feux", f"sur {fr(c['departs'])} font {pc(c['top3'])} de la surface brûlée de "
                              f"{c['periode'].replace('-', ' à ')} : tout se joue sur les rares feux qui passent 1 ha")
            + carte(m_euros(c["saumos"], 0), "de coût public pour Saumos 2026, soit plus de dix ans du coût moyen des "
                                            "feux en Gironde")
            + "</div>"
            '<p class="syn-question"><b>Notre question :</b> dans les forêts de pins de Gironde, très fréquentées '
            "l'été, dans quels massifs et à quel niveau de danger un départ de feu risque-t-il le plus de devenir "
            "géant, et comment le SDIS 33 peut-il adapter son intervention et sa prévention pour l'arrêter avant "
            "1 hectare ?</p>",
            f"Sources : BDIFF {c['periode']} ({fr(c['departs'])} feux) · ministère de l'Agriculture, 6 août 2026 · "
            "coût par hectare : Cour des comptes 2023, Sénat 2022",
            titre=f"{fr(SAUMOS_HA)} hectares en quelques jours.",
            sous_titre="Plus que les dix années précédentes réunies.",
            classe="syn-sombre",
        )

        diapo(
            f"L'ENQUÊTE · {fr(c['departs'])} DÉPARTS DE FEU ANALYSÉS",
            '<div class="syn-cartes">'
            + carte(f"{len(ZONES)} zones", f"<b>{zones[0].upper()}{zones[1:]}</b> : {c['communes_zones']} communes à "
                                           f"15 min ou plus des secours. <b>{pc(c['taux_zones'])}</b> des feux y passent "
                                           f"1 ha, contre {pc(c['taux_ailleurs'])} ailleurs.", "Où",
                    kpi="départs hors portée")
            + carte("12 h-20 h", f"De juin à septembre : <b>{pc(c['creneau_echappes'])}</b> des feux qui passent 1 ha. "
                                 f"{pc(c['taux_creneau'])} d'échappement, contre {pc(c['taux_hors'])} le reste du temps.",
                    "Quand", kpi="départs par créneau")
            + carte(f"IFM ≥ {fr(SEUIL_IFM, 1)}", f"Environ {c['jours_an']} jours par an, presque tous l'été : "
                                                 f"<b>{pc(c['part_echappes'])}</b> des feux qui passent 1 ha. "
                                                 f"{pc(c['taux_haut'])} d'échappement, contre {pc(c['taux_bas'])}.",
                    "À quel danger", kpi="seuil d'IFM")
            + "</div>"
            '<div class="syn-surprise"><p class="syn-kpi">KPI · test de l\'eau</p><p class="syn-etiquette">Surprise</p>'
            '<p>Les points d\'eau en forêt ne protègent '
            f"pas : à moins de 1 km d'un point d'eau, {pc(c['taux_eau'])} des feux passent 1 ha, contre "
            f"{pc(c['taux_loin_eau'])} ailleurs. Le réflexe « plus de points d'eau » ne tient pas.</p></div>",
            f"Écarts Où, Quand et À quel danger : {hasard_txt} de probabilité d'être dus au hasard · BDIFF "
            f"{c['periode']}, IFM Copernicus {ANNEES_IFM[0]}-{ANNEES_IFM[1]} (classes EFFIS), casernes OpenStreetMap, "
            "trajets OSRM",
            titre="Le prochain grand feu a une adresse, une heure et un seuil",
            classe="syn-accent",
        )

        # Comme la diapo : mesures 1 et 2 en gras ; impact en vert (petit coût), orange (gros coût) ou gris.
        lignes = [
            ("syn-fort", f"1 · Patrouilles d'été dans les {c['communes_zones']} communes isolées, 12 h-20 h, juin à "
                         f"septembre ({fr(HEURES_PATROUILLE)} h)",
             "syn-petit", "Gros impact · petit coût", k_euros(c["patrouilles"]), f"{fr(eco[0])} à {fr(eco[1])} ha"),
            ("syn-fort", f"2 · Alerte rouge : les {c['jours_an']} jours où l'IFM dépasse {fr(SEUIL_IFM, 1)}, une colonne "
                         f"de renfort placée dans les {len(ZONES)} zones isolées ({zones})",
             "syn-gros", "Gros impact · gros coût", k_euros(c["colonne"]),
             f"{fr(eco_colonne[0])} à {fr(eco_colonne[1])} ha"),
            ("", "3 · <b>Géolocaliser chaque départ et noter sa cause</b> : indispensable pour mesurer l'effet du plan",
             "", "Impact indirect · petit coût", "faible", "—"),
            ("", "4 · <b>Arrêter</b> de créer des points d'eau sur le seul critère de distance : aucun effet mesuré",
             "", "Petit impact · coût élevé : à arrêter", "économie", "—"),
        ]
        tableau = ('<table class="syn-table"><thead><tr><th>Mesure, par priorité</th><th>Impact · coût</th>'
                   "<th>Coût par an</th><th>Se rembourse dès</th></tr></thead><tbody>"
                   + "".join(f'<tr class="{fort}"><td>{m}</td><td class="syn-impact {ton}">{i}</td><td>{k}</td>'
                             f"<td>{h}</td></tr>" for fort, m, ton, i, k, h in lignes)
                   + "</tbody></table>")
        calcul = (f"Plan (mesures 1 + 2) : <b>{m_euros(c['plan'], 2)} par an</b>. Les feux coûtent "
                  f"<b>{m_euros(c['cout_feux'])} par an</b> d'argent public en Gironde. Saumos 2026 : "
                  f"{m_euros(c['saumos'], 0)} ; en éviter 1 % ({fr(round(c['un_pc'], -2))} ha) paie "
                  f"<b>{fr(c['ans_plan'][0])} à {fr(c['ans_plan'][1])} ans</b> de plan.")
        diapo(
            "LE PLAN · CE QUE LE SDIS 33 PEUT FAIRE DÈS L'ÉTÉ 2027",
            tableau
            + '<div class="syn-cartes syn-cartes-2">'
            '<div class="syn-carte syn-calcul"><p class="syn-etiquette">Le calcul · KPI surface évitable et ROI</p>'
            f'<p class="syn-legende">{calcul}</p>'
            "</div>"
            '<div class="syn-carte"><p class="syn-etiquette">Après le feu</p><p class="syn-legende">Saumos a brûlé en '
            f"2022 puis en 2026. Récolter le bois vite (jusqu'à {fr(round(BOIS_HA, -2))} €/ha) et replanter "
            f"autrement, financé par le carbone ({fr(round(CARBONE_HA, -2))} €/ha).</p></div></div>",
            "Coûts : Cour des comptes 2023 (renforts), arrêté du 26/09/2023 (heure de pompier) · Après-feu : Sénat 2022, "
            "I4CE 2025, France Bois Forêt 2026",
            titre=(f"Un plan à {fr(c['plan'][0] / 1e6, 2)}-{fr(c['plan'][1] / 1e6, 2)} M€ par an : environ "
                   f"{pc(c['part_plan'])} de ce que coûtent les feux"),
        )
