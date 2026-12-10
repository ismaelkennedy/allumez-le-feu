"""Radar de la qualité des données : une image par source.

Les notes sont calculées à partir des statuts écrits dans docs/regles_qualite.md :
    OK = 1   ·   Partiel = 0,5   ·   Non = 0   ·   « – » (pas mesuré) = non compté
Pour chaque source et chaque caractéristique ISO 25012, la note est la moyenne
des règles de cette caractéristique. Le numéro de la règle donne sa caractéristique :
C = complétude, E = exactitude, H = cohérence, A = actualité, P = précision, L = conformité.

Lancer depuis la racine du projet :
    python docs/radar/radar_qualite.py
Les images sont enregistrées dans docs/radar/images/.
"""

import re
import unicodedata
from datetime import date
from pathlib import Path

import matplotlib

matplotlib.use("Agg")  # pas de fenêtre : on enregistre des images
import matplotlib.pyplot as plt
import numpy as np

RACINE = Path(__file__).resolve().parents[2]
REGLES = RACINE / "docs" / "regles_qualite.md"
DOSSIER_IMAGES = Path(__file__).resolve().parent / "images"

CARACTERISTIQUES = {
    "C": "Complétude",
    "E": "Exactitude",
    "H": "Cohérence",
    "A": "Actualité",
    "P": "Précision",
    "L": "Conformité",
}
NOTES = {"✅": 1.0, "⚠": 0.5, "❌": 0.0}
# Le fichier de règles écrit les statuts en mots ; les anciens symboles restent acceptés.
MOTS = {"OK": "✅", "Partiel": "⚠", "Non": "❌"}


def symbole(case):
    """Statut d'une case -> ✅ / ⚠ / ❌, ou None si ce n'est pas un statut."""
    case = case.strip().replace("️", "")
    case = MOTS.get(case, case)
    return case if case in NOTES else None
SEUIL_POINT_FAIBLE = 0.75  # en dessous, la caractéristique est signalée « à surveiller »

# Style : une seule teinte, grille discrète, texte gris foncé.
BLEU = "#257de0"
TEXTE = "#191919"
TEXTE_2 = "#666666"
GRILLE = "#d9d9d9"


# ---- Lecture des règles -----------------------------------------------------------------------

def lire_statuts(texte):
    """Renvoie {source: {lettre: [notes]}} à partir des sections 2 à 7 de regles_qualite.md."""
    statuts = {}
    source = None
    for ligne in texte.splitlines():
        titre = re.match(r"^## ([2-7])\. (.+)$", ligne)
        if titre:
            source = titre.group(2).split(" – ")[0].split(" (")[0].strip()
            statuts[source] = {lettre: [] for lettre in CARACTERISTIQUES}
            continue
        if ligne.startswith("## "):
            source = None
        if source is None:
            continue
        regle = re.match(r"^\| ([CEHAPL])\d+ \|", ligne)
        if not regle:
            continue
        cases = ligne.strip().strip("|").split("|")
        # On cherche le statut parmi les statuts connus seulement : un « – » peut aussi être un seuil.
        statut = next((symbole(case) for case in cases if symbole(case)), None)
        if statut is not None:
            statuts[source][regle.group(1)].append(NOTES[statut])
    return statuts


def lire_regles(texte):
    """Renvoie {source: {numéro: {regle, resultat, statut}}} pour les sections 2 à 6
    (tableaux « # | Règle | Seuil | Résultat | Statut | Décision »)."""
    regles = {}
    source = None
    for ligne in texte.splitlines():
        titre = re.match(r"^## ([2-7])\. (.+)$", ligne)
        if titre:
            source = titre.group(2).split(" – ")[0].split(" (")[0].strip()
            regles[source] = {}
            continue
        if ligne.startswith("## "):
            source = None
        if source is None or not re.match(r"^\| [CEHAPL]\d+ \|", ligne):
            continue
        cases = [case.strip() for case in ligne.strip().strip("|").split("|")]
        if len(cases) != 6:
            continue  # tableau d'un autre format (OpenStreetMap)
        numero, regle, seuil, resultat, statut, _decision = cases
        regles[source][numero] = {"regle": regle, "seuil": seuil, "resultat": resultat,
                                  "statut": symbole(statut)}
    return regles


def lire_bilans(texte):
    """Renvoie {source: première phrase du « Bilan » de la section}, telle qu'écrite dans regles_qualite.md."""
    bilans = {}
    source = None
    attente = False
    for ligne in texte.splitlines():
        titre = re.match(r"^## ([2-7])\. (.+)$", ligne)
        if titre:
            source = titre.group(2).split(" – ")[0].split(" (")[0].strip()
            continue
        if ligne.startswith("### Bilan"):
            attente = True
            continue
        if attente and ligne.strip():
            bilans[source] = ligne.strip().rstrip(" :").replace("**", "")
            attente = False
    return bilans


def moyennes(statuts):
    """Note moyenne par caractéristique ; None si aucune règle mesurée."""
    return {
        source: {lettre: (sum(n) / len(n) if n else None) for lettre, n in par_lettre.items()}
        for source, par_lettre in statuts.items()
    }


def sources_mesurees(notes):
    """Sources dont au moins la moitié des caractéristiques ont été mesurées.
    (OpenStreetMap n'a pour l'instant que sa licence de vérifiée : la dessiner serait trompeur.)"""
    return [s for s, n in notes.items() if sum(v is not None for v in n.values()) >= len(CARACTERISTIQUES) / 2]


def points_faibles(notes_source):
    """Caractéristiques sous le seuil, de la plus faible à la moins faible."""
    faibles = [(v, CARACTERISTIQUES[l]) for l, v in notes_source.items() if v is not None and v < SEUIL_POINT_FAIBLE]
    return [nom for _, nom in sorted(faibles)]


def verdict(notes_source):
    faibles = points_faibles(notes_source)
    if not faibles:
        return "Aucun point faible"
    return "À surveiller : " + ", ".join(nom.lower() for nom in faibles)


# ---- Dessin -----------------------------------------------------------------------------------

def nom_fichier(source):
    sans_accent = unicodedata.normalize("NFKD", source).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", sans_accent.lower()).strip("-") + ".png"


def dessiner_source(source, notes_source, dossier=DOSSIER_IMAGES):
    lettres = list(CARACTERISTIQUES)
    angles = np.linspace(0, 2 * np.pi, len(lettres), endpoint=False)
    valeurs = np.array([notes_source[l] if notes_source[l] is not None else 0 for l in lettres])
    boucle_angles = np.append(angles, angles[0])
    boucle_valeurs = np.append(valeurs, valeurs[0])

    plt.rcParams["font.family"] = ["Segoe UI", "Arial", "DejaVu Sans"]
    fig = plt.figure(figsize=(6, 7), dpi=200, facecolor="white")
    ax = fig.add_axes([0.16, 0.17, 0.68, 0.60], polar=True)
    ax.set_facecolor("white")
    ax.set_theta_offset(np.pi / 2)  # première caractéristique en haut
    ax.set_theta_direction(-1)      # sens des aiguilles d'une montre

    # Grille discrète : cercles à 0,25 · 0,5 · 0,75 · 1, sans chiffres.
    ax.set_ylim(0, 1)
    ax.set_yticks([0.25, 0.5, 0.75, 1])
    ax.set_yticklabels([])
    ax.yaxis.grid(True, color=GRILLE, linewidth=0.8)
    ax.xaxis.grid(True, color=GRILLE, linewidth=0.8)
    ax.spines["polar"].set_color(GRILLE)
    ax.spines["polar"].set_linewidth(0.8)

    ax.set_xticks(angles)
    etiquettes = []
    for l in lettres:
        nom = CARACTERISTIQUES[l]
        etiquettes.append(nom + ("\n(non mesurée)" if notes_source[l] is None else ""))
    ax.set_xticklabels(etiquettes, color=TEXTE, fontsize=11)
    ax.tick_params(axis="x", pad=14)

    ax.fill(boucle_angles, boucle_valeurs, color=BLEU, alpha=0.15, zorder=2)
    ax.plot(boucle_angles, boucle_valeurs, color=BLEU, linewidth=2, zorder=3)
    ax.scatter(angles, valeurs, s=46, color=BLEU, edgecolor="white", linewidth=2, zorder=4)

    fig.text(0.07, 0.94, source, fontsize=17, fontweight="semibold", color=TEXTE, ha="left")
    fig.text(0.07, 0.905, verdict(notes_source), fontsize=11, color=TEXTE_2, ha="left")
    fig.text(
        0.07, 0.03,
        f"Qualité des données (ISO 25012) · centre = aucune règle respectée, bord = toutes respectées\n"
        f"D'après docs/regles_qualite.md · {date.today():%d/%m/%Y}",
        fontsize=8, color=TEXTE_2, ha="left", linespacing=1.5,
    )

    dossier.mkdir(parents=True, exist_ok=True)
    chemin = dossier / nom_fichier(source)
    fig.savefig(chemin, facecolor="white")
    plt.close(fig)
    return chemin


def generer_images():
    """Calcule les notes et enregistre une image par source. Renvoie {source: (chemin, verdict)}."""
    notes = moyennes(lire_statuts(REGLES.read_text(encoding="utf-8")))
    return {
        source: (dessiner_source(source, notes[source]), verdict(notes[source]))
        for source in sources_mesurees(notes)
    }


if __name__ == "__main__":
    import sys

    sys.stdout.reconfigure(encoding="utf-8")  # accents lisibles dans le terminal Windows
    for source, (chemin, texte) in generer_images().items():
        print(f"{source} — {texte}\n    {chemin}")
