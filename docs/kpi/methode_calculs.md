# Méthode : comment chaque chiffre est calculé

Ce document explique, pas à pas et avec les vrais nombres, chaque KPI et chaque recommandation de
[kpi.md](kpi.md). Tout se recalcule dans [notebooks/analyse_kpi.ipynb](../../notebooks/analyse_kpi.ipynb).
Les chiffres portent sur la **Gironde** (`code_departement = '33'`).
Les références complètes ([C1] à [C8] et [P1] pour les documents, [D1] à [D6] pour les données) sont en [section 9](#9-références--doù-vient-chaque-chiffre).

**Légende** : **mesuré** = compté dans les données ; **source** = repris d'un document public ;
**hypothèse** = choisi par nous, et dit comme tel.

## 1. D'où viennent les données

| Donnée | Source | Table de la base | Ce qu'on en tire |
|---|---|---|---|
| Les feux | BDIFF (ministère de l'Agriculture, IGN), 2016-2025 | `marts.fct_feux` | 1 380 feux en Gironde : date et heure de l'alerte, commune, surface |
| Le danger météo | IFM Copernicus (ECMWF), grille de 25 km | `fct_feux.ifm`, `fct_jours_departement.ifm` | IFM du jour de chaque feu et de chaque jour ; **2016-2019 chargées** |
| Le temps de trajet | Casernes OpenStreetMap + itinéraires OSRM | `fct_feux.minutes_trajet` | Minutes de route de la caserne la plus proche au centre de la commune |
| Les points d'eau | OpenStreetMap + SDIS 16, 24, 64, 86 | `fct_feux.km_point_eau_massif` | Distance au point d'eau de forêt le plus proche |
| Le calendrier | Vacances scolaires (data.gouv.fr), jours fériés (Etalab) | `fct_feux.est_vacances_scolaires`... | Vacances, week-end, jour férié |
| Le contrôle | Interventions des SDIS (ministère de l'Intérieur) | `marts.fct_controle_sdis_bdiff` | Vérifier que la BDIFF est complète |
| Les coûts | Cour des comptes 2023, Sénat 2022, arrêté de 2023 | partie 9 du notebook | Coûts en euros (section 5) |

Chemin des données : fichiers sources → `data/raw/` → base DuckDB (`raw`, puis `staging`, `intermediate`,
`marts`) → notebook. Détail dans la [généalogie](../modele/genealogie.md). 183 tests vérifient la base à chaque
construction : aucun feu perdu, pas de doublon, valeurs plausibles.

## 2. Les définitions de base

| Terme | Définition | Exemple |
|---|---|---|
| **Départ de feu** | Un feu de la BDIFF, quelle que soit sa taille | 1 380 départs en Gironde en 10 ans |
| **Feu échappé** | Feu dont la surface atteint **1 ha** (colonne `depasse_1ha`) | 298 feux échappés |
| **Taux d'échappement** | `feux échappés ÷ départs` | 298 ÷ 1 380 = **21,6 %** |
| **Pourquoi 1 ha** | Les feux de 1 ha ou plus font 22 % des feux mais 99,5 % de la surface : c'est là que se jouent les dégâts | **mesuré** |

## 3. Les KPI, un par un

### D · Taux d'échappement (KPI de décision)

- **Calcul** : 298 feux de 1 ha ou plus ÷ 1 380 départs = **21,6 %** (**mesuré**).
- **Sans 2024** (année sans doute incomplète, voir le contrôle plus bas) : 21,5 %. Le résultat ne bouge presque pas.
- **Comparaison** : 31,5 % dans le reste de la Nouvelle-Aquitaine, 24,1 % dans le reste de la France.
- **À quoi il sert** : c'est le chiffre qu'on veut faire baisser. Toutes les recommandations visent à le réduire.

### P1 · Seuil d'IFM

- **L'IFM** : indice de danger météo calculé chaque jour (température, humidité, vent, sécheresse). Plus il est
  haut, plus un feu part et se propage facilement.
- **Les classes** : celles du système européen EFFIS, utilisé par Copernicus. Elles ne sont pas choisies par nous
  (**source** [C4]) : très faible < 5,2 ; faible < 11,2 ; modéré < 21,3 ; **élevé ≥ 21,3** ; très élevé ≥ 38.
- **Deux façons de lire l'IFM**, toutes deux mesurées sur 2016-2019 :
  - **par jour** : l'IFM moyen du département ce jour-là (`fct_jours_departement`). C'est la lecture du
    décideur, qui déclenche un dispositif pour tout le département. Elle sert à compter les **départs par jour**
    et les **jours déclenchés** ;
  - **par feu** : l'IFM de la case de 25 km où le feu a démarré (`fct_feux`). Elle sert au **taux
    d'échappement**, car elle décrit le danger là où le feu a vraiment brûlé.
  Un même feu peut donc tomber dans la classe « modéré » par jour et dans la classe « élevé » par feu : c'est pour
  cela que les effectifs des deux tableaux ne sont pas égaux.

**Par jour** (1 461 jours, 664 départs) :

| Classe (IFM du département) | Jours | Départs | Départs par jour | Feux échappés | Feux échappés par jour |
|---|---|---|---|---|---|
| Très faible (< 5,2) | 880 | 85 | 0,10 | 12 | 0,01 |
| Faible (5,2-11,2) | 211 | 97 | 0,46 | 21 | 0,10 |
| Modéré (11,2-21,3) | 214 | 175 | 175 ÷ 214 = 0,82 | 26 | 0,12 |
| **Élevé (21,3-38)** | **150** | **301** | 301 ÷ 150 = **2,01** | **65** | **0,43** |
| Très élevé (38-50) | 6 | 6 | 1,0 | 2 | 0,33 |

**Par feu** (664 feux) :

| Classe (IFM à l'endroit du feu) | Feux | Feux échappés | Taux d'échappement |
|---|---|---|---|
| Très faible | 102 | 18 | 17,6 % |
| Faible | 103 | 17 | 16,5 % |
| Modéré | 190 | 26 | 26 ÷ 190 = 13,7 % |
| **Élevé** | **256** | **61** | 61 ÷ 256 = **23,8 %** |
| Très élevé | 13 | 4 | 30,8 % (trop peu de feux, non fiable) |

- **Lecture** : au-dessus de 21,3, il y a 2,5 fois plus de départs par jour (2,01 ÷ 0,82), 3,6 fois plus de
  feux échappés par jour (0,43 ÷ 0,12), et chaque feu échappe plus souvent (23,8 % contre 13,7 %).
- **Pourquoi 21,3** : c'est la limite officielle de la classe « élevé », et c'est là que les données font un saut.
- **Le tableau de décision** teste 7 seuils. Pour le seuil de 21,3 :
  - jours déclenchés : 156 jours en 4 ans, soit **39 jours par an** (11 % des jours) ;
  - feux échappés couverts : 67 sur les 126 de la période, soit **53 %** ;
  - fausses alertes : 69 % des jours déclenchés n'ont aucun feu de 1 ha. C'est normal, puisqu'on ne peut pas
    prévoir le jour exact d'un feu : le dispositif couvre une période de risque.

### P2 · Départs hors portée rapide

- **Calcul** (**mesuré**) :

| Trajet depuis la caserne | Départs | Taux d'échappement | Trajet moyen |
|---|---|---|---|
| Moins de 10 min | 560 | 18,8 % | 6,2 min |
| 10 à 15 min | 571 | 22,6 % | — |
| **15 min ou plus** | **249** (39 communes) | **25,7 %** | **18,8 min** |

- **Pourquoi 15 min** : c'est là que l'écart est le plus net dans les données (**hypothèse** fondée sur la mesure).
- **Vérification à danger égal** (jours d'IFM élevé seulement, 2016-2019) : 23,5 % sous 10 min, 28,6 % à 15 min
  ou plus. L'écart reste : ce n'est pas seulement un effet de la météo.
- **Limite** : le trajet est calculé jusqu'au centre de la commune, en voiture, sans le temps de départ.

### P3 · Départs par créneau

- **Calcul** (**mesuré**) : 621 départs sur 1 380 ont lieu de juin à septembre, entre 12 h et 20 h. Cela fait
  **45 % des départs**, et 155 des 298 feux échappés (**52 %**). Taux d'échappement sur ce créneau : 25,0 %,
  contre 18,8 % le reste du temps.
- **Lecture** : on sait **quand** patrouiller.

### T · Test des points d'eau

- **Calcul** (**mesuré**) : taux d'échappement de 26,9 % à moins de 1 km d'un point d'eau de forêt, 19,8 % entre
  1 et 3 km, 21,7 % au-delà de 3 km.
- **Lecture** : les feux proches d'un point d'eau n'échappent pas moins. Rien ne montre qu'en ajouter réduirait les
  dégâts.
- **Pourquoi sans les poteaux incendie** : ils sont en ville, où les feux sont vus et attaqués vite. Les compter
  ferait croire à un effet de l'eau qui vient en réalité de la ville.

### Contrôle · La BDIFF 2024

- **Calcul** : feux BDIFF ÷ feux de végétation déclarés par le SDIS 33. On obtient entre 24 % et 38 % chaque année,
  mais **17 % en 2024** (29 ÷ 175).
- **Conséquence** : la BDIFF 2024 est sans doute incomplète. Chaque KPI est donc vérifié sans 2024.

## 4. Le contexte

- Surface brûlée : 31 793 ha en 10 ans, soit **3 179 ha par an**. Mais 2022 en représente 90 % (20 800 ha pour
  Landiras et La Teste). **Hors 2022, on compte 341 ha par an.**
- **Surface moyenne d'un feu échappé** :
  - **13 ha** hors 2022 (226 feux), c'est le cas des « feux ordinaires » ;
  - **106 ha** en comptant 2022, c'est le cas « grands feux compris ».

## 5. Les coûts (tous sourcés)

### Coût public d'un hectare brûlé : 2 661 à 4 661 €

| Composante | Montant | Calcul et source |
|---|---|---|
| Lutte du SDIS 33 | 517 €/ha | 10,75 M€ de coûts directs des feux de 2022 (Cour des comptes 2023, p. 40) [C1] ÷ 20 800 ha (Sénat 2022) [C2] |
| Zones d'appui de l'État | 144 €/ha | 3 M€ pour la Gironde en 2022 (Cour des comptes 2023, p. 41) [C1] ÷ 20 800 ha [C2] |
| Reconstitution de la forêt | 2 000 à 4 000 €/ha | Ministère de l'Agriculture (DGPE), cité par le Sénat (rapport n° 856, 2022) [C2] |
| **Total** | **2 661 à 4 661 €/ha** | 517 + 144 + 2 000 = 2 661 ; 517 + 144 + 4 000 = 4 661 |

C'est une **estimation basse** : elle ne compte ni le bois perdu, ni le carbone, ni les évacuations, ni les
moyens aériens nationaux. Les gains des recommandations sont donc plutôt sous-estimés.

Coût public moyen des feux en Gironde : 3 179 ha/an × 2 661 à 4 661 € = **8,5 à 14,8 M€ par an**.

### Coût des moyens

| Moyen | Montant | Calcul et source |
|---|---|---|
| Colonne de renfort | 4 529 à 6 964 €/jour | Ce que les SDIS ont remboursé au SDIS 33 pour ses colonnes de renfort : 18 117 € ÷ 4 jours = 4 529 € ; 27 857 € ÷ 4 jours = 6 964 € ; 48 464 € ÷ 7 jours = 6 923 € (Cour des comptes 2023, p. 40, tableau 9) [C1] |
| Groupe d'intervention | 1 697 à 2 911 €/jour | Même tableau, renforts plus petits : 3 393 € ÷ 2 jours = 1 697 € ; 5 821 € ÷ 2 jours = 2 911 € |
| Heure de pompier volontaire | 8,61 à 10,43 €/h | Indemnité horaire nationale, du sapeur au sous-officier (arrêté du 26 septembre 2023) [C3] |

## 6. Les recommandations : calcul complet

Pour chaque recommandation, on calcule quatre choses :
1. **Le coût** : volume (jours ou heures) × coût unitaire (section 5).
2. **Le seuil de rentabilité** : `coût ÷ coût d'un hectare brûlé`, c'est-à-dire le nombre d'hectares que la mesure
   doit éviter chaque année pour se rembourser. **Il ne dépend d'aucune hypothèse d'efficacité : c'est le chiffre
   le plus solide.**
3. **Les feux évités** : on ne peut pas les mesurer, car aucune de ces mesures n'a été testée en Gironde. On les
   donne donc en **trois scénarios** (prudent, central, optimiste), tous des **hypothèses**.
4. **Le gain et le ROI** :
   - `gain = feux évités × surface d'un feu échappé × coût d'un hectare (3 661 €, milieu de la fourchette)` ;
   - `ROI = (gain − coût) ÷ coût`. Un ROI de +1,0 veut dire 1 € gagné en plus pour 1 € dépensé, donc 2 € de
     retour pour 1 € investi ;
   - le gain est calculé deux fois : avec 13 ha par feu (feux ordinaires) et avec 106 ha (grands feux compris).

### R1 · Colonne de renfort dès que l'IFM dépasse 21,3

| Étape | Calcul |
|---|---|
| Volume | 39 jours par an (P1) |
| Coût | 39 × 4 529 € = **177 k€** à 39 × 6 964 € = **272 k€** par an |
| Seuil de rentabilité | 177 k€ ÷ 4 661 €/ha = **38 ha** à 272 k€ ÷ 2 661 €/ha = **102 ha** évités par an |
| Départs concernés | 307 départs en 4 ans les jours d'IFM ≥ 21,3 (301 + 6, lecture par jour de P1), soit 76,75 par an |
| Effet (**hypothèse**) | Le taux d'échappement de ces jours baisse de 2 points (prudent), 5 points (central) ou 10 points (optimiste). 10 points, c'est ramener le taux d'échappement des feux en danger élevé (23,8 %) au niveau des feux en danger modéré (13,7 %, lecture par feu de P1) : c'est le maximum plausible |
| Feux évités par an | 76,75 × 2 % = 1,5 ; × 5 % = **3,8** ; × 10 % = 7,7 |
| Gain central | 3,8 × 13 ha × 3 661 € = **183 k€** (feux ordinaires) ; 3,8 × 106 ha × 3 661 € = **1 491 k€** (grands feux compris) |
| ROI central | (183 − 224) ÷ 224 = **−0,2** ; (1 491 − 224) ÷ 224 = **+5,7** (224 k€ = milieu du coût) |

**Conclusion** : R1 est à l'équilibre sur les feux ordinaires et très rentable dès qu'elle aide à contenir un seul
grand feu. Elle doit éviter 38 à 102 ha par an, à comparer aux 3 179 ha brûlés par an en moyenne.

### R2 · Groupe avancé près des 39 communes hors portée

| Étape | Calcul |
|---|---|
| Volume | Les mêmes 39 jours que R1 |
| Coût | 39 × 1 697 € = **66 k€** à 39 × 2 911 € = **114 k€** par an |
| Seuil de rentabilité | **14 à 43 ha** évités par an |
| Temps gagné | 18,8 min de trajet moyen hors portée − 6,2 min sous 10 min = **~13 min par départ** |
| Feux évités au maximum | 249 départs hors portée ÷ 10 ans = 24,9 par an ; × (25,7 % − 18,8 %) = **1,7 feu** par an si leur taux rejoint celui des communes proches |
| Effet (**hypothèse**) | On comble 25 %, 50 % ou 100 % de cet écart : 0,4 / **0,9** / 1,7 feu par an |
| ROI central | **−0,5** (feux ordinaires) ; **+2,7** (grands feux compris) |

**Conclusion** : pas rentable seule, car peu de feux sont concernés. **À fusionner avec R1** : les jours d'IFM
élevé, la colonne se place près des communes isolées, sans coût en plus.

### R3 · Patrouilles de 12 h à 20 h, de juin à septembre

| Étape | Calcul |
|---|---|
| Volume | 122 jours (juin à septembre) × 8 h = **976 h** de patrouille ; une équipe de 4 donne **3 904 h** de personnel |
| Coût | 3 904 h × 8,61 € = **34 k€** à 3 904 h × 10,43 € = **41 k€** par an (personnel seulement : véhicule et carburant non chiffrés, faute de source) |
| Seuil de rentabilité | **7 à 15 ha** évités par an |
| Départs concernés | 621 départs sur le créneau en 10 ans, soit 62,1 par an, dont 25,0 % échappent |
| Effet (**hypothèse**) | La présence visible dissuade 5 %, 10 % ou 20 % des départs du créneau |
| Feux évités par an | 62,1 × 10 % × 25,0 % = **1,6** (central) ; 0,8 (prudent) ; 3,1 (optimiste) |
| ROI central | **+1,0** (feux ordinaires) ; **+15,2** (grands feux compris) |

**Conclusion** : la seule mesure rentable dans tous les cas. Elle se rembourse dès 7 à 15 ha évités par an.

### R4 · Pas de nouveaux points d'eau sur le seul critère de distance

- **Calcul** : test T, aucun effet mesuré.
- **Coût** : 0 €. Le budget est réorienté vers R1 et R3.
- Le coût d'un point d'eau n'est pas publié, donc l'économie n'est pas chiffrée en euros.

### Ensemble recommandé

- **R3 + R1**, en plaçant la colonne près des communes isolées (R2 incluse).
- **Coût** : 34 + 177 = 211 k€ à 41 + 272 = 313 k€, soit **0,21 à 0,31 M€ par an**.
- **Comparaison** : c'est **1,4 % à 3,6 %** (environ 2 %) des 8,5 à 14,8 M€ que coûtent les feux chaque année.

**Les gains ne s'additionnent pas** : R1 et R3 visent en partie les mêmes jours d'été. On présente chaque
recommandation seule, et l'ensemble par son coût et son seuil de rentabilité, pas par la somme des gains.

## 7. Ce qui est mesuré, ce qui est supposé

| Élément | Statut |
|---|---|
| Taux d'échappement, départs par classe d'IFM, trajets, créneaux, test de l'eau, contrôle 2024 | **Mesuré** (BDIFF, IFM, OSRM, OSM) |
| Coût d'un hectare, d'une colonne, d'un groupe, d'une heure de pompier | **Source** (Cour des comptes, Sénat, arrêté) |
| Seuils de 1 ha et de 15 min | **Hypothèse** fondée sur la mesure |
| Seuil d'IFM de 21,3 | **Source** (classes EFFIS), confirmée par la mesure |
| Efficacité des mesures (scénarios) | **Hypothèse**, donnée en trois niveaux |
| Seuil de rentabilité | **Calcul** à partir de coûts sourcés, sans hypothèse d'efficacité |

## 8. Limites à annoncer

- **Périodes différentes** : P1 et R1 portent sur l'IFM 2016-2019, encore en cours de téléchargement pour 2020-2025.
  Les autres KPI couvrent 2016-2025.
- **Position des feux** : centre de la commune pour 99,8 % des feux, car la BDIFF ne donne pas de coordonnées.
- **Petits effectifs** : environ 30 feux de 1 ha ou plus par an. Les classes de moins de 30 feux sont marquées
  fragiles.
- **Causes mêlées** : les communes éloignées sont aussi plus boisées, et les après-midi d'été plus secs. L'écart
  de P2 résiste à la vérification à danger égal, mais reste une corrélation.
- **Coûts** : un hectare brûlé est estimé bas. Le véhicule des patrouilles et le coût d'un point d'eau ne sont pas
  chiffrés.
- **BDIFF 2024** sans doute incomplète : résultats vérifiés sans 2024.

## 9. Références : d'où vient chaque chiffre

### Documents publics utilisés pour les coûts et les seuils

| N° | Document | Ce qu'on y prend | Où le trouver |
|---|---|---|---|
| [C1] | Cour des comptes, chambre régionale Nouvelle-Aquitaine : rapport d'observations définitives sur le SDIS de la Gironde (2023, publié en 2024, NAR2024-003) | p. 29 : guet aérien, 3,58 M€ sur 2017-2022 ; p. 40 : 10,75 M€ de coûts directs des feux de 2022, et tableau 9 (remboursements des colonnes et groupes de renfort) ; p. 41 : 3 M€ de zones d'appui pour la Gironde | https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf |
| [C2] | Sénat, rapport d'information n° 856 (2021-2022) sur les feux de forêt | 20 800 ha brûlés en Gironde en 2022 ; coût de reconstitution de la forêt, 2 000 à 4 000 €/ha (chiffre du ministère de l'Agriculture, DGPE, partie H.1) | https://www.senat.fr/rap/r21-856/r21-856_mono.html |
| [C3] | Arrêté du 26 septembre 2023 fixant le montant de l'indemnité horaire de base des sapeurs-pompiers volontaires (NOR IOME2321525A, JO du 30 septembre 2023) | 8,61 €/h pour un sapeur, 10,43 €/h pour un sous-officier | Légifrance, recherche par NOR ; montants repris par https://blog.landot-avocats.net/2023/10/01/majoration-de-lindemnite-horaire-de-base-des-sapeurs-pompiers-volontaires/ |
| [C4] | EFFIS (Copernicus) : classes de danger de l'IFM | Limites 5,2 ; 11,2 ; 21,3 ; 38 ; 50. Le seuil de 21,3 est le début de la classe « élevé » | https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast ; mêmes classes chez l'Agence européenne pour l'environnement [C5] |
| [C5] | Agence européenne pour l'environnement, Climate-ADAPT : mêmes classes d'IFM que [C4] | Confirmation des limites des classes | https://climate-adapt.eea.europa.eu/en/metadata/indicators/fire-weather-index-days-with-high-fire-danger-2011-2099 |
| [C6] | I4CE, *Le Label bas-carbone : quel bilan après 6 ans d'existence ?* (juin 2025) | p. 7 : 5 000 ha replantés après incendie pour 1,02 MtCO₂, 2,5 essences par projet ; p. 8 : prix moyen 35 €/tCO₂, 22 % de rabais ; p. 22 : 3 800 ha replantés avec le Label et ~8 500 ha avec les aides publiques sur 30 000 ha touchés en Gironde ; p. 30 : 86 % de pin maritime | https://www.i4ce.org/wp-content/uploads/2025/06/Le-Label-bas-carbone-quel-bilan-apres-6-ans-dexistence_V1.pdf |
| [C7] | France Bois Forêt, *Prix de vente des bois sur pied en forêt privée*, indicateur 2026 | p. 28-29 : pin maritime à 53 €/m³ sur pied en 2025 (ventes groupées, surtout dans le nord-ouest) | https://franceboisforet.fr/wp-content/uploads/2026/05/FBF_PRIX_PIED_2026_11_web.pdf |
| [C8] | Ministère de l'Agriculture, communiqué du 6 août 2026 : sinistre de grande ampleur en Gironde et dans les Landes | Feu de Saumos (22 juillet 2026) : ~39 800 ha ; Biscarrosse : ~3 600 ha ; abattage des arbres brûlés sans autorisation préalable | https://agriculture.gouv.fr/incendies-en-gironde-et-dans-les-landes-reconnaissance-dun-sinistre-de-grande-ampleur-pour-les |
| [P1] | Presse, septembre 2022 (reprise d'une dépêche) | Décote du bois brûlé : 15-20 % (un exploitant) à 30-40 % (prix) ; **source la plus faible du projet** | https://lecourrier.vn/apres-les-incendies-le-devenir-incertain-du-bois-brule/1074964.html |

**À savoir sur [C3]** : l'indemnité a été revalorisée depuis (arrêté du 17 novembre 2025, puis arrêté du
29 septembre 2026), d'environ 1 %. Le coût de R3 est donc un peu sous-estimé, de moins de 1 k€ par an :
cela ne change aucune conclusion.

**À savoir sur [C4]** : la page actuelle d'EFFIS renomme les classes (low, medium, high…). Les limites
utilisées ici sont celles publiées par EFFIS et reprises par l'Agence européenne pour l'environnement.

### Données (détail et licences dans [SOURCES.md](../../SOURCES.md))

| N° | Données | Où les trouver |
|---|---|---|
| [D1] | BDIFF, feux de forêt 2016-2025 | https://bdiff.agriculture.gouv.fr/ |
| [D2] | IFM journalier Copernicus, jeu `cems-fire-historical-v1` | https://ewds.climate.copernicus.eu |
| [D3] | Casernes et points d'eau OpenStreetMap | https://overpass-api.de |
| [D4] | Points d'eau incendie des SDIS 16, 24, 64, 86 (PIGMA) | https://www.pigma.org/geoserver/ows |
| [D5] | Temps de trajet OSRM | https://router.project-osrm.org |
| [D6] | Interventions des SDIS (contrôle de la BDIFF 2024) | https://www.data.gouv.fr/datasets/interventions-realisees-par-les-services-d-incendie-et-de-secours |

### Quel chiffre vient de quelle référence

| Chiffre | Références |
|---|---|
| Taux d'échappement, créneaux, surfaces, 13 ha et 106 ha par feu | [D1] |
| Départs par classe d'IFM, 39 jours par an | [D1] + [D2], classes [C4] |
| Trajets, 39 communes, ~13 min | [D1] + [D3] + [D5] |
| Test des points d'eau | [D1] + [D3] + [D4] |
| Contrôle 2024 (17 %) | [D1] + [D6] |
| 517 €/ha (lutte) | [C1] p. 40 ÷ [C2] |
| 144 €/ha (zones d'appui) | [C1] p. 41 ÷ [C2] |
| 2 000 à 4 000 €/ha (reconstitution) | [C2] |
| Colonne 4 529 à 6 964 €/jour, groupe 1 697 à 2 911 €/jour | [C1] p. 40, tableau 9 |
| 8,61 à 10,43 €/h | [C3] |
| Efficacité des mesures (scénarios) | Aucune : **hypothèse**, dite comme telle |
| 96 m³ de bois par ha brûlé (après-feu) | 2 millions de m³ [C2] ÷ 20 800 ha [C2] |
| 5 100 €/ha de bois, 53 €/m³ | 96 × 53 ; prix [C7] |
| Décote du bois brûlé 15 à 40 % | [P1] (presse) |
| 5 600 €/ha de certificats carbone | 1,02 MtCO₂ ÷ 5 000 ha × (1 − 22 %) × 35 € [C6] |
| 13 %, 28 à 41 %, 86 % (après 2022) | [C6] |
| 39 800 ha (Saumos, 2026) | [C8] |

## 10. Ouverture : après le feu (calculs)

Le détail et les pistes sont dans [ouverture_apres_feu.md](ouverture_apres_feu.md). Ici, seulement les calculs.

| Chiffre | Calcul | Statut |
|---|---|---|
| Bois par hectare brûlé | 2 000 000 m³ ÷ 20 800 ha = **96 m³/ha** | Calcul sur [C2] |
| Valeur du bois d'un hectare | 96 m³ × 53 €/m³ = **5 100 €/ha** (plafond : prix de gros bois) | Calcul sur [C2] et [C7] |
| Valeur du bois brûlé en 2022 | 2 000 000 m³ × 53 € = **106 M€** | Calcul |
| Perte par décote | 106 M€ × 15 % = 16 M€ à 106 M€ × 40 % = **42 M€** | Hypothèse fondée sur [P1] |
| CO₂ par hectare replanté | 1 020 000 t ÷ 5 000 ha = 204 t, puis × (1 − 0,22) = **159 t/ha** | Calcul sur [C6] |
| Certificats par hectare | 159 t × 35 € = **5 600 €/ha** (4 900 € au prix réglementaire de 30,7 €) | Calcul sur [C6] |
| Couverture du coût de replantation | 5 600 ÷ 4 000 = 1,4 à 5 600 ÷ 2 000 = **2,8** | Calcul sur [C2] et [C6] |
| Taux de replantation 2022 à 3 ans | 8 500 ÷ 30 000 = **28 %** à (8 500 + 3 800) ÷ 30 000 = **41 %** | Calcul sur [C6] ; recouvrement inconnu |
| Part financée par le carbone | 3 800 ÷ 30 000 = **13 %** | Calcul sur [C6] |
| Bois brûlé en 2026 | 39 800 ha × 96 m³ = **3,8 M m³**, × 53 € = **200 M€** au plus | Hypothèse : même densité qu'en 2022 |
| Perte possible en 2026 | 200 M€ × 15 à 40 % = **30 à 80 M€** | Hypothèse |
| Replantation 2026 | 39 800 ha × 2 000 à 4 000 € = **80 à 160 M€** | Calcul sur [C2] et [C8] |
| Carbone 2026, si 13 % comme en 2022 | 5 200 ha × 5 600 € = **29 M€** | Hypothèse |

## 11. Chiffres de la présentation (pptx du 10 décembre 2026, 3 diapos)

L'onglet « Synthèse » de l'app (`main/synthese.py`) les recalcule à chaque ouverture sur `marts.fct_feux`, Gironde
2016-2025. Ceux qui dépendent de l'IFM viennent du tableau P1 par feu (section 3, 2016-2019).

| Chiffre | Calcul |
|---|---|
| 78 % des départs éteints avant 1 ha | 1 − 298 ÷ 1 380 : complément du taux d'échappement D |
| 3 feux font 79 % de la surface brûlée | Les 3 plus gros feux, tous de 2022 (Landiras 12 552 ha et 6 743 ha, La Teste-de-Buch 5 709 ha) ÷ 31 793 ha |
| Saumos : plus que les dix années précédentes réunies | 39 800 ha [C8] contre 31 793 ha brûlés de 2016 à 2025 |
| 106 à 186 M€ pour Saumos | 39 800 ha × 2 661 à 4 661 €/ha, soit plus de dix fois les 8,5 à 14,8 M€ par an |
| 3 zones, 23 communes | Communes dont le centre est à 15 min ou plus d'une caserne (`minutes_trajet ≥ 15`) et qui sont dans 7 intercommunalités : sud du massif landais (CC du Sud Gironde, CC du Bazadais, CC Convergence Garonne, CC du Val de l'Eyre), Médoc (CC Médoc Atlantique, CC Médoc Cœur de Presqu'île), nord du Bassin (COBAN). Ce sont 23 des 39 communes de P2, regroupées après coup |
| 30 % contre 20 % | Taux d'échappement dans les zones contre le reste de la Gironde. Les zones font 13 % des départs et 65 % de la surface brûlée (42 % sans 2022) |
| 25 % contre 19 % | Créneau de P3 contre le reste du temps (25,0 % et 18,8 %) |
| 24 % contre 15 % | IFM à l'endroit du feu ≥ 21,3 : 65 feux échappés sur 269 (élevé et très élevé) ; sous 21,3 : 61 sur 395 |
| 27 % contre 21 % | Feux à moins de 1 km d'un point d'eau de forêt (108 feux, 26,9 %) contre 1 km ou plus (1 272 feux, 21,1 %) |
| Mesure 3 : géolocaliser et noter la cause, « indispensable pour mesurer l'effet du plan » | La BDIFF localise chaque feu à la commune : 1 370 feux sur 1 380 restent au centre de leur commune (les 10 autres sont placés sur leur contour EFFIS) et la cause est vide pour 62 % des feux. Sans point de départ ni cause, on ne peut pas comparer les feux des zones patrouillées avant et après le plan |
| Éviter 1 % de Saumos paie 3 à 9 ans de plan | 398 ha × 2 661 à 4 661 € = 1,1 à 1,9 M€, ÷ 0,21 à 0,31 M€ par an |

**Probabilité qu'un écart soit dû au hasard** : test du khi² sur le tableau 2 × 2 (dans le groupe ou non × feu de
1 ha ou plus ou non), sans correction, 1 degré de liberté : p = erfc(√(khi² ÷ 2)).

- zones 0,3 % ; créneau 0,6 % ; IFM 0,5 %. La diapo 2 les résume en « moins de 1 % de probabilité d'être dus au
  hasard » ;
- points d'eau 17 % : l'écart n'est pas significatif (seuil usuel de 5 %). On ne conclut pas que les points d'eau
  augmentent le risque, seulement qu'ils ne le baissent pas ;
- distance seule (P2) : 2,5 % en comparant 15 min ou plus à moins de 10 min, mais 8,2 % contre tous les autres feux.
