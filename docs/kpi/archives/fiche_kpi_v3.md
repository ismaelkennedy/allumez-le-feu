# Fiche KPI : feux de forêt en Gironde

| | |
|---|---|
| Version | 3 |
| Date | décembre 2026 |
| Auteurs | à compléter |
| Statut | Brouillon, à valider par le groupe |

> **Archive.** Version remplacée par [docs/kpi/kpi.md](../kpi.md) le 9 décembre 2026.

Voir aussi : [catalogue](../../modele/catalogue.md), [glossaire](../../modele/glossaire.md), [généalogie](../../modele/genealogie.md).

## 1. Objectif global (SMART)

> **Faire passer la part de feux arrêtés avant 1 ha de [b %] à [b + X points] sur les [N] massifs de pins prioritaires, d'ici la saison [2028], pour un budget supplémentaire ≤ [B €/an] et un ROI ≥ [1].**

`b` = baseline mesurée sur 2016-2025, années disponibles dans la BDIFF (KPI 1). `X`, `N`, `B` sortent de l'analyse (KPI 5), ils ne sont pas choisis a priori.

**Périmètre** : communes et massifs de pins. La particularité de la pinède se lit dans la courbe d'échappement : un basculement brutal à partir d'un certain IFM signale un combustible qui devient critique d'un coup.

## 2. Indicateurs de base

| Code | Indicateur | Source | Colonne dans la base | État |
|---|---|---|---|---|
| I1 | Surface du feu (ha) | BDIFF | `fct_feux.surface_parcourue_ha`, `depasse_1ha` | Disponible |
| I2 | Date et heure de première alerte | BDIFF | `fct_feux.date_heure_alerte` | Disponible pour tous les feux |
| I3 | Position | BDIFF + API Découpage administratif | `fct_feux.code_commune`, `lat`, `lon` | Centre de la commune : la BDIFF ne donne pas de point précis |
| I4 | Cause : Malveillance, Involontaire (particulier), Involontaire (travaux), Accidentelle, Naturelle | BDIFF | `fct_feux.cause` | Non renseignée pour 854 feux sur 1 380 en Gironde (62 %) |
| I5 | IFM journalier de la zone | FWI Copernicus (ERA5, jeu `cems-fire-historical-v1`) | à créer : `fct_feux.ifm`, `fct_jours_departement.ifm` | **Script prêt (`extract_ifm.py`), téléchargement 2016-2025 en cours**, pas encore dans dbt. La Météo des forêts ne donne qu'un niveau de 1 à 4 (`niveau_danger`), depuis juin 2024 |
| I6 | Niveau de vigilance du jour | Arrêtés préfecture (saisie manuelle) | à créer | Non chargé |
| I7 | Massif (regroupement de communes) | Massifs officiels ARDFCI (PIGMA, accès demandé) ; à défaut, taux de boisement IGN + intercommunalité | à créer : `fct_feux.massif` | Non construit. Taux de boisement téléchargé (`extract_boisement.py`). Proposition : communes boisées à 50 % ou plus, en 3 secteurs (Landes girondines, Bassin d'Arcachon – Val de l'Eyre, Médoc) + « hors massif ». À valider en équipe |
| I8 | Temps de trajet caserne → centre de la commune (min) | OSM + OSRM | `fct_feux.minutes_trajet`, `caserne_la_plus_proche` | Disponible |
| I9 | Vacances, jour férié, jour de semaine | Vacances scolaires (data.gouv.fr), calendrier.api.gouv.fr | `fct_feux.est_vacances_scolaires`, `est_ferie`, `jour_semaine`, `est_weekend` | Disponible |
| I10 | Distance au point d'eau (km) | OSM + PEI des SDIS 16, 24, 64, 86 (rien du SDIS 33) | `fct_feux.km_point_eau`, `km_point_eau_massif` | Disponible, depuis le centre de la commune |
| I11 | Coûts (par ha, journée de renfort, astreinte, heure de patrouille) | Sources publiques, SDIS 33 | — | À rechercher |
| I12 | Contrôle du volume de la BDIFF | Interventions des SIS (data.gouv.fr) | `fct_controle_sdis_bdiff.part_bdiff_sur_sdis` | Disponible, 2016-2024 |

## 3. Le seuil et l'IFM

- **IFM** : indice calculé chaque jour à partir de la température, de l'humidité, du vent et de la sécheresse. Plus il est élevé, plus un feu se propage vite. Météo-France ne publie que le niveau de danger qui en découle (1 à 4) ; les valeurs d'IFM viennent de Copernicus (I5).
- **Seuil s** : IFM à partir duquel on déclenche le dispositif renforcé (vigilance orange ou rouge, restriction d'accès, renfort). La décision est préfectorale, il n'y a pas de règle "IFM ≥ x" publiée.
- **"Baisser le seuil"** = déclencher dès un IFM `s'` < `s_actuel`, donc ajouter des jours de dispositif renforcé par an.
- **`s_actuel`** se mesure : IFM minimal et médian des jours passés en orange ou rouge (I5 × I6).

**Tableau de décision** (un seuil testé par ligne, par pas de 5 points d'IFM à ajuster) :

| Seuil | Jours déclenchés/an | Feux ≥ 1 ha couverts | Fausses alertes | Coût €/an | Gain €/an | Net |
|---|---|---|---|---|---|---|
| s_actuel | mesuré | mesuré | mesuré | | | |
| s_actuel − 5 | | | | | | |
| s_actuel − 10 | | | | | | |

`fausses alertes = jours déclenchés sans feu ≥ 1 ha ÷ jours déclenchés`. **Règle de choix** : le seuil qui maximise `gain − coût`, sous un plafond de fausses alertes de [Y %].

## 4. Les KPIs

| # | KPI | Formule | Indicateurs | Décision | Reco |
|---|---|---|---|---|---|
| 1 | **Taux d'échappement massif × danger** | `feux ≥ 1 ha ÷ total feux`, par massif et tranche d'IFM (complément = part arrêtée avant 1 ha) | I1, I2, I3, I5, I7 | Où et à quel danger concentrer l'effort | Toutes |
| 2 | **Rendement du seuil** | Tableau de la section 3 | I1, I2, I5, I6, I11 | Valeur de `s'` à proposer | R1 |
| 3 | **Départs hors portée rapide** | `départs à plus de T min d'une caserne ÷ total départs`, et comparaison de leur taux d'échappement à IFM égal. T est lu sur la courbe `échappement selon temps de trajet` ; sans cassure, KPI abandonné. | I1, I3, I5, I8 | Sites de moyens avancés | R2 |
| 4 | **Départs d'origine humaine par créneau** | `départs cause humaine ÷ total`, par heure, jour, vacances, mois, à IFM égal | I2, I4, I5, I9 | Créneaux de patrouille | R3 |
| 5 | **Surface évitable et ROI** | `Σ ha des feux échappés avec un facteur corrigeable` (jour au-dessus du seuil optimal, hors portée, créneau humain critique), chaque feu compté une fois | I1, KPIs 1 à 4, I11 | Priorisation | Toutes |
| T | **Test de l'eau** (validation) | `taux d'échappement par distance au point d'eau` (< 1, 1-3, > 3 km), 2016-2025, à IFM égal. Constat 2025 : pas d'effet visible, sur un seul millésime (chiffre et source à ajouter). | I1, I3, I5, I10 | Investir ou non dans des points d'eau | R4 |

## 5. Contrôle RACER

Critères : **R**elevant = répond à une décision précise ; **A**ccepted = compréhensible, un acteur peut agir ; **C**redible = ≥ 30 feux par cellule, sinon "non fiable", avec intervalle de confiance ; **E**asy = calculable avec les sources téléchargeables ; **R**obust = même sens entre 2016-2020 et 2021-2025, avec et sans 2024 (année très peu fournie : 29 feux en Gironde, soit 17 % des feux de végétation du SDIS contre 24 % à 38 % les autres années, d'où une BDIFF 2024 sans doute incomplète).

Volume disponible : 1 380 feux en Gironde sur 2016-2025, dont 298 de 1 ha ou plus (environ 30 par an).

| KPI | R | A | C | E | R | Risque principal | Plan B |
|---|---|---|---|---|---|---|---|
| 1 | ✔ | ✔ | ⚠ | ✔ | ⚠ | Peu de feux par cellule | Regrouper les tranches |
| 2 | ✔ | ✔ | ⚠ | ⚠ | ⚠ | Historique de vigilance à reconstituer | Raisonner en seuils d'IFM sans la décision préfectorale |
| 3 | ✔ | ✔ | ⚠ | ⚠ | ⚠ | Position précise inconnue | Centroïde de commune, annoncé comme approximatif |
| 4 | ✔ | ✔ | ⚠ | ✔ | ⚠ | Causes inconnues trop fréquentes | Se limiter aux causes renseignées |
| 5 | ✔ | ⚠ | ⚠ | ⚠ | ⚠ | Coûts et efficacité = hypothèses | Trois scénarios |
| T | ✔ | ✔ | ⚠ | ✔ | ⚠ | OSM incomplet | Conclure sur la donnée disponible |

## 6. Recommandations et ROI

| Reco | Contenu | Gain annuel | Coût annuel |
|---|---|---|---|
| R1 | Déclencher le dispositif renforcé dès `s'` | feux échappés captés en plus × efficacité × coût d'un feu | jours supplémentaires × coût d'une journée de renfort |
| R2 | Avancer des moyens hors portée | feux échappés hors portée × efficacité × coût d'un feu | sites × astreinte × jours de saison |
| R3 | Patrouilles sur créneaux critiques | départs évités × taux d'échappement × coût d'un feu | heures × coût horaire |
| R4 | Ne pas créer de points d'eau si le test reste nul | budget évité | 0 |

- `coût d'un feu échappé = surface moyenne d'un feu échappé (BDIFF) × coût par ha (source publique)`
- `ROI = (gain − coût) ÷ coût`, en trois scénarios d'efficacité (prudent, central, optimiste). L'efficacité est estimée sur les données quand c'est possible (écart zones couvertes / non couvertes à IFM égal), sinon c'est une hypothèse.
- À présenter : tableau `reco | gain | coût | ROI | confiance` (mesuré ou supposé).

## 7. À valider avant les premiers chiffres

1. ~~BDIFF : position, heure, années, causes~~ : vérifié. Position à la commune, heure toujours présente, 2016-2025, cause non renseignée pour 62 % des feux en Gironde.
2. ~~Découpage de l'IFM~~ : grille Copernicus de ~25 km ; chaque commune prend la case la plus proche de son centre (à brancher dans dbt).
3. Historique des vigilances 2016-2025 reconstituable.
4. Coûts publics sourcés (par ha, journée de renfort, astreinte, heure de patrouille).

Les valeurs entre crochets sont à calculer après l'exploration ; aucune n'est un résultat.
