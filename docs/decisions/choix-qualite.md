# Choix sur la qualité des données

> **Décision** : la qualité de chaque source est mesurée avec des **règles écrites à l'avance** (`docs/regles_qualite.md`), classées selon les 6 dimensions de la norme **ISO/IEC 25012**. Les règles qui peuvent être recontrôlées à chaque chargement sont des **tests dbt** (`tests/qualite/`), tous **en mode alerte**.
> Les tests bloquants et la suppression des données sous le seuil ne sont pas retenus : une donnée douteuse est **signalée**, puis le groupe décide quoi en faire.
> **Plan B** : passer un test en mode bloquant (`severity: error`) si une erreur, sur une colonne clé, rend un résultat faux sans que personne ne la voie.

| | |
|---|---|
| Date | 2026-12-10 |
| Rédigé par | Rim Zougarh (responsable qualité des données) |
| Statut | Proposé, à valider par le groupe |

---

## 1. En une phrase

**Les règles disent ce qu'on attend de chaque source, les tests dbt le revérifient à chaque chargement, le groupe décide quoi faire de ce qui est signalé.**

```
RÈGLES                       CONTRÔLE                       SIGNALEMENT                  DÉCISION
regles_qualite.md   ──►      tests/qualite/ (dbt)    ──►    WARN dans dbt build   ──►    cette fiche
(seuils écrits avant         à chaque dbt build             (nombre de lignes            (validé / proposé)
de regarder le résultat)     Gironde par défaut             concernées)
        │
        └──►  page Streamlit qualité (docs/radar/) : les résultats mesurés, par source et par colonne
```

## 2. Rôle de chaque élément

### Retenus

| Élément | À quoi il sert |
|---|---|
| **`docs/regles_qualite.md`** | Pour chaque source : les règles, le seuil, le résultat mesuré en Gironde et en Nouvelle-Aquitaine, et ce qu'on propose. Classées en complétude, exactitude, cohérence, actualité, précision et conformité (ISO/IEC 25012) |
| **Tests dbt `tests/qualite/`** | 10 tests qui revérifient les règles à chaque `dbt build` : BDIFF C3, C6, E3, E5, H3 · Météo des forêts C2 · météo quotidienne C1, E3, H3 · Interventions des SDIS C1. Les autres règles testables sont déjà couvertes par les tests de Melissa (`tests/staging/`, `models/staging/_staging.yml`) |
| **`macros/departements_qualite.sql`** | Choisit la zone contrôlée : la Gironde par défaut, toute la région en option |
| **Page Streamlit `docs/radar/`** | Montre la qualité par source et par colonne, pour le groupe et le jury |
| **`docs/conformite_rgpd.md`, `docs/licences_sources.md`** | Données personnelles et droits de réutilisation de chaque source |

### Écartés

| Choix | Ce qu'il ferait | Pourquoi pas ici |
|---|---|---|
| **Tests bloquants** (`severity: error`) | Arrêter le pipeline au premier problème | Les problèmes trouvés sont des états connus des sources (causes peu remplies, petites surfaces). Bloquer empêcherait toute l'équipe de travailler, sans rien corriger |
| **Supprimer les lignes sous le seuil** | Garder une base « propre » | On perdrait des feux réels (un feu de 1 m² ou marqué « données partielles » reste un feu). Une donnée est signalée, jamais supprimée |
| **Great Expectations, Soda** | Outils dédiés aux tests de qualité | dbt est imposé par le cours et fait déjà les tests. Un deuxième outil serait à installer et à apprendre pour rien |
| **Contrôler toute la France** | Mesurer toutes les sources partout | Notre question porte sur la Gironde ; la région sert à comparer |

## 3. Pourquoi le mode alerte

1. **Les sources sont publiques et on ne peut pas les corriger.** Si la BDIFF n'a pas de cause pour 62 % des feux, aucun blocage n'y changera rien. Ce qui compte, c'est que le groupe le sache et en tienne compte dans l'analyse.
2. **Une alerte se voit.** Elle apparaît en jaune dans le résumé de `dbt build`, avec le nombre de lignes concernées. On lance seulement les tests qualité avec `dbt test --select path:tests/qualite`.
3. **Les alertes connues ne doivent pas noyer les nouvelles.** Quand une décision est prise, le test est adapté : en Gironde, 2021 et 2024 ne sont plus signalés dans C6, puisque le groupe a décidé de les garder. Le test n'alerte donc que sur une nouvelle année anormale.
4. **Un seuil sert à vérifier, jamais à supprimer.** Les seuils sont fixés d'après l'usage de la donnée, avant de regarder le résultat, et on ne les baisse pas pour qu'une donnée passe.

### Comment les tests sont réglés

| Réglage | Pourquoi |
|---|---|
| Zone : la Gironde par défaut. Pour la région : `dbt test --select path:tests/qualite --vars "{departements_qualite: ['16','17','19','23','24','33','40','47','64','79','86','87']}"` | C'est la zone de notre question |
| Le test SDIS C1 contrôle toujours les 12 départements de la région | Cette source sert à situer la Gironde dans la région |
| BDIFF : seulement 2016 et après | Les mesures de `regles_qualite.md` portent sur 2016-2025. La BDIFF peut être exportée depuis 2006, ce qui changerait les pourcentages |
| C3 (cause) et E5 (données partielles) alertent à chaque fois | C'est voulu : ce sont des états connus de la BDIFF, on suit leur évolution à chaque nouvel export |

### Limites connues

- **`TX` ≥ `TN` n'est pas testé** : la température minimale n'est pas chargée.
- **OpenStreetMap n'a pas de règle mesurée** : il faudrait la liste officielle des casernes du SDIS 33 pour comparer.
- **Les seuils de la météo quotidienne C1** (10 stations avec `TX`, 5 avec `UN`) sont pensés pour la Gironde : sur toute la région, un petit département peut alerter.
- **Une base qui n'a pas été rechargée** depuis les derniers ajouts de `dev` sort les tests météo quotidienne et SDIS en erreur (table absente). Il faut d'abord recharger la base comme l'indique le README.

## 4. Décisions prises sur les données

| Décision | Validée par | Règle |
|---|---|---|
| On garde 2021 et 2024 dans la BDIFF. Ce sont surtout des années calmes, les Interventions des SDIS le confirment. Pour 2024, la baisse est plus forte dans la BDIFF : à signaler quand on parle de tendances | Le groupe | BDIFF C6 |
| Les colonnes décès et bâtiments touchés peuvent être affichées feu par feu (aucune donnée sur une personne vivante, risque faible). Voir `docs/conformite_rgpd.md` | Hoa, le 08/12/2026 | BDIFF L2 |
| On garde toutes les stations météo, avec une colonne « station complète : oui / non » | Le groupe | Météo quotidienne C2 |
| On n'utilise pas la BD Forêt V2 : la carte date de 2010-2013 et montre encore comme forêt les 30 000 ha brûlés en 2022. Pour savoir si un feu a touché la forêt, on prend `Surface forêt` de la BDIFF | Le groupe (Hoa) | BD Forêt A1 |
| Les seuils de la section 9 de `regles_qualite.md` (100 % pour les colonnes clés, 90 %, 70 %, 5 %, 50 % de la moyenne, corrélation 0,7…) | Moi, à présenter au groupe | Section 9 |

## 5. Ce que proposent les règles, et ce qui est en place

| Proposition de `regles_qualite.md` | Règle | En place (décembre 2026) |
|---|---|---|
| Détecter le séparateur, unifier le nom de colonne du département, écrire le code sur 2 caractères | Météo des forêts H2 | Oui : `extract/charger_raw.py` (séparateur détecté à la lecture) et `stg_meteo_des_forets.sql` |
| Le niveau `niveau_j1` vaut pour le lendemain de la date du bulletin (+1 jour) | Météo des forêts P2 | Oui : `stg_meteo_des_forets.sql` |
| Compléter l'historique de l'indice (IFM de Copernicus) | Météo des forêts C3 | Oui : `stg_ifm_copernicus.sql`, `int_ifm_departement_jour.sql` |
| Enlever le séparateur des milliers avant de convertir en nombre | SDIS E1 | Oui : `stg_sdis_interventions.sql` |
| Codes département sur 2 caractères, en majuscules ; BSPP et BMPM hors de notre zone | SDIS H2 | Oui : `stg_sdis_interventions.sql` (BSPP et BMPM rattachés à 75 et 13) |
| Relier les feux aux communes par code INSEE, jamais par nom | BDIFF H4 | Oui : `int_feux_communes.sql` |
| Relier une commune à la station météo complète la plus proche | Météo quotidienne C2, P1 | Non : le pipeline prend la moyenne d'un panel fixe de stations du département (`int_meteo_departement_jour.sql`) |
| Remplacer une cause vide par « Inconnue » | BDIFF C3 | Non |
| N'utiliser la précision des surfaces, les décès et les bâtiments qu'à partir de 2022 | BDIFF C4, C5 | Non |
| Ignorer les colonnes méditerranéennes ; comparer les années seulement avec `Surface parcourue` et `Surface forêt` | BDIFF C7, H6 | Non |
| Garder les surfaces de 10 m² ou moins, mais les compter à part | BDIFF E3 | En partie : elles sont gardées, mais pas comptées à part |
| Garder les feux « données partielles », les repérer, les exclure seulement si un résultat en dépend | BDIFF E5 | En partie : la colonne `donnees_partielles` existe dans `stg_bdiff_incendies` et le test les liste, mais elle n'est pas dans `fct_feux`, donc l'app ne peut pas les repérer |

## 6. À faire ou à décider

| Sujet | Action |
|---|---|
| Relier une commune à la météo | `regles_qualite.md` dit « la station complète la plus proche », le pipeline fait « la moyenne d'un panel fixe du département ». Choisir avec Melissa et mettre le document à jour |
| Propositions BDIFF encore « Proposé » (C3, C4, C5, C7, E3, E5, H6) | Les faire valider par le groupe, puis les noter « validé » dans `regles_qualite.md` |
| Propositions déjà en place (section 5) | Les noter « validé » dans `regles_qualite.md` |
| Feux « données partielles » dans l'app | Demander à Melissa d'ajouter la colonne `donnees_partielles` à `fct_feux`, pour que l'app puisse les repérer (BDIFF E5) |
| Feux de 2026 | Les demander au SDIS 33, pour avoir 3 saisons en commun avec la Météo des forêts (MDF C4) ; sinon, dire que l'analyse s'arrête en 2025 (BDIFF A1) |
| Accord SDIS / BDIFF | Ajouter un test sur `fct_controle_sdis_bdiff` : corrélation d'au moins 0,7 en Gironde (SDIS E2) |
