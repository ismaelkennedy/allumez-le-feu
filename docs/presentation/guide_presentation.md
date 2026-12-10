# Guide de la présentation : feux de forêt en Gironde

Ce document accompagne les slides ([lien vers la présentation](https://claude.ai/artifact/K4SQrtCUcxamYQQe8XUaSt)).
Pour chaque slide, il donne :
- le message à faire passer ;
- ce qu'on dit à l'oral ;
- d'où vient chaque chiffre ;
- les questions qu'on risque de nous poser, avec la réponse.

**Durée visée** : 8 à 9 minutes pour 11 slides, soit environ 45 secondes par slide. On garde 1 minute pour la
synthèse et 45 secondes pour l'ouverture (slide 11). Si le temps manque, la slide 11 se dit en une phrase.

**Pour aller plus loin** :
- chaque calcul pas à pas : [docs/kpi/methode_calculs.md](../kpi/methode_calculs.md) ;
- la fiche de chaque KPI : [docs/kpi/kpi.md](../kpi/kpi.md) ;
- le code qui recalcule tout : [notebooks/analyse_kpi.ipynb](../../notebooks/analyse_kpi.ipynb).

## Le fil en une phrase

> Un quart des feux de Gironde dépassent 1 ha et font presque toute la surface brûlée. Ils sont plus fréquents
> certains jours (IFM élevé), à certaines heures (après-midi d'été) et à certains endroits (loin des casernes).
> On y place donc les moyens. Coût : environ 2 % de ce que coûtent les feux.

## Les mots à connaître

| Mot | Sens simple |
|---|---|
| Départ de feu | Un feu enregistré dans la BDIFF, quelle que soit sa taille |
| Feu échappé | Un feu qui atteint 1 ha : on n'a pas réussi à le contenir tout petit |
| Taux d'échappement | Feux échappés ÷ départs |
| IFM | Indice forêt météo : le danger météo du jour (chaleur, sécheresse, vent). Plus il est haut, plus un feu part et se propage facilement |
| Colonne de renfort | Un groupe de camions et de pompiers venu en renfort pour la journée |
| Seuil de rentabilité | Le nombre d'hectares qu'une mesure doit éviter chaque année pour se rembourser |
| ROI | (gain − coût) ÷ coût. +1,0 veut dire qu'on récupère 2 € pour 1 € dépensé |

## Les références

| N° | Référence | Utilisée pour |
|---|---|---|
| D1 | BDIFF, ministère de l'Agriculture : https://bdiff.agriculture.gouv.fr/ | Tous les feux, 2016-2025 |
| D2 | IFM Copernicus, jeu `cems-fire-historical-v1` : https://ewds.climate.copernicus.eu | Danger météo par jour |
| D3 | OpenStreetMap (casernes, points d'eau) et OSRM (temps de trajet) | Distances et trajets |
| C1 | Cour des comptes, rapport sur le SDIS de la Gironde (2023) : https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf | Coûts de lutte, coûts des renforts |
| C2 | Sénat, rapport n° 856 (2022) : https://www.senat.fr/rap/r21-856/r21-856_mono.html | Surface de 2022, coût de reconstitution |
| C3 | Arrêté du 26 septembre 2023 (NOR IOME2321525A) | Coût d'une heure de pompier volontaire |
| C4 | Classes de danger EFFIS : https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast | Seuil d'IFM de 21,3 |
| C6 | I4CE, Label bas-carbone, bilan (juin 2025) : https://www.i4ce.org/wp-content/uploads/2025/06/Le-Label-bas-carbone-quel-bilan-apres-6-ans-dexistence_V1.pdf | Carbone par ha replanté, surfaces replantées après 2022 |
| C7 | France Bois Forêt, prix des bois sur pied 2026 : https://franceboisforet.fr/wp-content/uploads/2026/05/FBF_PRIX_PIED_2026_11_web.pdf | Prix du pin maritime |
| C8 | Ministère de l'Agriculture, 6 août 2026 : https://agriculture.gouv.fr/incendies-en-gironde-et-dans-les-landes-reconnaissance-dun-sinistre-de-grande-ampleur-pour-les | Feu de Saumos 2026 |
| P1 | Presse, 2022 (source faible) | Décote du bois brûlé |

---

## Slide 1 · Couverture

- **Message** : on répond à une question de décision, avec des chiffres en temps et en euros.
- **À l'oral** : « Nous avons étudié 1 380 départs de feu en Gironde, de 2016 à 2025. Le but : dire au SDIS et à
  la préfecture où, quand et à partir de quel danger renforcer le dispositif, et combien ça coûte. »

## Slide 2 · La décision

- **Message** : un décideur qui a des leviers, une question, quatre options.
- **À l'oral** : « Le décideur, c'est le directeur du SDIS 33 avec la préfecture : ce sont eux qui déclenchent
  les renforts, placent les camions et organisent les patrouilles. La question : où, quand et à quel niveau de
  danger renforcer, pour que les feux restent petits ? Nous avons testé quatre options : renforcer plus tôt,
  avancer des moyens, patrouiller, ou créer des points d'eau. »
- **Question possible** : *Pourquoi pas une communauté de communes ?* Elle n'a aucun de ces leviers. Le SDIS et
  la préfecture les ont tous.

## Slide 3 · Les données

- **Message** : les données sont publiques, la chaîne est reproductible et testée.
- **À l'oral** : « Nos données sont publiques : les feux, l'indice de danger météo, les casernes et les points
  d'eau, les temps de trajet. Elles passent dans une base, avec 183 contrôles automatiques à chaque
  construction, puis un notebook calcule chaque chiffre. On a aussi contrôlé la base des feux : en 2024, elle ne
  contient que 17 % des feux déclarés par le SDIS, contre 24 à 38 % les autres années. On a donc tout vérifié
  sans 2024. »
- **D'où viennent les chiffres** :
  - 183 tests : `dbt build` (182 tests de données + 1 test unitaire) ;
  - 17 % = 29 feux BDIFF ÷ 175 feux de végétation déclarés par le SDIS 33 en 2024 (D1 + données SDIS).
- **Question possible** : *Pourquoi la BDIFF ne compte qu'un quart des feux du SDIS ?* Le SDIS compte tous les
  feux de végétation (bords de route, jardins, champs) ; la BDIFF ne garde que les feux de forêt et d'espaces
  naturels. Ce qui compte, c'est que le rapport reste stable, sauf en 2024.

## Slide 4 · Le constat (KPI D)

- **Message** : on pilote sur le taux d'échappement, parce que les feux échappés font les dégâts.
- **À l'oral** : « 21,6 % des feux dépassent 1 ha. Ce sont eux qui font 99,5 % de la surface brûlée. On ne
  pilote pas en hectares, parce qu'une seule année, 2022, fait 90 % de la surface. Le taux d'échappement, lui,
  se suit d'une année à l'autre. »
- **D'où viennent les chiffres** (D1) :
  - 21,6 % = 298 feux de 1 ha ou plus ÷ 1 380 départs ;
  - 99,5 % = surface des feux de 1 ha ou plus ÷ surface totale (31 793 ha) ;
  - 3 179 ha par an = 31 793 ha ÷ 10 ans ;
  - repères : 24,1 % en France, 31,5 % dans le reste de la Nouvelle-Aquitaine (même calcul).
- **Questions possibles** :
  - *Pourquoi 1 ha ?* C'est la taille au-delà de laquelle un feu n'est plus maîtrisé à l'attaque. Il y en a
    environ 30 par an, assez pour suivre une évolution. Les feux de plus de 100 ha ne sont que 9 en 10 ans.
  - *Le chiffre est-il stable ?* Il varie de 15 % (2016) à 29 % (2022), d'où une lecture sur plusieurs années.

## Slide 5 · Quand : le seuil d'IFM (KPI P1)

- **Message** : au-dessus d'un IFM de 21,3, il faut renforcer.
- **À l'oral** : « L'IFM est l'indice de danger météo du jour. Au-dessus de 21,3, qui est la limite officielle
  de la classe "élevé" en Europe, il y a 2,5 fois plus de départs par jour, et chaque feu échappe plus souvent :
  23,8 % contre 13,7 %. Ces jours-là, environ 39 par an, regroupent 53 % des feux échappés. »
- **D'où viennent les chiffres** (D1 + D2, classes C4, années 2016-2019) :
  - 2,5 fois = 2,01 départs par jour (301 départs ÷ 150 jours) ÷ 0,82 (175 ÷ 214) ;
  - 23,8 % = 61 ÷ 256 feux en danger élevé ; 13,7 % = 26 ÷ 190 feux en danger modéré ;
  - 39 jours = 156 jours au-dessus de 21,3 en 4 ans ÷ 4 ;
  - 53 % = 67 feux échappés ces jours-là ÷ 126 feux échappés sur la période.
- **Questions possibles** :
  - *Pourquoi les nombres de départs ne sont pas les mêmes dans les deux calculs ?* Les départs par jour
    utilisent l'IFM moyen du département, celui que regarde le décideur. Le taux d'échappement utilise l'IFM à
    l'endroit du feu. Les deux lectures sont expliquées dans `methode_calculs.md`.
  - *Pourquoi seulement 2016-2019 ?* Le téléchargement de 2020-2025 chez Copernicus est très lent et encore en
    cours. Les chiffres seront recalculés.
  - *69 % de fausses alertes, c'est beaucoup ?* On ne peut pas prévoir le jour exact d'un feu. Le renfort couvre
    une période de risque, comme une assurance.

## Slide 6 · Où : la caserne compte, l'eau non (KPI P2 et test des points d'eau)

- **Message** : les feux loin des casernes échappent plus ; être près d'un point d'eau n'y change rien.
- **À l'oral** : « Plus la caserne est loin, plus les feux échappent : 18,8 % à moins de 10 minutes, 25,7 % à
  15 minutes ou plus. Cela touche 39 communes, où le trajet est plus long d'environ 13 minutes. Et l'écart reste
  quand on compare des jours de même danger. En revanche, être près d'un point d'eau ne réduit pas
  l'échappement. »
- **D'où viennent les chiffres** (D1 + D3) :
  - 18,8 / 22,6 / 25,7 % = taux d'échappement des 560, 571 et 249 feux selon le trajet ;
  - 13 min = 18,8 min de trajet moyen hors portée − 6,2 min pour les communes proches ;
  - à danger égal : 23,5 % contre 28,6 %, sur les jours d'IFM élevé ;
  - eau : 26,9 / 19,8 / 21,7 % à moins de 1 km, de 1 à 3 km, au-delà.
- **Questions possibles** :
  - *Le trajet est-il exact ?* C'est une approximation : trajet en voiture jusqu'au centre de la commune, car la
    BDIFF ne donne pas la position du feu.
  - *Pourquoi retirer les poteaux incendie ?* Ils sont en ville, où les feux sont vus et attaqués vite. Les
    garder ferait croire à un effet de l'eau qui vient de la ville.

## Slide 7 · Quand dans la journée (KPI P3)

- **Message** : les après-midi d'été concentrent la moitié des feux échappés.
- **À l'oral** : « De juin à septembre, entre midi et 20 heures, on a 45 % des départs et 52 % des feux
  échappés. C'est là qu'une patrouille a le plus de chances d'être utile. »
- **D'où viennent les chiffres** (D1, 2016-2025) : 621 départs ÷ 1 380 = 45 % ; 155 feux échappés ÷ 298 = 52 % ;
  25,0 % d'échappement sur ce créneau contre 18,8 % le reste du temps.

## Slide 8 · Combien coûte un feu

- **Message** : un hectare brûlé coûte au moins 2 661 €, et les feux coûtent 8,5 à 14,8 M€ par an.
- **À l'oral** : « On a chiffré le coût public d'un hectare brûlé avec des rapports publics : la lutte, les
  zones d'appui de l'État et la reconstitution de la forêt. Cela fait 2 661 à 4 661 euros par hectare. C'est
  une estimation basse : ni le bois perdu, ni le carbone, ni les avions ne sont comptés. »
- **D'où viennent les chiffres** :
  - 517 €/ha = 10,75 M€ de coûts directs des feux de 2022 (C1, p. 40) ÷ 20 800 ha (C2) ;
  - 144 €/ha = 3 M€ de zones d'appui (C1, p. 41) ÷ 20 800 ha ;
  - 2 000 à 4 000 €/ha de reconstitution (C2, chiffre du ministère de l'Agriculture) ;
  - 8,5 à 14,8 M€ = 3 179 ha par an × 2 661 à 4 661 €.
- **Question possible** : *Pourquoi partir de 2022 ?* C'est l'année pour laquelle la Cour des comptes donne les
  coûts directs des feux du SDIS 33, et le Sénat la surface brûlée. On rapporte l'un à l'autre.

## Slide 9 · Les recommandations

- **Message** : les patrouilles d'été sont rentables dans tous les cas ; la colonne de renfort l'est dès qu'elle
  aide à contenir un grand feu.
- **À l'oral** : « Pour chaque mesure, on donne le coût et le nombre d'hectares qu'elle doit éviter pour se
  rembourser. Ce chiffre ne dépend d'aucune hypothèse. Les patrouilles d'été coûtent 34 à 41 000 euros et se
  remboursent dès 7 à 15 hectares évités. La colonne de renfort les jours de danger élevé coûte 177 à 272 000
  euros. Le groupe près des communes isolées n'est pas rentable seul : on le fusionne avec la colonne. Et on ne
  crée pas de points d'eau sur le seul critère de distance. »
- **D'où viennent les chiffres** :

| Mesure | Coût par an | Calcul du coût | Doit éviter |
|---|---|---|---|
| R1, colonne si IFM ≥ 21,3 | 177 à 272 k€ | 39 jours × 4 529 à 6 964 €/jour (C1, tableau 9) | 38 à 102 ha |
| R2, groupe près des 39 communes | 66 à 114 k€ | 39 jours × 1 697 à 2 911 €/jour (C1, tableau 9) | 14 à 43 ha |
| R3, patrouilles 12 h-20 h, juin-sept. | 34 à 41 k€ | 122 jours × 8 h × 4 pompiers = 3 904 h × 8,61 à 10,43 €/h (C3) | 7 à 15 ha |
| R4, pas de point d'eau sur la seule distance | 0 € | — | — |

  - « Doit éviter » = coût ÷ coût d'un hectare (bas ÷ 4 661 €, haut ÷ 2 661 €).
  - ROI : on suppose un effet central (R1 baisse l'échappement des jours à risque de 5 points, R2 comble la
    moitié de l'écart de trajet, R3 dissuade 10 % des départs du créneau). Le gain se calcule avec 13 ha par feu
    échappé (feux ordinaires) ou 106 ha (grands feux compris), à 3 661 €/ha.
- **Questions possibles** :
  - *Vos effets sont-ils prouvés ?* Non, ce sont des hypothèses, données en trois scénarios. C'est pour cela que
    le chiffre central de la présentation est le seuil de rentabilité, qui n'en dépend pas.
  - *Le coût des patrouilles est-il complet ?* Il ne compte que le personnel. Le véhicule et le carburant ne sont
    pas chiffrés faute de source publique.

## Slide 10 · Ce que nous recommandons

- **Message** : 0,21 à 0,31 M€ par an, environ 2 % du coût des feux.
- **À l'oral** : « Nous recommandons les patrouilles d'été, plus une colonne de renfort les jours d'IFM élevé,
  placée près des communes isolées. Cela coûte 0,21 à 0,31 million d'euros par an, environ 2 % de ce que coûtent
  les feux. Il suffit d'éviter 45 à 118 hectares par an pour se rembourser, alors que 3 179 hectares brûlent en
  moyenne. Nos limites : l'IFM n'est chargé que pour 2016-2019, chaque feu est placé au centre de sa commune, et
  nous mesurons des liens, pas des preuves de cause. La suite : charger l'IFM 2020-2025, ajouter les massifs
  forestiers et suivre ces KPI dans le tableau de bord. »
- **D'où viennent les chiffres** :
  - 0,21 M€ = 34 k€ (R3) + 177 k€ (R1) ; 0,31 M€ = 41 k€ + 272 k€ ;
  - 2 % : 0,21 ÷ 14,8 = 1,4 % et 0,31 ÷ 8,5 = 3,6 % ;
  - 45 ha = 211 k€ ÷ 4 661 €/ha ; 118 ha = 313 k€ ÷ 2 661 €/ha.
- **Question possible** : *Pourquoi ne pas additionner les gains ?* R1 et R3 visent en partie les mêmes jours
  d'été. Les additionner compterait deux fois les mêmes feux évités.

## Slide 11 · Ouverture : après le feu

- **Message** : un hectare brûlé garde de la valeur, à condition d'agir vite. La Gironde a les atouts pour la
  récupérer : une filière bois sur place, des propriétaires organisés en ASA de DFCI, un label carbone qui a déjà
  servi après 2022.
- **À l'oral** : « Une partie des feux échappera toujours. Que faire des hectares brûlés ? D'abord récolter le bois
  vite : un hectare brûlé contient jusqu'à 5 100 euros de pin, et en 2022, entre 16 et 42 millions d'euros ont été
  perdus selon la vitesse de récolte. Ensuite, financer la replantation par le carbone : un hectare replanté
  rapporte environ 5 600 euros de certificats, plus que les 2 000 à 4 000 euros qu'il coûte. Après 2022, seulement
  13 % des surfaces en ont profité. Enfin, replanter plus résistant, en plaçant pistes et coupures là où nos KPI
  montrent des secours lointains. C'est urgent : le feu de Saumos a brûlé près de 40 000 hectares en juillet
  2026. »
- **D'où viennent les chiffres** (calculs détaillés : `docs/kpi/methode_calculs.md`, section 10) :
  - 96 m³ par ha = 2 millions de m³ brûlés en 2022 ÷ 20 800 ha (C2) ;
  - 5 100 € = 96 m³ × 53 €/m³ (C7) ; c'est un plafond, car ce prix vient de ventes de gros bois ;
  - 16 à 42 M€ = 106 M€ de bois × une décote de 15 à 40 % (P1, presse) ;
  - 5 600 € = 1,02 Mt de CO₂ ÷ 5 000 ha × (1 − 22 % de rabais) × 35 €/t (C6) ;
  - 13 % = 3 800 ha replantés avec le Label ÷ 30 000 ha touchés (C6) ;
  - 86 % = part du pin maritime dans les replantations du Label (C6) ;
  - 39 800 ha = feu de Saumos (C8) ; 200 M€ = 39 800 ha × 96 m³ × 53 €, en supposant la même densité qu'en 2022.
- **Questions possibles** :
  - *Ce feu de 2026 est-il dans vos données ?* Non. La BDIFF s'arrête en 2025, donc il n'entre dans aucun KPI. On
    l'utilise seulement pour donner l'ordre de grandeur de l'enjeu.
  - *Le carbone paie-t-il vraiment la replantation ?* Les 35 € sont payés par l'entreprise. Une partie va aux
    intermédiaires, et les certificats portent sur 30 ans : il faut donc un préfinancement. L'ordre de grandeur
    reste favorable.
  - *Pourquoi replanter du pin maritime, s'il brûle ?* Sur les sables des Landes, c'est l'essence la plus adaptée.
    La résistance vient surtout du mélange avec des feuillus en lisière et des coupures, comme le demande le Sénat
    (recommandation n° 67).
