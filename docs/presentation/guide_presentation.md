# Guide de la présentation : feux de forêt en Gironde

Ce document accompagne les 3 diapos de
[Feux de forêt en Gironde KPI et recommandations.pptx](../../Feux%20de%20for%C3%AAt%20en%20Gironde%20KPI%20et%20recommandations.pptx).
L'onglet « Synthèse » de l'app reprend les mêmes diapos et recalcule leurs chiffres sur la base. Pour chaque diapo, le
guide donne le message à faire passer, ce qu'on dit à l'oral, d'où vient chaque chiffre et les questions qu'on risque
de nous poser, avec la réponse.

La présentation tient en 3 temps : le paradoxe (diapo 1), l'enquête (diapo 2, le cœur de l'analyse) et le plan
(diapo 3). Les notes de l'orateur du pptx résument les mêmes points.

Pour aller plus loin :
- chaque calcul pas à pas : [docs/kpi/methode_calculs.md](../kpi/methode_calculs.md), section 11 pour les chiffres
  des diapos ;
- la fiche de chaque KPI : [docs/kpi/kpi.md](../kpi/kpi.md) ;
- le code qui recalcule tout : [notebooks/analyse_kpi.ipynb](../../notebooks/analyse_kpi.ipynb).

## Le fil en une phrase

> 78 % des départs de feu sont éteints avant 1 ha, mais les autres font presque toute la surface brûlée. Ces feux
> ont une adresse (3 zones loin des secours), une heure (12 h-20 h, de juin à septembre) et un seuil (IFM ≥ 21,3).
> Des patrouilles et une alerte rouge ciblées coûtent 0,21 à 0,31 M€ par an, environ 2 % de ce que coûtent les feux.

## Les KPI sur les diapos

Chaque KPI de [docs/kpi/kpi.md](../kpi/kpi.md) est nommé sur la diapo où il apparaît. Le fil à dire : un KPI de
décision, le taux d'échappement, mesuré là où le plan agit, avec ce que ça coûte.

| KPI | Diapo | Ce que tu dis |
|---|---|---|
| D · Taux d'échappement (KPI de décision) | 1, sous le 78 % | « 1 feu sur 5 dépasse 1 ha : 298 sur 1 380. C'est le chiffre qu'on veut faire baisser. » |
| P2 · Départs hors portée | 2, « Où » | « Loin des casernes, 3 feux sur 10 dépassent 1 ha, contre 2 sur 10 ailleurs. » |
| P3 · Départs par créneau | 2, « Quand » | « L'après-midi d'été, 1 feu sur 4, contre 1 sur 5 le reste du temps. » |
| P1 · Seuil d'IFM | 2, « À quel danger » | « Les jours de danger météo élevé, 1 sur 4, contre 1,5 sur 10 les autres jours. » |
| T · Test de l'eau | 2, « Surprise » | « Près d'un point d'eau, les feux ne s'arrêtent pas plus tôt. » |
| S · Surface évitable et ROI | 3, « Le calcul » | « Les patrouilles sont payées dès 7 à 15 ha évités par an ; le plan coûte 2 % de ce que coûtent les feux. » |

Si on demande la cible : c'est au SDIS de la fixer. Nous donnons le KPI et sa valeur de référence.

## Les mots à connaître

| Mot | Sens simple |
|---|---|
| Départ de feu | Un feu enregistré dans la BDIFF, quelle que soit sa taille |
| Feu qui passe 1 ha (feu échappé) | Un feu qui atteint 1 ha : on n'a pas réussi à le contenir tout petit |
| Taux d'échappement | Feux qui passent 1 ha ÷ départs. C'est notre KPI de décision |
| IFM | Indice forêt météo : le danger météo du jour (chaleur, sécheresse, vent). Plus il est haut, plus un feu part et se propage facilement |
| Zones isolées | Les communes à 15 min ou plus d'une caserne, regroupées en 3 zones : sud du massif landais, Médoc, nord du Bassin |
| Colonne de renfort | Un groupe de camions et de pompiers venu en renfort pour la journée |
| Se rembourse dès | Le nombre d'hectares qu'une mesure doit éviter chaque année pour couvrir son coût |
| Probabilité d'être dû au hasard | La chance d'observer un tel écart entre deux groupes si, en réalité, ils ne différaient pas. Sous 5 %, l'écart est jugé réel |

## Les références

| N° | Référence | Utilisée pour |
|---|---|---|
| D1 | BDIFF, ministère de l'Agriculture : https://bdiff.agriculture.gouv.fr/ | Tous les feux, 2016-2025 |
| D2 | IFM Copernicus, jeu `cems-fire-historical-v1` : https://ewds.climate.copernicus.eu | Danger météo par jour et à l'endroit de chaque feu |
| D3 | OpenStreetMap (casernes, points d'eau) et OSRM (temps de trajet) | Distances et trajets |
| C1 | Cour des comptes, rapport sur le SDIS de la Gironde (2023) : https://www.ccomptes.fr/sites/default/files/2024-01/NAR2024-003.pdf | Coûts de lutte, coûts des renforts |
| C2 | Sénat, rapport n° 856 (2022) : https://www.senat.fr/rap/r21-856/r21-856_mono.html | Surface de 2022, coût de reconstitution |
| C3 | Arrêté du 26 septembre 2023 (NOR IOME2321525A) | Coût d'une heure de pompier volontaire |
| C4 | Classes de danger EFFIS : https://forest-fire.emergency.copernicus.eu/about-effis/technical-background/fire-danger-forecast | Seuil d'IFM de 21,3 |
| C6 | I4CE, Label bas-carbone, bilan (juin 2025) : https://www.i4ce.org/wp-content/uploads/2025/06/Le-Label-bas-carbone-quel-bilan-apres-6-ans-dexistence_V1.pdf | Carbone par ha replanté |
| C7 | France Bois Forêt, prix des bois sur pied 2026 : https://franceboisforet.fr/wp-content/uploads/2026/05/FBF_PRIX_PIED_2026_11_web.pdf | Prix du pin maritime |
| C8 | Ministère de l'Agriculture, 6 août 2026 : https://agriculture.gouv.fr/incendies-en-gironde-et-dans-les-landes-reconnaissance-dun-sinistre-de-grande-ampleur-pour-les | Feu de Saumos 2026 |

---

## Diapo 1 · Le paradoxe

- **Message** : le SDIS 33 gagne presque toujours, mais les rares feux qui lui échappent font tous les dégâts. La
  question est donc de repérer et d'arrêter ces départs-là avant 1 ha.
- **À l'oral** : « Le 22 juillet 2026, le feu de Saumos a brûlé 39 800 hectares en quelques jours, plus que les dix
  années précédentes réunies. Pourtant, 78 % des départs de feu sont éteints avant 1 hectare : le SDIS gagne presque
  toujours. Le problème, ce sont les rares feux qui passent 1 hectare. Trois feux sur 1 380 font 79 % de la surface
  brûlée en dix ans. Et Saumos coûte à lui seul 106 à 186 millions d'euros d'argent public, plus de dix ans du coût
  moyen des feux en Gironde. Notre question : où et à quel niveau de danger un départ risque-t-il de devenir géant,
  et comment l'arrêter avant 1 hectare ? »
- **D'où viennent les chiffres** :
  - 39 800 ha = feu de Saumos (C8) ; dix années précédentes = 31 793 ha brûlés en Gironde de 2016 à 2025 (D1) ;
  - 78 % = 1 − 298 feux de 1 ha ou plus ÷ 1 380 départs (D1) ; le taux d'échappement est donc de 21,6 % ;
  - 79 % = les 3 plus gros feux, tous de 2022 (Landiras 12 552 ha et 6 743 ha, La Teste-de-Buch 5 709 ha) ÷
    31 793 ha (D1) ;
  - coût public d'un hectare : 2 661 à 4 661 € = 517 € de lutte (10,75 M€ de coûts directs des feux de 2022, C1
    p. 40, ÷ 20 800 ha, C2) + 144 € de zones d'appui (3 M€, C1 p. 41, ÷ 20 800 ha) + 2 000 à 4 000 € de
    reconstitution (C2) ;
  - 106 à 186 M€ = 39 800 ha × 2 661 à 4 661 € ; coût moyen des feux = 3 179 ha par an × 2 661 à 4 661 € = 8,5 à
    14,8 M€ par an.
- **Questions possibles** :
  - *Saumos est-il dans vos KPI ?* Non : nos KPI portent sur les 1 380 départs de 2016 à 2025. Saumos donne l'ordre
    de grandeur de l'enjeu. Les « 3 feux » sont ceux de 2022.
  - *Pourquoi 1 ha ?* C'est la taille au-delà de laquelle un feu n'est plus maîtrisé à l'attaque. Il y en a environ
    30 par an, assez pour suivre une évolution. Les feux de plus de 100 ha ne sont que 9 en 10 ans.
  - *Pourquoi ne pas piloter en hectares ?* Une seule année, 2022, fait 90 % de la surface. Le taux d'échappement se
    suit d'une année à l'autre.

## Diapo 2 · L'enquête

- **Message** : le prochain grand feu a une adresse, une heure et un seuil. Et le réflexe « plus de points d'eau »
  ne tient pas.
- **À l'oral** : « Où ? Dans 3 zones, le sud du massif landais, le Médoc et le nord du Bassin : 23 communes à 15
  minutes ou plus des secours. 30 % des feux y passent 1 hectare, contre 20 % ailleurs. Quand ? De juin à septembre,
  entre midi et 20 heures : ce créneau concentre 52 % des feux qui passent 1 hectare. À quel danger ? Au-dessus d'un
  IFM de 21,3, environ 39 jours par an, presque tous l'été : ces jours-là concentrent 53 % des feux qui passent
  1 hectare. Pour ces trois écarts, il y a moins de 1 % de chances qu'ils soient dus au hasard. La surprise : être
  près d'un point d'eau ne protège pas. 27 % des feux à moins de 1 km d'un point d'eau passent 1 hectare, contre
  21 % ailleurs. »
- **D'où viennent les chiffres** :
  - Où (D1 + D3) : communes dont le centre est à 15 min ou plus d'une caserne, dans 7 intercommunalités (sud du
    massif landais : CC du Sud Gironde, du Bazadais, Convergence Garonne, du Val de l'Eyre ; Médoc : CC Médoc
    Atlantique, Médoc Cœur de Presqu'île ; nord du Bassin : COBAN). Taux d'échappement 30 % dans les zones, 20 %
    ailleurs. Les zones font 13 % des départs et 65 % de la surface brûlée (42 % sans 2022). Probabilité d'être dû
    au hasard : 0,3 % ;
  - Quand (D1) : 621 départs sur le créneau sur 1 380 (45 %), 155 feux de 1 ha ou plus sur 298 (52 %). Taux
    d'échappement 25,0 % sur le créneau, 18,8 % le reste du temps. Hasard : 0,6 % ;
  - À quel danger (D1 + D2, classe « élevé » d'EFFIS, C4, 2016-2019) : 156 jours d'IFM ≥ 21,3 en 4 ans, soit 39 par
    an, dont 139 de juin à septembre ; 67 des 126 feux de 1 ha ou plus ces jours-là (53 %). Par feu, avec l'IFM à
    l'endroit du feu : 65 sur 269 au-dessus du seuil (24 %), 61 sur 395 en dessous (15 %). Hasard : 0,5 % ;
  - Surprise (D1 + D3) : 108 feux à moins de 1 km d'un point d'eau de forêt, 26,9 % passent 1 ha ; 1 272 feux à
    1 km ou plus, 21,1 %. Hasard : 17 %, donc pas d'effet mesuré dans un sens ou dans l'autre.
- **Questions possibles** :
  - *Comment avez-vous choisi les 3 zones ?* On part des communes à 15 min ou plus d'une caserne (39 communes), puis
    on les regroupe par intercommunalité, après coup : 23 d'entre elles forment 3 blocs.
  - *Le trajet est-il exact ?* C'est le trajet en voiture depuis la caserne la plus proche (OpenStreetMap, OSRM)
    jusqu'au centre de la commune du feu, l'échelle à laquelle la BDIFF situe les feux. Pour les grandes communes
    forestières, le feu peut être loin de ce centre.
  - *Les points d'eau augmentent-ils le risque ?* Non. L'écart de 27 % contre 21 % n'est pas significatif (17 % de
    probabilité d'être dû au hasard). On dit seulement que les points d'eau ne baissent pas l'échappement. Les
    poteaux incendie des bourgs sont exclus : ils sont en ville, où les feux sont vus et attaqués vite.
  - *Les résultats tiennent-ils sans 2024 ?* Oui. La BDIFF 2024 ne compte que 17 % des feux de végétation déclarés
    par le SDIS 33 (29 sur 175), contre 24 à 38 % les autres années ; chaque KPI a donc été vérifié sans 2024 (taux
    d'échappement : 21,5 % au lieu de 21,6 %).
  - *Est-ce une preuve de cause ?* Ce sont des écarts mesurés, peu probables par hasard. Le plan est construit pour
    les vérifier : c'est le rôle de la mesure 3.

## Diapo 3 · Le plan

- **Message** : un plan à 0,21-0,31 M€ par an, environ 2 % de ce que coûtent les feux, qui vise les feux de la
  diapo 2. Il se rembourse dès quelques dizaines d'hectares évités.
- **À l'oral** : « Première mesure : des patrouilles d'été dans les 23 communes isolées, de midi à 20 heures, de
  juin à septembre. 34 à 41 000 euros par an ; elles se remboursent dès 7 à 15 hectares évités. Deuxième mesure :
  l'alerte rouge. Les 39 jours où l'IFM dépasse 21,3, une colonne de renfort est placée dans les 3 zones isolées :
  177 à 272 000 euros, remboursés dès 38 à 102 hectares évités. Troisième mesure : géolocaliser chaque départ et
  noter sa cause, pour mesurer l'effet du plan. Quatrième : arrêter de créer des points d'eau sur le seul critère de
  distance. Au total, 0,21 à 0,31 million d'euros par an, environ 2 % de ce que coûtent les feux. Éviter 1 % d'un
  feu comme Saumos, 400 hectares, paie 3 à 9 ans de plan. Le prochain Saumos se jouera dans la première heure : nous
  savons où, quand et à quel danger. »
- **D'où viennent les chiffres** :

| Mesure | Coût par an | Calcul du coût | Se rembourse dès |
|---|---|---|---|
| 1 · Patrouilles, 12 h-20 h, juin-septembre | 34 à 41 k€ | 122 jours × 8 h (976 h) × 4 pompiers = 3 904 h × 8,61 à 10,43 €/h (C3) | 7 à 15 ha |
| 2 · Alerte rouge, IFM ≥ 21,3 | 177 à 272 k€ | 39 jours × 4 529 à 6 964 € par jour de colonne (C1, tableau 9) | 38 à 102 ha |
| 3 · Géolocaliser et noter la cause | faible | Saisie du point de départ et de la cause à chaque intervention | — |
| 4 · Arrêter les points d'eau sur la seule distance | économie | Aucun effet mesuré (diapo 2) | — |

  - « Se rembourse dès » = coût ÷ coût d'un hectare brûlé (bas ÷ 4 661 €, haut ÷ 2 661 €) : il ne dépend d'aucune
    hypothèse sur l'efficacité des mesures ;
  - plan : 0,21 M€ = 34 + 177 k€ ; 0,31 M€ = 41 + 272 k€ ;
  - environ 2 % : 0,21 ÷ 14,8 = 1,4 % et 0,31 ÷ 8,5 = 3,6 % ;
  - 1 % de Saumos = 398 ha × 2 661 à 4 661 € = 1,1 à 1,9 M€, soit 3 à 9 ans de plan à 0,21 à 0,31 M€ par an ;
  - après le feu : 5 100 €/ha = 96 m³ par ha (2 millions de m³ brûlés en 2022 ÷ 20 800 ha, C2) × 53 €/m³ (C7), un
    plafond car ce prix vient de ventes de gros bois ; 5 600 €/ha = 1,02 Mt de CO₂ ÷ 5 000 ha × (1 − 22 % de
    rabais) × 35 €/t (C6) ; Saumos avait déjà brûlé en 2022 (un feu de 3 248 ha, D1).
- **Questions possibles** :
  - *Vos mesures marchent-elles ?* Le chiffre clé est le seuil de remboursement : 7 à 15 ha pour les patrouilles,
    quand 3 179 ha brûlent en moyenne chaque année. La mesure 3 permettra de mesurer l'effet réel.
  - *Pourquoi la colonne dans les 3 zones ?* Un groupe de renfort seul près des communes isolées coûterait 66 à
    114 k€ par an (39 jours × 1 697 à 2 911 €, C1) et ne serait pas rentable seul : peu de feux sont concernés
    (1,7 feu par an au plus). Les jours d'alerte rouge, la colonne se place dans ces zones, sans coût en plus.
  - *Le coût des patrouilles est-il complet ?* Il compte le personnel, au tarif de l'heure de pompier volontaire
    (C3). Le véhicule et le carburant s'y ajoutent.
  - *Pourquoi « coût élevé » pour les points d'eau ?* Créer un point d'eau, ce sont des travaux. Sans effet mesuré
    sur l'échappement, cet argent est mieux placé dans les mesures 1 et 2.
  - *Le carbone paie-t-il vraiment la replantation ?* Les 35 € sont payés par l'entreprise ; une partie va aux
    intermédiaires et les certificats portent sur 30 ans, il faut donc un préfinancement. L'ordre de grandeur
    (5 600 €/ha contre 2 000 à 4 000 € de reconstitution) reste favorable.
