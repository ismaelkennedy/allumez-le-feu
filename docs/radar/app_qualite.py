"""Page Streamlit : qualité des données par source (ISO/IEC 25012).

D'où viennent les informations :
- Les règles, seuils, résultats, statuts et bilans : docs/regles_qualite.md (lus par radar_qualite.py).
  Les notes du radar sont CALCULÉES à partir de ces statuts, rien n'est saisi à la main.
- La description des sources : docs/radar/data_qualite/sources.csv (à modifier à la main).
- Les colonnes importantes et leurs règles : docs/radar/data_qualite/colonnes.csv (à modifier à la main ; la colonne
  regle_remplissage ne sert plus pour l'instant).

Lancer depuis la racine du projet :
    streamlit run docs/radar/app_qualite.py
"""

import html
import re
from pathlib import Path

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from radar_qualite import (CARACTERISTIQUES, REGLES, SEUIL_POINT_FAIBLE, lire_bilans, lire_regles,
                           lire_statuts, moyennes, sources_mesurees)

DOSSIER = Path(__file__).resolve().parent / "data_qualite"

# ---- Réglages -----------------------------------------------------------------------------------

GIRONDE = "#257de0"
TEXTE = "#191919"
GRIS = "#666666"
TRAIT = "#e6e6e6"

# Statut d'une règle (symbole lu dans le fichier) -> libellé pour les règles et pour les colonnes.
REGLE = {"✅": "✅ respectée", "⚠": "⚠️ alerte", "❌": "❌ échec"}
COLONNE = {"✅": ("🟢", "Bon"), "⚠": ("🟠", "À surveiller"), "❌": ("🔴", "Problème")}
ORDRE = {"❌": 0, "⚠": 1, "✅": 2}

QUESTIONS = {
    "C": "Les cases sont-elles remplies ?",
    "E": "Les valeurs sont-elles justes ?",
    "H": "Les données se contredisent-elles ?",
    "A": "Les données sont-elles récentes ?",
    "P": "Le niveau de détail suffit-il ?",
    "L": "A-t-on le droit de les utiliser ?",
}
POLICE = dict(family="Source Sans Pro, Segoe UI, Arial", size=13, color=TEXTE)
SANS_OUTILS = {"displayModeBar": False}

st.set_page_config(page_title="Qualité des données", layout="wide")
st.markdown(
    f"""
    <style>
      #MainMenu, footer, [data-testid="stToolbar"], [data-testid="stDecoration"] {{display: none;}}
      [data-testid="stHeader"] {{background: transparent;}}
      .block-container {{padding-top: 2.2rem; padding-bottom: 4rem; max-width: 1180px;}}
      h1 {{font-weight: 650; letter-spacing: -0.015em; color: {TEXTE};}}
      .intro {{color: {GRIS}; font-size: 1.05rem; line-height: 1.6; max-width: 860px; margin: .2rem 0 1.6rem 0;}}
      .section {{font-size: .78rem; font-weight: 600; text-transform: uppercase; letter-spacing: .07em;
                 color: {GRIS}; margin: 2.2rem 0 .7rem 0;}}
      .sous {{color: {GRIS}; font-size: .9rem; margin: -.3rem 0 .6rem 0;}}

      .description {{font-size: 1.02rem; line-height: 1.6; color: {TEXTE}; max-width: 900px; margin: .7rem 0 .2rem 0;}}
      .bloc {{border-left: 3px solid {GIRONDE}; padding: 2px 0 2px 14px; margin: 0 0 18px 0;}}
      .bloc .titre {{font-size: .76rem; font-weight: 600; text-transform: uppercase; letter-spacing: .07em;
                     color: {GRIS}; margin-bottom: 4px;}}
      .bloc .contenu {{font-size: .98rem; line-height: 1.55; color: {TEXTE};}}
      .bloc ul {{margin: 0; padding-left: 1.1rem;}}
      .bloc li {{margin: 2px 0;}}
      .bloc .q {{color: {GRIS};}}

      table.qualite {{width: 100%; border-collapse: collapse; font-size: .92rem; border: none;}}
      table.qualite tr, table.qualite th, table.qualite td {{border: none; background: #fff;}}
      table.qualite th {{text-align: left; font-weight: 600; color: {GRIS}; font-size: .74rem; text-transform: uppercase;
                         letter-spacing: .06em; padding: 9px 10px; border-bottom: 1px solid #d9d9d9;}}
      table.qualite td {{padding: 11px 10px; border-bottom: 1px solid #f0f0f0; vertical-align: top;
                         color: {TEXTE}; line-height: 1.5;}}
      table.qualite td.fort {{font-weight: 600;}}
      table.qualite td.etroit {{white-space: nowrap;}}
      table.qualite td.gris, table.qualite .gris {{color: {GRIS}; font-size: .86rem;}}
      table.qualite code, .note code {{font-family: inherit; font-size: 1em; font-weight: 600; background: none;
                                      color: inherit; padding: 0;}}
      .note {{color: {GRIS}; font-size: .85rem; line-height: 1.5; margin-top: .6rem;}}

      .stTabs [data-baseweb="tab-list"] {{gap: 6px; border-bottom: 1px solid {TRAIT};}}
      .stTabs [data-baseweb="tab"] {{padding: 10px 14px; font-weight: 550;}}
    </style>
    """,
    unsafe_allow_html=True,
)

# ---- Données ------------------------------------------------------------------------------------

texte_regles = REGLES.read_text(encoding="utf-8")
regles = lire_regles(texte_regles)
bilans = lire_bilans(texte_regles)
notes = moyennes(lire_statuts(texte_regles))
infos = pd.read_csv(DOSSIER / "sources.csv", sep=";", dtype=str, keep_default_na=False).set_index("source")
colonnes = pd.read_csv(DOSSIER / "colonnes.csv", sep=";", dtype=str, keep_default_na=False)
sources = [s for s in sources_mesurees(notes) if s in infos.index]
DIMENSIONS = list(CARACTERISTIQUES)

POURCENT = r"(\d+(?:,\d+)?)\s*%"


def nombre(texte):
    return float(texte.replace(",", "."))


def pourcent(valeur):
    """38.1 -> « 38,1 % » ; 100.0 -> « 100 % »."""
    return f"{valeur:.1f}".replace(".0", "").replace(".", ",") + " %"


def resultat_na(resultat):
    """Partie « Nouvelle-Aquitaine » d'un résultat, seulement si elle est écrite dans le fichier."""
    texte = resultat.replace("**", "")
    if "(33 et NA)" in texte:
        return texte.split("(33 et NA)")[0].strip()
    na = re.search(r"NA :\s*([^·]+)", texte)
    return na.group(1).strip().rstrip(".") if na else None


def lisible(texte):
    """Texte du fichier de règles -> HTML sûr, avec 33 et NA écrits en toutes lettres."""
    texte = texte.replace("(33 et NA)", "(Gironde et Nouvelle-Aquitaine)")
    texte = re.sub(r"(^|· |\. )33 :", r"\1Gironde :", texte)
    texte = re.sub(r"(^|· |\. )NA :", r"\1Nouvelle-Aquitaine :", texte)
    texte = html.escape(texte)
    texte = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", texte)
    return re.sub(r"`(.+?)`", r"<code>\1</code>", texte)


def points_faibles(source):
    faibles = [(v, l) for l, v in notes[source].items() if v is not None and v < SEUIL_POINT_FAIBLE]
    return [l for _, l in sorted(faibles)]


def verdict(source, court=False):
    texte = bilans.get(source, "")
    if court:
        texte = texte.split(". ")[0].rstrip(".")
    return texte.replace("avec ces limites à annoncer dans le rendu", "avec des limites à annoncer")


# ---- Graphiques ---------------------------------------------------------------------------------

def radar(source):
    noms = [CARACTERISTIQUES[d] for d in DIMENSIONS]
    valeurs = [notes[source][d] * 100 if notes[source][d] is not None else None for d in DIMENSIONS]
    survol = [f"{QUESTIONS[d]}<br>" + (f"{pourcent(v)} des règles respectées" if v is not None else "non mesuré")
              for d, v in zip(DIMENSIONS, valeurs)]
    fig = go.Figure(go.Scatterpolar(
        r=valeurs + valeurs[:1], theta=noms + noms[:1], name="Gironde", mode="lines+markers",
        fill="toself", fillcolor="rgba(37,125,224,0.12)", connectgaps=False,
        line=dict(color=GIRONDE, width=2), marker=dict(size=8, color=GIRONDE, line=dict(color="white", width=2)),
        customdata=survol + survol[:1], hovertemplate="<b>%{theta}</b><br>%{customdata}<extra></extra>",
    ))
    fig.update_layout(
        height=420, margin=dict(l=70, r=70, t=30, b=50), paper_bgcolor="white", font=POLICE,
        showlegend=True, legend=dict(orientation="h", x=0.5, xanchor="center", y=-0.08),
        polar=dict(
            bgcolor="white",
            radialaxis=dict(range=[0, 100], tickvals=[25, 50, 75, 100], ticksuffix=" %", ticks="", angle=60, tickangle=0,
                            tickfont=dict(size=10, color="#999"), gridcolor="#e3e3e3", showline=False),
            angularaxis=dict(direction="clockwise", rotation=90, ticks="", gridcolor="#e3e3e3", linecolor="#d9d9d9"),
        ),
    )
    return fig


# ---- Tableaux -----------------------------------------------------------------------------------

def tableau_colonnes(source):
    lignes = []
    for _, c in colonnes[colonnes.source == source].iterrows():
        numeros = c.regles.split()
        mesurees = [n for n in numeros if regles[source].get(n, {}).get("statut")]
        if not mesurees:
            qualite, constat = "non mesuré", "non mesuré"
        else:
            pire = min(mesurees, key=lambda n: ORDRE[regles[source][n]["statut"]])
            detail = regles[source][pire]
            icone, libelle = COLONNE[detail["statut"]]
            qualite = f"{icone} {libelle}"
            constat = f'<div class="gris">{lisible(detail["regle"])}</div>{lisible(detail["resultat"])}'
        lignes.append(f'<tr><td class="fort">{html.escape(c.colonne)}</td><td class="etroit">{qualite}</td>'
                      f'<td>{constat}</td><td class="gris">{", ".join(numeros)}</td></tr>')
    return ('<table class="qualite"><thead><tr><th style="width:22%">Colonne</th><th style="width:14%">Qualité</th>'
            "<th>Ce qu'on a constaté</th><th style=\"width:11%\">Règles</th></tr></thead><tbody>"
            + "".join(lignes) + "</tbody></table>")


def tableau_regles(source):
    lignes = []
    for numero, detail in regles[source].items():
        gironde = REGLE.get(detail["statut"], "non mesuré")
        na = resultat_na(detail["resultat"])
        seuil = "–" if detail["seuil"] in ("", "–") else lisible(detail["seuil"])
        lignes.append(
            f'<tr><td class="fort">{numero}</td><td>{CARACTERISTIQUES[numero[0]]}</td>'
            f'<td>{lisible(detail["regle"])}</td><td>{seuil}</td><td>Alerter</td>'
            f'<td><div class="etroit">{gironde}</div><div class="gris">{lisible(detail["resultat"])}</div></td>'
            f'<td>{lisible(na) if na else "non mesuré"}</td></tr>'
        )
    return ('<table class="qualite"><thead><tr><th>Règle</th><th>Dimension</th><th style="width:26%">Ce qu\'on vérifie</th>'
            "<th>Seuil</th><th>Si non respectée</th><th style=\"width:24%\">Gironde</th><th>Nouvelle-Aquitaine</th>"
            "</tr></thead><tbody>" + "".join(lignes) + "</tbody></table>")


# ---- Page ---------------------------------------------------------------------------------------

st.title("Qualité des données")
st.markdown(
    '<p class="intro">Avant d\'utiliser une source pour répondre à notre question, on vérifie qu\'on peut lui faire '
    "confiance. Chaque source est évaluée selon la norme ISO/IEC 25012, sur six dimensions : complétude, exactitude, "
    "cohérence, actualité, précision et conformité. Les mesures portent sur la Gironde, avec la Nouvelle-Aquitaine "
    "en comparaison quand elle a été mesurée.</p>",
    unsafe_allow_html=True,
)

for onglet, source in zip(st.tabs(sources), sources):
    with onglet:
        info = infos.loc[source]
        gauche, droite = st.columns([1, 1], gap="large")
        with gauche:
            st.plotly_chart(radar(source), config=SANS_OUTILS, theme=None, key=f"radar-{source}")
        with droite:
            faibles = points_faibles(source)
            surveiller = ("<ul>" + "".join(f'<li><b>{CARACTERISTIQUES[d]}</b> ({pourcent(notes[source][d] * 100)}) '
                                           f'<span class="q">— {QUESTIONS[d]}</span></li>' for d in faibles)
                          + "</ul>") if faibles else "Aucune dimension sous 75 %."
            st.markdown(
                f'<div class="bloc" style="margin-top:1.4rem"><div class="titre">La source</div>'
                f'<div class="contenu">{html.escape(info.description)}</div></div>'
                f'<div class="bloc"><div class="titre">Producteur</div>'
                f'<div class="contenu">{html.escape(info.producteur)}</div></div>'
                f'<div class="bloc"><div class="titre">Verdict</div>'
                f'<div class="contenu">{lisible(verdict(source))}</div></div>'
                f'<div class="bloc"><div class="titre">À surveiller</div>'
                f'<div class="contenu">{surveiller}</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="section">Qualité des colonnes</div>', unsafe_allow_html=True)
        st.markdown(tableau_colonnes(source), unsafe_allow_html=True)
        st.markdown('<p class="note">Quand plusieurs règles portent sur une colonne, on affiche la moins bonne.</p>',
                    unsafe_allow_html=True)

        with st.expander("Voir les règles testées"):
            st.markdown(tableau_regles(source), unsafe_allow_html=True)
