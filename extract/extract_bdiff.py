"""Extraction : BDIFF, base de données sur les incendies de forêt en France.

Contenu  : un incendie de forêt par ligne : date de première alerte, commune, surfaces, cause.
Source   : portail bdiff.agriculture.gouv.fr (IGN pour le ministère de l'Agriculture),
           Licence Ouverte 2.0. Citer « bdiff.agriculture.gouv.fr » comme source.
Sortie   : data/raw/bdiff/incendies_france_<début>_<fin>.csv (le CSV de l'export, tel quel).
Sert à   : où partent les feux (zones à renforcer) et, croisé avec la Météo des forêts,
           à quel niveau de l'indice ils partent (seuil du dispositif renforcé).

Périmètre : France entière, pour comparer la Gironde à la région et au reste du territoire
            (demandé par la commande). Feux de forêt uniquement (filtre par défaut du portail).

Le portail n'a pas d'API ni de lien direct : il passe par un formulaire. Le script reproduit
ce que fait le navigateur :
  1. il envoie les filtres au formulaire (les filtres sont gardés dans la session) ;
  2. il télécharge l'export ZIP de cette session ;
  3. il en extrait le CSV et vérifie que le nombre de feux est celui annoncé par le portail.
Le ZIP est regénéré à chaque export (son empreinte change toujours) : on dépose le CSV,
dont l'empreinte ne change que si les données changent. Les 2 PDF du ZIP (définitions,
mentions légales) sont de la documentation, pas des données : non conservés.

Si le portail change et que l'export automatique échoue, voir docs/procedures/bdiff.md :
téléchargement manuel, puis  python extract/extract_bdiff.py --zip chemin/vers/incendies.zip

Usage    : python extract/extract_bdiff.py                 -> de 2016 à l'année dernière
           python extract/extract_bdiff.py 2006 2025       -> période choisie
           python extract/extract_bdiff.py --zip fichier.zip   -> export téléchargé à la main
"""

import argparse
import io
import re
import ssl
import sys
import zipfile
from datetime import date

import certifi
import requests

from commun import ENTETES_HTTP, RACINE, deposer_contenu

SOURCE = "bdiff"
PORTAIL = "https://bdiff.agriculture.gouv.fr"
# Première année retenue : 10 saisons, assez pour voir si les zones touchées sont stables
# d'une année à l'autre. Le portail remonte à 1973 si besoin.
ANNEE_DEBUT_DEFAUT = 2016
# Le portail ne publie une année qu'une fois terminée : la plus récente est l'année dernière.
ANNEE_FIN_DEFAUT = date.today().year - 1

# Obstacle constaté le 29/11/2026 : le serveur du portail envoie un certificat intermédiaire
# qui ne correspond pas à son certificat (« GEANT OV RSA CA 4 » au lieu de « GEANT TLS RSA 1 »).
# Les navigateurs vont chercher le bon intermédiaire eux-mêmes, Python non : erreur
# CERTIFICATE_VERIFY_FAILED. Contournement : on ajoute l'intermédiaire manquant, publié par
# l'autorité qui l'a émis (adresse indiquée dans le certificat du portail), aux autorités de
# confiance habituelles. La vérification HTTPS reste complète : on ne la désactive jamais.
INTERMEDIAIRE_MANQUANT = "http://crt.harica.gr/HARICA-GEANT-TLS-R1.cer"
BUNDLE_CORRIGE = RACINE / "data" / ".cache" / "ca_bdiff.pem"


def verification_https():
    """Autorités de confiance pour le portail : celles par défaut, ou complétées si le serveur est mal configuré."""
    try:
        requests.head(PORTAIL, headers=ENTETES_HTTP, timeout=60)
        return True  # le serveur a été corrigé : vérification standard
    except requests.exceptions.SSLError:
        pass
    if not BUNDLE_CORRIGE.exists():
        der = requests.get(INTERMEDIAIRE_MANQUANT, headers=ENTETES_HTTP, timeout=60).content
        BUNDLE_CORRIGE.parent.mkdir(parents=True, exist_ok=True)
        BUNDLE_CORRIGE.write_text(open(certifi.where()).read() + "\n" + ssl.DER_cert_to_PEM_cert(der))
    print("  certificat du portail incomplet : intermédiaire manquant ajouté (vérification HTTPS maintenue)")
    return str(BUNDLE_CORRIGE)


def exporter_depuis_portail(annee_debut, annee_fin):
    """Renvoie (contenu du ZIP, nombre de feux annoncé par le portail, URL de la recherche)."""
    session = requests.Session()
    session.headers.update(ENTETES_HTTP)
    session.verify = verification_https()
    filtres = {
        "if[fr]": "1",  # France entière
        "if[periodeAnnees][anneeDeb]": str(annee_debut),
        "if[periodeAnnees][anneeFin]": str(annee_fin),
        "if[submit]": "",
    }
    recherche = session.get(f"{PORTAIL}/incendies", params=filtres, timeout=300)
    recherche.raise_for_status()
    trouve = re.search(r"([\d\s \xa0]+)\s+incendies", recherche.text)
    if not trouve:
        raise RuntimeError("Nombre de feux introuvable dans la page de résultats : le portail a changé ?")
    nb_annonce = int(re.sub(r"\D", "", trouve.group(1)))

    archive = session.get(f"{PORTAIL}/incendies/zip", timeout=600)
    archive.raise_for_status()
    if "zip" not in archive.headers.get("Content-Type", ""):
        raise RuntimeError(f"L'export n'est pas un ZIP ({archive.headers.get('Content-Type')})")
    return archive.content, nb_annonce, recherche.url


def extraire_csv(contenu_zip):
    with zipfile.ZipFile(io.BytesIO(contenu_zip)) as archive:
        noms = [n for n in archive.namelist() if n.lower().endswith(".csv")]
        if len(noms) != 1:
            raise RuntimeError(f"Un seul CSV attendu dans le ZIP, trouvé : {noms}")
        return archive.read(noms[0])


def compter_feux(contenu_csv):
    """Nombre de feux dans le CSV, et nombre annoncé dans son en-tête.

    Le CSV commence par quelques lignes d'informations (critères de sélection, nombre de feux)
    avant la ligne des titres « Année;Numéro;... ». Leur nombre varie : on cherche la ligne des titres.
    """
    lignes = contenu_csv.decode("utf-8-sig").splitlines()
    titres = next((i for i, l in enumerate(lignes) if l.startswith("Année;")), None)
    if titres is None:
        raise RuntimeError("Ligne des titres « Année;... » introuvable : le format a changé ?")
    entete = "\n".join(lignes[:titres])
    trouve = re.search(r"critères de sélection : (\d+)", entete)
    nb_entete = int(trouve.group(1)) if trouve else None
    nb_lignes = sum(1 for l in lignes[titres + 1 :] if l.strip())
    return nb_lignes, nb_entete, entete


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("annee_debut", nargs="?", type=int, default=ANNEE_DEBUT_DEFAUT)
    parser.add_argument("annee_fin", nargs="?", type=int, default=ANNEE_FIN_DEFAUT)
    parser.add_argument("--zip", help="export ZIP téléchargé à la main sur le portail")
    args = parser.parse_args()

    if args.zip:
        print(f"BDIFF : export manuel {args.zip}")
        with open(args.zip, "rb") as fichier:
            contenu_zip = fichier.read()
        nb_annonce, url = None, f"{PORTAIL}/incendies (export manuel)"
    else:
        print(f"BDIFF : France entière, feux de forêt, {args.annee_debut} à {args.annee_fin}")
        contenu_zip, nb_annonce, url = exporter_depuis_portail(args.annee_debut, args.annee_fin)

    contenu_csv = extraire_csv(contenu_zip)
    nb_lignes, nb_entete, entete = compter_feux(contenu_csv)

    # Contrôle de non-perte : le fichier contient bien tous les feux annoncés.
    for attendu, origine in ((nb_annonce, "le portail"), (nb_entete, "l'en-tête du CSV")):
        if attendu is not None and attendu != nb_lignes:
            sys.exit(f"Export incomplet : {nb_lignes} feux dans le fichier, {attendu} annoncés par {origine}.")

    if args.zip:
        # La période vient des critères notés dans l'en-tête du CSV.
        periode = re.search(r"(\d{4}),(\d{4})", entete)
        debut, fin = periode.groups() if periode else ("periode", "inconnue")
    else:
        debut, fin = args.annee_debut, args.annee_fin

    deposer_contenu(SOURCE, f"incendies_france_{debut}_{fin}.csv", contenu_csv, url)
    print(f"  contrôle : {nb_lignes} feux, conformes au nombre annoncé")


if __name__ == "__main__":
    main()
