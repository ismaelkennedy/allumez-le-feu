# Procédure : récupérer la BDIFF

La BDIFF (Base de données sur les incendies de forêt en France) n'a pas d'API ni de lien de téléchargement direct : le portail passe par un formulaire de recherche.

## Cas normal : automatique

```bash
python extract/extract_bdiff.py              # France entière, de 2016 à l'année dernière
python extract/extract_bdiff.py 2006 2025    # autre période
```

Le script reproduit ce que fait le navigateur : il envoie les filtres au formulaire, télécharge l'export ZIP, en extrait le CSV et vérifie que le nombre de feux est bien celui annoncé par le portail. Le CSV est déposé dans `data/raw/bdiff/incendies_france_<début>_<fin>.csv`.

## Si l'automatique ne marche plus : téléchargement manuel

À utiliser si le portail change de structure (message d'erreur du script).

1. Ouvrir <https://bdiff.agriculture.gouv.fr/incendies>.
2. Dans les filtres :
   - cocher **France entière** (comparaison Gironde / région / France demandée par la commande) ;
   - **Période de répétition** : de **2016** à **l'année dernière** ;
   - laisser le type de feu par défaut (**feux de forêt**).
3. Cliquer sur **Rechercher**, puis noter le nombre d'incendies affiché (ex. « 27444 incendies »).
4. Cliquer sur l'export **ZIP** et enregistrer le fichier (ex. `~/Téléchargements/incendies.zip`).
5. Lancer :

   ```bash
   python extract/extract_bdiff.py --zip ~/Téléchargements/incendies.zip
   ```

   Le script extrait le CSV, vérifie que le nombre de feux correspond à celui indiqué dans l'en-tête du fichier, le dépose dans `data/raw/bdiff/` et l'inscrit dans le journal de chargement.

6. Vérifier que le nombre de feux affiché par le script est celui noté à l'étape 3.

## Obstacles rencontrés

| Date | Obstacle | Cause | Contournement |
|---|---|---|---|
| 17/11/2026 | Lignes d'informations avant les titres de colonnes (2 ou 3 selon l'export) | Le portail y écrit les critères de sélection | Le script et le staging cherchent la ligne qui commence par `Année;` au lieu de sauter un nombre fixe de lignes |
| 29/11/2026 | Erreur `CERTIFICATE_VERIFY_FAILED` en Python, alors que le site s'ouvre dans un navigateur | Le serveur envoie un certificat intermédiaire qui ne correspond pas au sien (« GEANT OV RSA CA 4 » au lieu de « GEANT TLS RSA 1 »). Les navigateurs récupèrent le bon tout seuls, Python non | Le script télécharge l'intermédiaire manquant à l'adresse indiquée dans le certificat du portail et l'ajoute aux autorités de confiance. **La vérification HTTPS n'est jamais désactivée.** Si le serveur est corrigé, le script le détecte et revient au fonctionnement normal |
| 29/11/2026 | Le ZIP n'a jamais la même empreinte, même sans nouvelle donnée | Il est regénéré à chaque export | On conserve le CSV qu'il contient, dont l'empreinte ne change que si les données changent (idempotence) |

## Points à connaître pour l'analyse

- **2026 n'est pas disponible** : le portail ne publie une année qu'une fois terminée (le feu de Saumos de juillet 2026 n'y est pas).
- Surfaces en **m²** (÷ 10 000 pour les hectares).
- Identifiant d'un feu : `Année` + `Numéro` + `Département` (le numéro seul n'est pas unique).
- **Pas de licence ouverte** (mentions légales du site, section 7) : usage personnel, associatif ou professionnel seulement, pas d'usage commercial ni publicitaire, données non modifiées ; citer **https://bdiff.agriculture.gouv.fr** comme source, avec la mention « droits de reproduction réservés et strictement limités ». La fiche data.gouv.fr de la BDIFF (2006-2022) affiche la Licence Ouverte 2.0, mais nos fichiers viennent du site : on applique ses conditions, les plus strictes.
- **2024 semble incomplète** : en Gironde, 29 feux pour 175 feux de végétation du SDIS (17 %), contre 24 % à 38 % les autres années (`fct_controle_sdis_bdiff`). Calculer les indicateurs avec et sans 2024.
