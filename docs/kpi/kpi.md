# KPI : feux de forêt en Gironde

| | |
|---|---|
| Statut | Liste retenue le 9 décembre 2026 : document de référence |
| Remplace | `KPI.pdf` et `fiche_kpi_v3.md`, rangés dans [archives/](archives/) |
| Données | BDIFF 2016-2025, Gironde (1 380 feux), base `data/warehouse/feux.duckdb` |
| Calculs et graphiques | [notebooks/analyse_kpi.ipynb](../../notebooks/analyse_kpi.ipynb) |
| Chaque calcul expliqué pas à pas | [methode_calculs.md](methode_calculs.md) |
| Voir aussi | [catalogue](../modele/catalogue.md), [glossaire](../modele/glossaire.md), [généalogie](../modele/genealogie.md) |

Ce document reprend la méthode de `KPI.pdf` (cadrage, GQM, arbre, fiches) et la liste de KPI testée sur les
données. La section 9 dit ce qui a changé par rapport aux versions précédentes, et pourquoi.

## 1. Cadrage de la décision

| Composant | Notre cas |
|---|---|
| **Décideur** | Le directeur du SDIS 33, avec la préfecture de la Gironde. Ce sont eux qui actionnent les leviers : déclenchement du dispositif renforcé, pré-positionnement des moyens, patrouilles |
| **Décision** | Où, quand et à partir de quel niveau de danger renforcer le dispositif pour que les feux restent petits |
| **Options** | R1 renforcer plus tôt (seuil d'IFM) ; R2 avancer des moyens près des communes éloignées des casernes ; R3 patrouiller aux créneaux à risque ; R4 créer des points d'eau |
| **Périmètre** | Gironde, comparée à la Nouvelle-Aquitaine et à la France |
| **Horizon** | Saison 2027 ; effet jugé à la fin de la saison |

## 2. Objectif et questions (GQM)

**Objectif** : réduire les surfaces brûlées en Gironde d'ici 2027 en rendant l'intervention plus efficace.

**Pourquoi viser les feux de 1 ha** : en Gironde, les feux de 1 ha ou plus sont 22 % des feux (298 sur 1 380)
mais 99,5 % de la surface brûlée. Empêcher un feu de dépasser 1 ha, c'est le vrai levier.

| Question | KPI rattachés |
|---|---|
| **Q1. Les feux sont-ils attaqués assez vite pour rester petits ?** | D (échappement), P2 (hors portée) |
| **Q2. Les pompiers ont-ils de l'eau là où les feux se déclarent ?** | T (test de l'eau) |
| **Q3. Les dégâts diminuent-ils réellement, à météo égale ?** | D (par classe d'IFM), P1 (seuil), P3 (créneaux), contexte |

## 3. La liste des KPI

| Code | Rôle | KPI | Recommandation qu'il produit | Calculable aujourd'hui |
|---|---|---|---|---|
| **D** | **Décision** | **Taux d'échappement** : part des départs de feu qui atteignent 1 ha, par massif et par classe d'IFM | Où et à quel niveau de danger concentrer l'effort | Oui ; par IFM sur 2016-2019 (le reste en cours) ; pas encore par massif |
| P1 | Pilotage | **Départs et échappements par jour selon l'IFM** (seuil) | R1 : déclencher le dispositif renforcé dès un seuil d'IFM | Oui sur 2016-2019 ; 2020-2025 en cours |
| P2 | Pilotage | **Départs hors portée rapide** : part des départs à 15 min ou plus d'une caserne, et leur échappement | R2 : moyens avancés dans les communes concernées | Oui |
| P3 | Pilotage | **Départs par créneau** : heure, jour, vacances, mois | R3 : patrouilles aux créneaux à risque | Oui |
| T | Test | **Échappement selon la distance au point d'eau** | R4 : financer ou non des points d'eau | Oui |
| S | Synthèse | **Surface évitable et ROI** de R1 à R4 | Ordre de priorité des recommandations | Oui : coûts publics sourcés, 3 scénarios d'effet |
| C | Contexte | Surface brûlée brute, feux de plus de 10 ha et de plus de 100 ha (moyenne sur 5 ans) | Aucune : montre le poids d'une année comme 2022 | Oui |

## 4. Arbre et équations

```mermaid
flowchart TD
    OBJ["<b>Objectif</b><br/>réduire les surfaces brûlées en Gironde"]
    D["<b>D · Taux d'échappement</b><br/>départs ≥ 1 ha ÷ départs<br/>par massif × classe d'IFM"]
    P1["<b>P1 · Seuil d'IFM</b><br/>départs par jour selon l'IFM"]
    P2["<b>P2 · Hors portée</b><br/>départs à ≥ 15 min d'une caserne"]
    P3["<b>P3 · Créneaux</b><br/>heure, jour, vacances, mois"]
    T["<b>T · Test de l'eau</b><br/>échappement selon la distance"]
    S["<b>S · Surface évitable et ROI</b>"]
    C["<i>Contexte : surface brute,<br/>feux > 10 ha et > 100 ha</i>"]
    OBJ --> D
    D --> P1 & P2 & P3 & T
    P1 & P2 & P3 & T --> S
    C -.-> OBJ
```

- `Feux de 1 ha ou plus = départs × taux d'échappement` (exacte, par définition).
- `Surface brûlée ≈ départs × taux d'échappement × surface moyenne d'un feu de 1 ha ou plus` (approchée : un seul très grand feu pèse lourd).
- On agit donc sur deux leviers : **moins de départs** (P3, patrouilles) et **moins d'échappements** (P1, P2, T).

## 5. Valeurs actuelles (Gironde, 2016-2025)

| KPI | Valeur | Lecture |
|---|---|---|
| D | **21,6 %** des départs atteignent 1 ha (298 sur 1 380) ; 21,5 % sans 2024 | Baseline. Région : 28,1 % |
| D par année | de 15,0 % (2016) à 29,4 % (2022) | Varie fortement : lire sur plusieurs années |
| P2 | Trajet < 10 min : **18,8 %** (560 feux, 122 communes) · 10-15 min : **22,6 %** (571 feux, 106 communes) · ≥ 15 min : **25,7 %** (249 feux, **39 communes**) | Plus la caserne est loin, plus les feux échappent |
| P3 | **64 %** des départs entre 12 h et 20 h (échappement 24,5 %, contre 16,4 % le reste du temps) ; 12 h-16 h : 28,4 % ; **73 %** des départs de juin à septembre | On sait quand patrouiller |
| P3 | Week-end hors vacances : 15,5 % d'échappement, contre 21,8 % à 22,9 % les autres jours | À confirmer à IFM égal |
| T | Point d'eau de massif (sans les poteaux) : < 1 km **26,9 %** (108 feux), 1-3 km **19,8 %** (379), > 3 km **21,7 %** (893) | Pas d'effet visible des points d'eau de massif |
| C | 31 793 ha brûlés, dont 28 728 ha en 2022 (90 %) ; 35 feux de plus de 10 ha, 9 de plus de 100 ha | Un KPI en hectares est écrasé par 2022 |

### Premiers résultats avec l'IFM (Gironde, 2016-2019 seulement)

L'IFM est dans la base (`fct_feux.ifm`, `fct_jours_departement.ifm`, classes de danger d'EFFIS). Le téléchargement
des années 2020-2025 est en cours : ces chiffres portent sur 664 feux et seront recalculés sur 2016-2025.

Les trois premières colonnes lisent l'IFM **par jour** (moyenne du département) ; le taux d'échappement le lit
**par feu** (IFM à l'endroit du feu), d'où des effectifs différents. Explication et tableaux complets :
[methode_calculs.md, P1](methode_calculs.md#p1--seuil-difm).

| Classe d'IFM (EFFIS) | Jours | Départs par jour | Feux ≥ 1 ha par jour | Taux d'échappement |
|---|---|---|---|---|
| Très faible (< 5,2) | 880 | 0,10 | 0,014 | 17,6 % (102 feux) |
| Faible (5,2-11,2) | 211 | 0,46 | 0,10 | 16,5 % (103 feux) |
| Modéré (11,2-21,3) | 214 | 0,82 | 0,12 | 13,7 % (190 feux) |
| **Élevé (21,3-38)** | **150** | **2,01** | **0,43** | **23,8 % (256 feux)** |
| Très élevé (38-50) | 6 | 1,0 | 0,33 | 30,8 % (13 feux, non fiable) |

**Lecture** : au-delà d'un IFM de 21,3, on compte 2,5 fois plus de départs par jour et 3,6 fois plus de feux de
1 ha ou plus qu'en danger modéré, et les feux échappent plus souvent (23,8 % contre 13,7 %). Les 156 jours
d'IFM ≥ 21,3 (environ 39 par an, 11 % des jours) concentrent 46 % des départs et 53 % des feux de 1 ha ou plus.
**C'est le seuil candidat pour R1** (P1), à confirmer sur 2016-2025.

**Attention** : ces écarts mélangent plusieurs causes (les communes éloignées sont aussi plus boisées, les
après-midi d'été plus secs). Ils doivent être confirmés **à IFM égal** dès que l'IFM est dans la base.

Avec tous les points d'eau, poteaux incendie compris, les feux proches échappent moins (18,9 % à moins de 1 km,
26,5 % au-delà de 3 km). Mais les poteaux sont en ville, où les feux sont vus et attaqués vite : ce n'est pas un
effet de l'eau. C'est pourquoi T se lit sur les points d'eau de massif.

## 6. Fiches

### D · Taux d'échappement (KPI de décision)

| Champ | Contenu |
|---|---|
| Question | Q1 et Q3 |
| Définition | Part des départs de feu dont la surface parcourue atteint 1 ha |
| Formule | `nombre de feux avec depasse_1ha ÷ nombre de feux × 100`, par massif et par classe d'IFM. Filtre : `code_departement = '33'` |
| Unité | % (toujours publié avec le nombre de feux) |
| Sources | BDIFF ; IFM Copernicus ; massifs (voir limites) |
| Colonnes | `fct_feux.depasse_1ha`, `code_commune`, `annee`, `ifm`, `classe_ifm` ; à venir : `fct_feux.massif` |
| Maille | Massif (communes regroupées) ; département pour la synthèse |
| Période | Année civile, 2016-2025, avec et sans 2024 |
| Type | Résultat, aval, levier |
| Propriétaire | Chef du groupement opérations du SDIS 33 |
| Valeur actuelle | 21,6 % (Gironde, 2016-2025) |
| Cible | À fixer après l'analyse : `b − X points` sur les massifs prioritaires, `X` tiré de S |
| Seuil d'action | Proposition, à valider : un massif dont le taux dépasse la moyenne départementale de plus de 5 points, à IFM égal, sur 3 ans |
| Limites | Surfaces souvent estimées ; un feu de 0,9 ou 1,1 ha peut changer de côté ; peu de feux par case (regrouper les classes d'IFM) ; BDIFF 2024 sans doute incomplète ; massifs officiels pas encore accessibles (à défaut : communes boisées à 50 % ou plus, en 3 secteurs) |

### P1 · Seuil d'IFM

| Champ | Contenu |
|---|---|
| Question | Q3 |
| Définition | Nombre de départs et de feux de 1 ha ou plus par jour, selon la valeur de l'IFM du jour |
| Formule | Pour chaque seuil `s` testé (pas de 5 points) : jours avec IFM ≥ `s` par an, part des feux de 1 ha ou plus tombés ces jours-là, fausses alertes = jours ≥ `s` sans feu de 1 ha ÷ jours ≥ `s` |
| Unité | Jours par an, %, départs par jour |
| Sources | IFM Copernicus ; BDIFF |
| Colonnes | `fct_jours_departement.ifm`, `classe_ifm`, `nb_departs`, `nb_departs_1ha` |
| Maille | Département × jour |
| Type | Réalisation, amont, levier |
| Propriétaire | Préfecture, sur proposition du SDIS 33 |
| Valeur actuelle | 2016-2019 : IFM ≥ 21,3 environ 39 jours par an (11 % des jours), qui concentrent 53 % des feux de 1 ha ou plus (section 5). 2020-2025 en cours de téléchargement |
| Seuil d'action | Le seuil qui maximise `gain − coût`, sous un plafond de fausses alertes à fixer en équipe |
| Limites | IFM sur une grille de ~25 km ; la décision préfectorale réelle n'est pas publiée (historique des vigilances à reconstituer à la main, sinon on raisonne en seuils d'IFM seulement) |

### P2 · Départs hors portée rapide

| Champ | Contenu |
|---|---|
| Question | Q1 |
| Définition | Part des départs situés à 15 min ou plus de route de la caserne la plus proche, et leur taux d'échappement |
| Formule | `départs avec minutes_trajet ≥ 15 ÷ départs` ; échappement de ces départs comparé aux autres, à IFM égal |
| Unité | %, et liste des communes |
| Sources | BDIFF ; OpenStreetMap (casernes) ; OSRM (trajets) |
| Colonnes | `fct_feux.minutes_trajet`, `caserne_la_plus_proche`, `depasse_1ha` |
| Maille | Commune |
| Type | Réalisation, amont, levier |
| Propriétaire | Directeur du SDIS 33 |
| Valeur actuelle | 249 départs sur 1 380 (18 %), dans 39 communes ; échappement 25,7 % contre 18,8 % sous 10 min |
| Seuil d'action | Une commune hors portée dont l'échappement reste supérieur à IFM égal |
| Limites | Trajet calculé depuis le centre de la commune, en voiture, sans le temps de départ ; le seuil de 15 min est lu sur les données et doit être confirmé (sans cassure à IFM égal, KPI abandonné) |

### P3 · Départs par créneau

| Champ | Contenu |
|---|---|
| Question | Q3 |
| Définition | Répartition des départs et de leur échappement par heure, jour de la semaine, vacances et mois |
| Formule | `départs du créneau ÷ départs`, et échappement du créneau, à IFM égal |
| Unité | %, départs par heure de patrouille |
| Sources | BDIFF ; calendrier scolaire ; jours fériés |
| Colonnes | `fct_feux.date_heure_alerte`, `jour_semaine`, `est_weekend`, `est_ferie`, `est_vacances_scolaires` |
| Maille | Département, puis massif |
| Type | Résultat, aval, levier |
| Propriétaire | Préfecture (patrouilles, restrictions d'accès) |
| Valeur actuelle | 64 % des départs entre 12 h et 20 h ; 73 % de juin à septembre |
| Limites | Cause non renseignée pour 62 % des feux : on raisonne sur tous les départs, pas seulement ceux d'origine humaine |

### T · Test de l'eau

| Champ | Contenu |
|---|---|
| Question | Q2 |
| Définition | Taux d'échappement selon la distance au point d'eau de massif le plus proche (< 1, 1-3, > 3 km), à IFM égal |
| Sources | OpenStreetMap ; PEI des SDIS 16, 24, 64 et 86 (aucun pour la Gironde) |
| Colonnes | `fct_feux.km_point_eau_massif`, `depasse_1ha` |
| Valeur actuelle | 26,9 % / 19,8 % / 21,7 % : pas d'effet visible |
| Recommandation | Si le test reste nul à IFM égal : ne pas financer de points d'eau sur ce seul critère (budget évité) |
| Limites | Distance depuis la position du feu (centre de la commune pour 99,8 % des feux) ; OSM incomplet ; points DFCI de la Gironde non publics |

### S · Surface évitable et ROI

Calcul complet : [notebook, partie 9](../../notebooks/analyse_kpi.ipynb). Chaque calcul pas à pas et la liste complète des références (documents [C1] à [C4], données [D1] à [D6]) : [methode_calculs.md, sections 6 et 9](methode_calculs.md).

**Coûts unitaires (sources publiques)**

| Poste | Montant | Source |
|---|---|---|
| Lutte du SDIS 33 par ha brûlé | 517 €/ha | 10,75 M€ de coûts directs des feux de 2022 : Cour des comptes, [rapport sur le SDIS 33](https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf) (2023), p. 40 ; 20 800 ha : [Sénat, rapport n° 856](https://www.senat.fr/rap/r21-856/r21-856_mono.html) (2022) |
| Zones d'appui de l'État par ha brûlé | 144 €/ha | 3 M€ pour la Gironde en 2022 : [Cour des comptes 2023](https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf), p. 41 ; ÷ 20 800 ha (Sénat) |
| Reconstitution forestière | 2 000 à 4 000 €/ha | Ministère de l'Agriculture (DGPE), cité par le [Sénat, rapport n° 856](https://www.senat.fr/rap/r21-856/r21-856_mono.html), partie H.1 |
| **Coût public d'un ha brûlé** | **2 661 à 4 661 €/ha** | Somme des trois lignes : estimation basse (sans bois perdu, carbone, évacuations) |
| Colonne de renfort | 4 529 à 6 964 €/jour | Montants remboursés entre SDIS : [Cour des comptes 2023](https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf), p. 40, tableau 9 |
| Groupe d'intervention | 1 697 à 2 911 €/jour | Même tableau, renforts de 2 jours |
| Heure de sapeur-pompier volontaire | 8,61 à 10,43 €/h | Indemnité horaire, sapeur à sous-officier : arrêté du 26 septembre 2023, NOR IOME2321525A (revalorisé d'environ 1 % depuis, effet négligeable) |

**Volumes** : 3 179 ha brûlés par an en Gironde (341 hors 2022), soit 8,5 à 14,8 M€ de coût public par an.
Un feu de 1 ha ou plus fait en moyenne 13 ha hors 2022, 106 ha en comptant 2022.

**Résultat** (effet de chaque mesure en 3 scénarios ; le seuil de rentabilité, lui, n'en dépend pas) :

| Reco | Coût | Temps | Rentable dès | ROI central, feux ordinaires | ROI central, grands feux compris |
|---|---|---|---|---|---|
| R1. Colonne de renfort dès IFM ≥ 21,3 | 177 à 272 k€/an | 39 jours/an | 38 à 102 ha évités/an | −0,2 | **+5,7** |
| R2. Groupe avancé près des 39 communes hors portée | 66 à 114 k€/an | 39 jours/an, ~13 min gagnées par départ | 14 à 43 ha/an | −0,5 | +2,7 |
| R3. Patrouille 12 h-20 h, juin-septembre | 34 à 41 k€/an (personnel) | 976 h/an, 3 904 h de personnel | **7 à 15 ha/an** | **+1,0** | +15,2 |
| R4. Pas de nouveaux points d'eau | 0 | — | — | budget évité | — |

**Recommandation d'ensemble** : R3 + R1, en plaçant la colonne de R1 près des communes isolées (R2 sans coût en plus),
pour **0,21 à 0,31 M€ par an**, soit **1,4 à 3,6 %** (environ 2 %) du coût public moyen des feux en Gironde.
Les gains ne s'additionnent pas : R1 et R3 visent en partie les mêmes jours d'été.
R3 est rentable dans tous les cas. R1 l'est dès qu'elle aide à contenir un seul grand feu.

## 7. Contrôle RACER

R : répond à une décision ; A : compris et actionnable ; C : au moins 30 feux par case, sinon marqué « non
fiable » ; E : calculable avec nos sources ; R : même sens sur 2016-2020 et 2021-2025, avec et sans 2024.

| KPI | R | A | C | E | R | Risque principal | Plan B |
|---|---|---|---|---|---|---|---|
| D | ✔ | ✔ | ⚠ | ✔ | ⚠ | Peu de feux par massif × IFM | Regrouper les classes d'IFM |
| P1 | ✔ | ✔ | ⚠ | ⚠ | ⚠ | Vigilances préfectorales non publiées | Raisonner en seuils d'IFM seulement |
| P2 | ✔ | ✔ | ⚠ | ✔ | ⚠ | Position du feu = centre de la commune | Annoncé comme approximation |
| P3 | ✔ | ✔ | ✔ | ✔ | ⚠ | Causes non renseignées | Tous les départs |
| T | ✔ | ✔ | ⚠ | ✔ | ⚠ | OSM incomplet | Conclure sur la donnée disponible |
| S | ✔ | ⚠ | ⚠ | ⚠ | ⚠ | Coûts et efficacité supposés | Trois scénarios |

## 7 bis. Ouverture : après le feu

Les KPI ci-dessus portent sur **avant et pendant** le feu. Ce qui a brûlé garde une valeur. Les pistes de l'après-feu
sont dans [ouverture_apres_feu.md](ouverture_apres_feu.md) :

| Piste | Chiffre clé | Source |
|---|---|---|
| O1 · Récolter le bois brûlé dans l'année | ~5 100 € de bois par ha au maximum ; 16 à 42 M€ perdus en 2022 selon la décote | Sénat, France Bois Forêt, presse |
| O2 · Financer la replantation par le Label bas-carbone | ~5 600 € de certificats par ha, pour 2 000 à 4 000 € de replantation ; 13 % des surfaces de 2022 | I4CE 2025 |
| O3 · Replanter plus résistant, avec pistes et coupures placées grâce à P2 | 86 % de pin maritime replanté après 2022 | I4CE 2025, Sénat |
| O4 · Suivre la repousse par satellite | Coût nul (Sentinel-2, déjà dans le projet) | — |

KPI proposés (à construire) : A1 valeur de bois sauvée, A2 délai de récolte, A3 taux de replantation à 3 ans
(28 à 41 % après 2022), A4 part financée par le carbone (13 %), A5 diversité replantée (86 % de pin maritime),
A6 repousse mesurée par satellite.

Contexte : le feu de Saumos (juillet 2026, ~39 800 ha) est postérieur à nos données. Il rend ces pistes urgentes :
jusqu'à 200 M€ de bois à sauver et 80 à 160 M€ de replantation.

## 8. Ce qu'il reste à faire

| Besoin | Débloque | État |
|---|---|---|
| IFM 2020-2025 | D et P1 sur toute la période, et le « à IFM égal » partout | Branché dans la base ; 2016-2019 chargées, le reste en cours de téléchargement |
| Massifs | D par massif | Massifs officiels ARDFCI demandés sur PIGMA ; à défaut, taux de boisement IGN (téléchargé) |
| Coûts | S | Fait : Cour des comptes 2023 et Sénat 2022. À affiner : coût d'un véhicule pour R3, coût d'un point d'eau pour R4 |
| Historique des vigilances | P1 avec la décision réelle | Arrêtés préfectoraux, à relever à la main |

## 9. Ce qui a changé par rapport à `KPI.pdf` et `fiche_kpi_v3.md`

| Élément | Avant | Maintenant | Pourquoi |
|---|---|---|---|
| Objectif, questions Q1 à Q3, méthode | `KPI.pdf` | **Gardés** | Toujours valables |
| Décideur | Président de la communauté de communes | Directeur du SDIS 33 et préfecture | Ce sont eux qui ont les leviers |
| KPI de décision | Surface brûlée par jour de danger élevé (`KPI.pdf`, fiche 1) | Passe en **contexte** ; remplacé par le taux d'échappement | 5 jours de niveau 3 et aucun de niveau 4 en Gironde sur 2024-2025, et 2022 fait 90 % de la surface : le ratio n'est pas fiable |
| Taux d'échappement | Seuil de 10 ha (`KPI.pdf`, fiche 2) | Seuil de **1 ha** ; 10 ha en contexte | Seulement 35 feux de plus de 10 ha en 10 ans en Gironde |
| Délai d'intervention | KPI de pilotage | Remplacé par le **temps de trajet** (P2) | Heures d'alerte et d'arrivée non publiques |
| Couverture en eau des massifs | KPI de pilotage (`KPI.pdf`, fiche 3) | Remplacé par le **test de l'eau** (T) | Points d'eau DFCI de la Gironde non publics ; BD Forêt de 2009 |
| Feux touchant les habitations | KPI de pilotage | **Écarté** en Gironde | Aucun cas sur 2016-2025 |
| Grands feux de plus de 100 ha | Indicateur | **Contexte** | 9 feux en 10 ans |
| Seuil d'IFM, créneaux, ROI | `fiche_kpi_v3.md` | **Gardés** (P1, P3, S) | Ils débouchent sur des actions chiffrables |
| Départs d'origine humaine par créneau | `fiche_kpi_v3.md`, KPI 4 | **Tous les départs** par créneau | Cause non renseignée pour 62 % des feux |
| Baseline | Années à confirmer | 2016-2025, avec et sans 2024 | BDIFF 2024 sans doute incomplète (17 % des feux de végétation du SDIS, contre 24 % à 38 %) |
