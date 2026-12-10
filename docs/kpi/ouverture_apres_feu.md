# Ouverture : que faire des hectares brûlés ?

| | |
|---|---|
| Statut | Ouverture du projet : pistes chiffrées, pas encore calculées dans la base |
| Lien avec le reste | [kpi.md](kpi.md) traite **avant et pendant** le feu (R1 à R4). Ce document traite **après** le feu (pistes O1 à O4) |
| Calculs | [methode_calculs.md, section 10](methode_calculs.md) et [notebook, partie 10](../../notebooks/analyse_kpi.ipynb) |

Une partie des feux échappera toujours, même avec R1 à R4. La question devient alors : **comment limiter la perte,
et même tirer une valeur, d'une forêt qui a brûlé ?** En Gironde, la question est d'actualité : en juillet 2026, le
feu parti de Saumos a brûlé environ **39 800 ha** [C8], deux fois la surface de 2022. Ce feu est postérieur à nos
données (BDIFF 2016-2025) et n'entre dans aucun KPI.

**Légende** : **source** = repris d'un document public ; **calcul** = fait par nous à partir de sources ;
**hypothèse** = choisi par nous, et dit comme tel.

## 1. Pourquoi la Gironde est un cas à part

| Spécificité | Ce que ça change après le feu | Source |
|---|---|---|
| **Une forêt de production** : le massif des Landes de Gascogne, planté de pin maritime (loi de 1857 sur l'assainissement des Landes) | Le bois brûlé a une valeur marchande, et une filière (scieries, papeteries, panneaux) est sur place pour l'acheter ; en 2022, elle a dû organiser des « plans de continuité des approvisionnements » | [C2] |
| **Un massif surtout privé**, financé en partie par ses propriétaires (part exacte à confirmer auprès du CNPF) | Ce sont les propriétaires qui décident de replanter, et qui paient s'ils ne sont pas aidés | [C2] |
| **Le reboisement est obligatoire** pour les forêts gérées durablement | Les propriétaires non assurés subissent une « double peine » : perte du bois et coût de replantation | [C2] |
| **Les ASA de DFCI**, associations de propriétaires créées après le feu de 1949 | Elles entretiennent pistes et points d'eau : c'est l'acteur naturel pour reconstruire une forêt mieux défendue | [C2] |
| **Des sols sableux et pauvres** | Le pin maritime reste l'essence la plus adaptée, ce qui limite la diversification | [C6] p. 30 |
| **Le précédent de 2022** : environ 2 millions de m³ de bois brûlé, soit plus du quart de la récolte annuelle du massif | On connaît l'ordre de grandeur du bois à sauver | [C2] |

## 2. Les pistes chiffrées

### O1 · Récolter le bois brûlé dans l'année

- **Le constat** : un pin brûlé n'est pas perdu. Le cœur du bois reste utilisable (scierie, trituration pour la
  pâte à papier, énergie) s'il est coupé vite, avant que les insectes et le bleuissement ne l'abîment [C2].
- **Le chiffre** :
  - volume brûlé en 2022 : 2 millions de m³ pour 20 800 ha [C2], soit **96 m³ par ha** (calcul) ;
  - prix du pin maritime sur pied en 2025 : **53 €/m³** [C7] ;
  - valeur du bois d'un hectare brûlé : 96 × 53 = **5 100 € par ha** au maximum (calcul), soit **106 M€** pour les
    feux de 2022.
- **Ce qui se perd** : la presse rapporte une décote de 15 à 20 % (un exploitant) à 30-40 % (chute des prix) sur le
  bois brûlé [P1]. Sur 106 M€, c'est **16 à 42 M€ perdus** selon la rapidité de la récolte (hypothèse fondée sur la
  presse).
- **Le levier** : l'arrêté de « sinistre de grande ampleur » permet aux propriétaires d'abattre les arbres brûlés
  sans autorisation préalable [C8]. Il a été pris en 2022 et en 2026.
- **Limite** : 53 €/m³ est un plafond. Ce prix vient de ventes de gros bois, surtout dans le nord-ouest de la France
  [C7, p. 29], alors que les parcelles brûlées mêlent jeunes et vieux arbres.

### O2 · Financer la replantation par le Label bas-carbone

- **Le principe** : une entreprise finance la replantation et reçoit en échange des certificats pour le CO₂ que la
  forêt va stocker. Le ministère de l'Écologie certifie les projets.
- **Le chiffre** :
  - les projets de replantation après incendie déclarent 1,02 million de tonnes de CO₂ sur 5 000 ha [C6, p. 7],
    soit **204 t par ha** (calcul) ;
  - 22 % des certificats ne sont pas émis, par prudence (rabais pour les risques) [C6, p. 8] : il reste **159 t par
    ha** (calcul) ;
  - prix moyen payé par les entreprises : **35 € par tonne** [C6, p. 8] ;
  - valeur des certificats d'un hectare : 159 × 35 = **5 600 € par ha** (calcul), à comparer au coût de
    replantation de **2 000 à 4 000 € par ha** [C2].
- **Lecture** : le carbone peut couvrir le coût de la replantation, de 1,4 à 2,8 fois.
- **Ce qui a été fait en 2022** : le Label a permis de replanter **3 800 ha** sur les 30 000 ha touchés en Gironde,
  soit **13 %** [C6, p. 22].
- **Limites** :
  - les 35 € sont payés par l'entreprise, et une partie va aux intermédiaires (porteur de projet, audit) ;
  - les certificats sont versés sur 30 ans de croissance : il faut un préfinancement pour planter dès la première
    année.

### O3 · Replanter une forêt plus résistante

- **Le constat** : après 2022, le pin maritime occupe **86 %** de la surface replantée avec le Label, avec en
  moyenne 2,5 essences par projet [C6, p. 7 et 30]. Le Sénat demande de conditionner les aides à des essences
  adaptées, d'expérimenter des corridors de feuillus et de maintenir des pare-feux (recommandation n° 67) [C2].
- **Le lien avec nos KPI** : la reconstruction est le moment le moins cher pour bien placer les pistes, les
  coupures et les points d'eau. Nos KPI disent où :
  - P2 : 39 communes sont à 15 min ou plus d'une caserne ;
  - T : un point d'eau en plus ne réduit pas l'échappement à lui seul (R4).
- **Le chiffre** : pas de coût publié par km de piste ou de coupure. **À demander aux ASA de DFCI** avant de
  chiffrer.

### O4 · Suivre la repousse par satellite

- **Le principe** : le projet calcule déjà les contours des feux avec Sentinel-2 (indice NBR, avant et après le
  feu). Le même calcul, refait chaque année, mesure la repousse de la végétation.
- **Le chiffre** : coût nul, avec des images gratuites et un code déjà écrit (`extract/calculer_contours_feux.py`).
- **À quoi il sert** : vérifier que les hectares payés ont bien été replantés, et repérer les parcelles abandonnées.

## 3. Les KPI proposés pour l'après-feu

| KPI | Formule | Valeur connue | Source des données | Statut |
|---|---|---|---|---|
| **A1 · Valeur de bois sauvée** | volume récolté × prix ÷ surface brûlée, en € par ha | 5 100 €/ha au maximum (2022, calcul) | Récolte : Agreste, DRAAF ; prix : [C7] | À construire |
| **A2 · Délai de récolte** | mois entre le feu et la fin de la récolte | Inconnu | ONF, CNPF, coopératives | À demander |
| **A3 · Taux de replantation à 3 ans** | ha replantés ÷ ha brûlés | 2022 : **28 à 41 %** (calcul ci-dessous) | [C6], registre du Label bas-carbone | À construire |
| **A4 · Part financée par le carbone** | ha replantés avec le Label ÷ ha brûlés | 2022 : **13 %** (3 800 ÷ 30 000) | [C6] | À construire |
| **A5 · Diversité replantée** | part du pin maritime dans les surfaces replantées | 2022 : **86 %** (projets du Label) | [C6] | Suivi |
| **A6 · Repousse** | NBR un an, deux ans, trois ans après le feu ÷ NBR avant | Non calculé | Sentinel-2 (déjà dans le projet) | À construire |

**Calcul de A3** : les aides publiques ont replanté environ 8 500 ha et le Label 3 800 ha, sur 30 000 ha
touchés [C6, p. 22]. Le rapport dit que les deux « se combinent » : on ne sait pas s'ils se recouvrent. D'où une
fourchette : 8 500 ÷ 30 000 = **28 %** (recouvrement total) à 12 300 ÷ 30 000 = **41 %** (aucun recouvrement).

**Pourquoi 30 000 ha et pas 20 800 ha** : 20 800 ha est la surface de **forêt** brûlée [C2] ; 30 000 ha est la
surface totale touchée, landes comprises, retenue par I4CE [C6].

## 4. Ordre de grandeur pour le feu de 2026

**Hypothèse** : le feu de Saumos (39 800 ha [C8]) a la même densité de bois que ceux de 2022 (96 m³ par ha).

| | Calcul | Résultat |
|---|---|---|
| Bois brûlé | 39 800 ha × 96 m³ | **3,8 millions de m³**, près de deux fois le volume de 2022 |
| Valeur au prix sain | 3,8 M m³ × 53 € | **200 M€ au maximum** |
| Perte si la récolte traîne (décote de 15 à 40 %) | 200 M€ × 15 à 40 % | **30 à 80 M€** |
| Replantation | 39 800 ha × 2 000 à 4 000 € | **80 à 160 M€** |
| Part payable par le carbone | si 13 % des surfaces, comme en 2022 | 5 200 ha, soit environ **29 M€** de certificats (5 200 × 5 600 €) |

**Lecture** : chaque point de décote évité sur le bois vaut 2 M€. Et chaque point de surface replantée en plus
grâce au carbone apporte environ 2,2 M€ de financement privé (398 ha × 5 600 €).

## 5. Ce qui reste à faire pour en faire des KPI calculés

1. **Charger le registre public du Label bas-carbone** (projets, communes, surfaces, tonnes) :
   https://label-bas-carbone.ecologie.gouv.fr/projets. Il donnerait A3, A4 et A5 par commune.
2. **Refaire le calcul NBR de Sentinel-2** chaque année sur les contours déjà calculés, pour A6.
3. **Récupérer la récolte de bois** de la Gironde (Agreste, enquête annuelle de branche) pour A1.
4. **Demander aux ASA de DFCI** le coût d'un km de piste et d'une coupure, pour chiffrer O3.
5. **Ajouter le feu de 2026** quand la BDIFF 2026 sera publiée, et recalculer tous les KPI.

## 6. Références de ce document

Les références C2, C6, C7, C8 et P1 sont détaillées dans [methode_calculs.md, section 9](methode_calculs.md). En
bref :
- [C2] Sénat, rapport n° 856 (2022) : https://www.senat.fr/rap/r21-856/r21-856_mono.html
- [C6] I4CE, *Le Label bas-carbone : quel bilan après 6 ans d'existence ?* (juin 2025) :
  https://www.i4ce.org/wp-content/uploads/2025/06/Le-Label-bas-carbone-quel-bilan-apres-6-ans-dexistence_V1.pdf
- [C7] France Bois Forêt, *Prix de vente des bois sur pied en forêt privée, indicateur 2026*, p. 28-29 :
  https://franceboisforet.fr/wp-content/uploads/2026/05/FBF_PRIX_PIED_2026_11_web.pdf
- [C8] Ministère de l'Agriculture, communiqué du 6 août 2026 sur les incendies en Gironde et dans les Landes :
  https://agriculture.gouv.fr/incendies-en-gironde-et-dans-les-landes-reconnaissance-dun-sinistre-de-grande-ampleur-pour-les
- [P1] Presse, septembre 2022 (reprise d'une dépêche) : décote du bois brûlé :
  https://lecourrier.vn/apres-les-incendies-le-devenir-incertain-du-bois-brule/1074964.html. **Source de presse, la
  plus faible du projet** : à remplacer par une donnée de l'ONF ou du CNPF si possible.
