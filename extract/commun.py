"""Outils partagés par tous les scripts d'extraction.

Chaque script d'extraction :
  1. télécharge un fichier source et le dépose TEL QUEL dans data/raw/<source>/ (couche raw) ;
  2. ne réécrit pas un fichier identique (idempotence : relancer ne change rien) ;
  3. laisse une trace dans le journal de chargement data/raw/_journal_chargement.csv.
"""

import csv
import gzip
import hashlib
import time
from datetime import datetime, timezone
from pathlib import Path

import requests

RACINE = Path(__file__).resolve().parent.parent
RAW = RACINE / "data" / "raw"
BASE = RACINE / "data" / "warehouse" / "feux.duckdb"
JOURNAL = RAW / "_journal_chargement.csv"
COLONNES_JOURNAL = [
    "date_extraction",
    "source",
    "fichier",
    "url",
    "statut",
    "taille_octets",
    "nb_lignes",
    "sha256",
]

# Codes INSEE des 12 départements de Nouvelle-Aquitaine (comparaison régionale demandée par la commande).
DEPARTEMENTS_NA = ["16", "17", "19", "23", "24", "33", "40", "47", "64", "79", "86", "87"]

ENTETES_HTTP = {"User-Agent": "projet-etudiant-feux-de-foret (pipeline de donnees)"}


def telecharger_contenu(url, essais=4, donnees=None):
    """Renvoie le contenu de `url` (en POST si `donnees`, ex. requête Overpass).

    Réessaie si le serveur est surchargé (429, 5xx) ou injoignable.
    """
    for essai in range(1, essais + 1):
        try:
            if donnees is None:
                reponse = requests.get(url, headers=ENTETES_HTTP, timeout=300)
            else:
                reponse = requests.post(url, data=donnees, headers=ENTETES_HTTP, timeout=300)
            if reponse.status_code in (429, 500, 502, 503, 504):
                raise requests.HTTPError(f"HTTP {reponse.status_code}", response=reponse)
            reponse.raise_for_status()
            return reponse.content
        except (requests.ConnectionError, requests.Timeout, requests.HTTPError) as erreur:
            statut = getattr(getattr(erreur, "response", None), "status_code", None)
            erreur_definitive = statut is not None and statut not in (429, 500, 502, 503, 504)
            if erreur_definitive or essai == essais:
                raise
            attente = 15 * essai
            print(f"  {erreur} - nouvel essai dans {attente} s ({essai}/{essais - 1})")
            time.sleep(attente)


def ressources_data_gouv(identifiant_jeu):
    """Liste des fichiers d'un jeu data.gouv.fr (titre, url, format...).

    On passe par l'API plutôt que par des URL écrites en dur : si le producteur
    ajoute un fichier (ex. mdf_2027) ou change d'hébergement, le script le suit.
    """
    url = f"https://www.data.gouv.fr/api/1/datasets/{identifiant_jeu}/"
    reponse = requests.get(url, headers=ENTETES_HTTP, timeout=60)
    reponse.raise_for_status()
    return reponse.json()["resources"]


def compter_lignes(chemin):
    """Nombre de lignes du fichier (décompressé s'il est en .gz), titres compris."""
    ouvrir = gzip.open if chemin.suffix == ".gz" else open
    with ouvrir(chemin, "rb") as fichier:
        return sum(1 for _ in fichier)


def empreinte(contenu):
    return hashlib.sha256(contenu).hexdigest()


def ecrire_journal(ligne):
    """Ajoute une ligne au journal de chargement (crée le fichier et ses titres au besoin)."""
    JOURNAL.parent.mkdir(parents=True, exist_ok=True)
    nouveau = not JOURNAL.exists()
    with open(JOURNAL, "a", newline="", encoding="utf-8") as fichier:
        ecrivain = csv.DictWriter(fichier, fieldnames=COLONNES_JOURNAL)
        if nouveau:
            ecrivain.writeheader()
        ecrivain.writerow(ligne)


def deposer_dans_raw(source, nom_fichier, url):
    """Télécharge `url` vers data/raw/<source>/<nom_fichier>, sans écraser un fichier identique."""
    return deposer_contenu(source, nom_fichier, telecharger_contenu(url), url)


def deposer_contenu(source, nom_fichier, contenu, url):
    """Écrit `contenu` dans data/raw/<source>/<nom_fichier>, sans écraser un fichier identique.

    Séparé de deposer_dans_raw pour les sources qui ne se téléchargent pas en un seul appel
    (ex. BDIFF : formulaire puis archive ZIP dont on extrait le CSV).

    Statuts notés dans le journal :
      - nouveau  : le fichier n'existait pas ;
      - modifié  : le producteur a publié une nouvelle version (empreinte différente) ;
      - inchangé : même empreinte, le fichier n'est pas réécrit.
    """
    destination = RAW / source / nom_fichier
    nouvelle_empreinte = empreinte(contenu)

    if not destination.exists():
        statut = "nouveau"
    elif empreinte(destination.read_bytes()) == nouvelle_empreinte:
        statut = "inchangé"
    else:
        statut = "modifié"

    if statut != "inchangé":
        destination.parent.mkdir(parents=True, exist_ok=True)
        fichier_temporaire = destination.with_suffix(destination.suffix + ".part")
        fichier_temporaire.write_bytes(contenu)
        fichier_temporaire.replace(destination)  # écriture atomique : jamais de fichier à moitié écrit

    nb_lignes = compter_lignes(destination)
    ecrire_journal(
        {
            "date_extraction": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": source,
            "fichier": str(destination.relative_to(RACINE)),
            "url": url,
            "statut": statut,
            "taille_octets": len(contenu),
            "nb_lignes": nb_lignes,
            "sha256": nouvelle_empreinte,
        }
    )
    print(f"  {destination.relative_to(RACINE)} : {statut} ({len(contenu) // 1024} Ko, {nb_lignes} lignes)")
    return destination


def lire_base(requete):
    """Résultat d'une requête SQL sur la base DuckDB, en DataFrame pandas.

    Pour les scripts qui partent des feux déjà rattachés par dbt (contours) : à lancer après `dbt build`.
    Ouverture en lecture seule et fermeture immédiate : DuckDB refuse l'écriture (dbt build)
    tant qu'un autre programme garde le fichier ouvert.
    """
    import duckdb

    if not BASE.exists():
        raise SystemExit(f"{BASE.relative_to(RACINE)} introuvable : lancer d'abord `dbt build`.")
    with duckdb.connect(str(BASE), read_only=True) as connexion:
        return connexion.sql(requete).df()
