# Améliorations de l'app avant le rendu : tableau de bord simplifié et lecture critique des KPI

> **Décision** : le tableau de bord est **façon Power BI** : des filtres en haut, **nos 5 KPI en tuiles** (le KPI de décision et les 4 KPI de pilotage de `KPI.pdf`), chacune avec sa **valeur**, sa **question** (Q1 à Q3) et un **badge de confiance** dont la raison s'affiche au survol ; puis une grille de graphiques où **un clic sur une barre filtre les autres**. La lecture critique (**ce que ces chiffres permettent de dire, et ce qu'ils ne permettent pas de dire**) et les limites sont repliées en bas.
> **À aligner** : depuis la PR #14 (fusionnée le 10 décembre 2026), la liste de KPI de référence est `docs/kpi/kpi.md`, et `KPI.pdf` est archivé. Le tableau de bord suit encore l'arbre de `KPI.pdf` : l'écart, KPI par KPI, est en section 8.
> **Règle suivie partout : rien n'est inventé.** Chaque chiffre affiché est calculé à l'exécution à partir de la base (`data/warehouse/feux.duckdb`) ou de `data/raw/`. Ce qui n'est pas dans les données reste « À rédiger » ou « Non mesuré ».
> La carte, le chargement des données et les onglets de texte ont aussi été corrigés : les affirmations fausses relevées sont listées avec leur correction (sections 2.3, 3 et 5), et l'app ne plante plus sur une base verrouillée ou un fichier abîmé.

| | |
|---|---|
| Date | 2026-12-10 |
| Rédigé par | Hoa Cong |
| Statut | Proposé, à valider par le groupe. Commité sur `dev` (`aa47154`), fusionné avec la PR #14 |
| Fichiers modifiés | `main/tableau_de_bord.py`, `main/app.py`, `main/donnees.py`, `main/style.css`, `main/.streamlit/config.toml`, `SOURCES.md`, `docs/decisions/choix-app-tableau-de-bord.md` (sections 4 et 5) |

---

## 1. Comment le travail a été fait

| Décision | Pourquoi |
|---|---|
| **Quatre chantiers en parallèle, un périmètre chacun** : la carte (`app.py`, bloc `with carte:`), le tableau de bord (`tableau_de_bord.py`), le chargement (`donnees.py`), les textes et le style (onglets « Méthode et données » et « Sources et mentions », `config.toml`) | Travailler en parallèle sans se marcher dessus la veille du rendu |
| **Aucun commit pendant le travail, aucune installation** | Le groupe a relu le diff (`git diff`) avant de commiter ; l'environnement `env/` reste tel quel |
| **Chaque chiffre ajouté a sa source** (requête DuckDB, colonne ou fichier), et une partie a été **recalculée une seconde fois** indépendamment (section 6) | Consigne : rien d'inventé, tout vient des données |
| **Vérification** : `streamlit.testing.v1.AppTest` sur `main/app.py`, en changeant les sélecteurs (Gironde, Nouvelle-Aquitaine, Creuse, Charente, Deux-Sèvres, Lot-et-Garonne ; années 2016 à 2025) et les commandes de la carte | Aucune exception dans aucun cas. La version Power BI a aussi été regardée dans Edge, en thème clair et sombre, avec un clic sur un graphique (section 2.4) |

## 2. Tableau de bord

### 2.1 Nouvelle structure

Une première version mettait les 5 KPI dans un tableau de texte (KPI | Valeur | Question | Confiance | Pourquoi). Le groupe a demandé un tableau de bord **façon Power BI, plus visuel et interactif** : c'est la version actuelle.

1. **Filtres de la page** : Territoire (Gironde par défaut), Année (boutons, la plus récente par défaut), « Effacer les filtres ».
2. **Nos 5 KPI en tuiles** : valeur, détail du calcul, question Q1 à Q3, badge de confiance (raison au survol du « ? »), courbe année par année quand la base a au moins trois valeurs. La tuile du KPI de décision est plus large et porte un trait vert en haut.
3. **Indicateurs opérationnels et contexte** : départs de feu, départs par jour de danger élevé, feux éteints à moins de 1 ha, grands feux de plus de 100 ha, distance médiane au point d'eau de massif, bâtiments détruits et endommagés, décès.
4. **Grille de graphiques** :
   - quand et pourquoi les feux partent : mois, heures, causes (cliquables) ;
   - ce qui fait grandir un feu : part des feux de 1 ha ou plus selon le niveau de danger, le trajet depuis la caserne, la distance au point d'eau ;
   - où : massifs, cliquables, et végétation brûlée ;
   - le seuil de renforcement : départs ou hectares par jour, selon le niveau de danger et dans la grille température × humidité ;
   - la liste des communes où créer des points d'eau.
5. **Repliés en bas** : feux ayant touché des habitations, lecture critique, options de la décision et limites.

Aucune analyse n'a été supprimée.

### 2.2 Choix de conception

| Décision | Pourquoi | Alternative écartée |
|---|---|---|
| **Vue KPI = 5 tuiles** (valeur, détail, question, badge de confiance, raison au survol) | Demande du groupe : du visuel plutôt que du texte. Le niveau de confiance reste visible sans survol, grâce au badge | Le tableau de texte de la première version : complet, mais trop de texte à lire |
| **Questions Q1 à Q3 mot pour mot d'après `KPI.pdf`** (partie III ; le fichier est archivé dans `docs/kpi/archives/` depuis la PR #14). `docs/kpi/kpi.md` garde les mêmes questions | Ne pas reformuler une question validée par le groupe | Des reformulations plus courtes, écartées : elles changeaient le sens |
| **Valeur du KPI de décision affichée avec sa division** : « 29,8 ha », et dessous « 119 ha brûlés de juin à septembre ÷ 4 jours de danger élevé » | Le nom seul se lit « 29,8 ha brûlés chacun de ces jours », ce qui est faux : ces 4 jours n'ont brûlé que 20,25 ha. La formule de la fiche 1 divise la surface de toute la saison par le nombre de jours de danger élevé | Renommer le KPI, qui garde son nom du glossaire et de `KPI.pdf` |
| **Confiance calculée** : solide, fragile, proxy, non mesuré, ou non calculable (0 jour de danger élevé) | Chaque niveau découle d'un effectif, d'une mesure de remplacement ou d'une donnée absente, pas d'un jugement | Une note chiffrée ou un feu tricolore : le rouge est réservé aux feux, et une note cache la raison |
| **Taux d'échappement « fragile » sous 10 feux de plus de 10 ha** (`GRANDS_FEUX_MINI`), avec la fourchette « un feu de plus ou de moins » | Gironde 2025 : 129 départs mais 3 feux de plus de 10 ha ; un de plus ou de moins donne 1,6 % ou 3,1 % au lieu de 2,3 % | Le garde-fou `FEUX_MINI` (30 feux) seul, qui aurait dit « solide » ; un intervalle statistique, illisible pour la direction |
| **KPI de décision « fragile » aussi sous 30 départs dans l'année** | Deux-Sèvres 2025 : 20 jours de danger élevé, mais 126 ha venus de 4 feux | Le garde-fou `JOURS_MINI` (10 jours) seul |
| **Bloc « permettent / ne permettent pas de dire »** : chaque phrase est construite à partir des valeurs calculées, et n'apparaît que si un garde-fou la soutient ; rien de causal | Lecture critique sans affirmer ce que les chiffres ne montrent pas | Un texte rédigé à la main, qui se périme et risque d'affirmer |
| **Comparaison entre saisons seulement s'il y a au moins deux saisons d'au moins 10 jours de danger élevé** ; sinon, l'app dit combien la base en a | Gironde : aucune saison n'atteint 10 jours (1 en 2024, 4 en 2025) ; région : une seule (2025) | Comparer avec l'année précédente : sur 1 jour en 2024, l'écart tromperait |
| **Ligne « par niveau »** : niveau le plus haut contre le plus bas, avec le nombre de jours, sans verdict | C'est la question du seuil, sans conclure à la place du SDIS | « Le seuil sépare bien les jours à risque » |
| **Analyses en grille de graphiques, la lecture critique et les limites repliées** | Simplicité et visuel demandés | Supprimer Massifs, Prévention ou Végétation |
| **Badges de confiance en couleur, toujours avec une icône et un libellé** : vert solide, orange fragile, bleu proxy, gris non mesuré ; jamais de rouge | Le niveau ne se lit jamais à la couleur seule ; le rouge reste réservé aux feux et au danger | Des pastilles de couleur seules ; un feu tricolore |
| **Date de début de la Météo des forêts, période publiée et SDIS présents dans la base calculés à l'exécution** | Ils suivent les rechargements de la base | « juin 2024 », « SDIS 16, 24 et 86 » écrits en dur |

### 2.3 Erreurs corrigées (ce qui était affiché avant était faux)

| Avant | Après | Source |
|---|---|---|
| Part des surfaces estimées calculée sur tous les feux, y compris ceux sans précision : Nouvelle-Aquitaine 2016, **13 %** | Calculée sur les feux renseignés : **77 %** (63 sur 82), avec le nombre de feux sans précision (390) | `fct_feux.precision_surfaces` |
| Feux touchant les habitations : **0** les années où la case BDIFF est vide | « — » et **Non mesuré** quand la case est vide pour tous les feux (2016, 2018 à 2021) | `fct_feux.deces_ou_batiments_touches` |
| Bâtiments détruits ou endommagés, décès : **0** quand la colonne est vide | « non renseigné » | même table |
| Délai d'intervention : « heures d'alerte, de départ et d'arrivée absentes » | Seules les heures de départ et d'arrivée manquent : l'heure d'alerte est dans la BDIFF | `fct_feux.date_heure_alerte` |
| Mois du pic : citait un mois sans départ (« janv. et avr. : 100 % » pour 1 feu) | Seuls les mois avec des départs comptent | `fct_feux.date_heure_alerte` |
| Grille météo : citait une « pire case » à 0,00 départ | Masquée quand aucune case n'a de départ | `fct_jours_departement` |
| Titre des massifs : « le plus de feux de 1 ha » avec 0 feu de 1 ha ou plus | Titre conditionné à au moins un feu de 1 ha | `fct_feux` |
| Volet Niveau de danger : « pas de niveau en 2024 » (Creuse 2024) | Le niveau existe en base, il est utilisé | `fct_jours_departement.niveau_danger` |
| Légende : « Seulement 0 jours… ratio fragile » alors que le ratio s'affichait « — » ; pluriels « 1 jours », « 1 départs » | Fonction `nombre()` : le pluriel commence à 2, et la phrase disparaît quand le ratio n'existe pas | — |
| « BD Forêt… date de 2009 » | « antérieure aux feux de 2022 », comme le dit `docs/sources/fiche-bd-foret.md` (millésime non vérifié) | fiche source |

### 2.4 Style Power BI et interactivité

| Décision | Pourquoi | Alternative écartée |
|---|---|---|
| **Fond gris clair (`#f3f2f1`) sous des tuiles blanches**, police **Segoe UI** (`main/.streamlit/config.toml`, `main/style.css`) | Les codes visuels de Power BI, demandés par le groupe. Segoe UI est la police de Windows ; ailleurs, la police native de Streamlit prend le relais, sans service extérieur | Une police téléchargée (Google Fonts) : un appel réseau de plus, et un envoi de données au service |
| **Une tuile = un conteneur Streamlit à clé `tuile-…`**, stylé en CSS | Sans composant ni dépendance en plus | Un composant HTML sur mesure : plus de code, et il casse le thème sombre |
| **Tuiles sombres (`#22201d`) en thème sombre**, que le thème vienne du système ou du menu ⋮ de l'app : couleurs en `light-dark()` dans `style.css`, qui suit le thème affiché par Streamlit | Le tableau de bord reste lisible quand on bascule entre clair et sombre, sans recharger. Vérifié dans Edge : système clair ou sombre, thème clair, sombre ou « système » dans le menu | Suivre le thème du système (`prefers-color-scheme`, première version) : tuiles blanches sur fond noir quand on choisissait « sombre » dans le menu |
| **Barres d'une seule teinte, l'orange des feux de la carte (`#d9531e`)** | Une série par graphique, donc une seule couleur. Contraste de 4 pour 1 sur les tuiles claires comme sombres (3 pour 1 demandé pour un graphique) | Plusieurs couleurs par graphique : la couleur ne porterait aucune information |
| **Barres estompées sous 30 feux**, avec la mention « Barres estompées : moins de 30 feux, à confirmer » (pâles en clair, foncées en sombre, d'où « estompées ») | La lecture critique reste visible dans le graphique, sans texte en plus | Masquer ces barres : on perdrait l'information |
| **Filtre croisé** : un clic sur une barre (mois, heure, cause, massif) filtre les autres graphiques ; les barres non choisies s'estompent ; Maj + clic pour en garder plusieurs ; « Effacer les filtres » remet tout à zéro | L'interactivité de Power BI. Lecture des clics avec `st.altair_chart(on_select="rerun")`, sans dépendance en plus | Un filtre par liste déroulante pour chaque dimension : plus de contrôles, moins direct |
| **Les KPI ne suivent pas le filtre croisé** : ils portent toujours sur l'année entière, et l'écran le dit | Les fiches définissent les KPI sur une année (ou une saison) : filtrés sur un mois ou une cause, ils ne seraient plus les KPI des fiches | Filtrer aussi les KPI, comme Power BI le fait par défaut |
| **Les graphiques du seuil ne suivent que le filtre des mois**, et l'écran le dit quand un autre filtre est posé | Un jour n'a ni heure, ni cause, ni massif | Les filtrer quand même : faux |
| **Nombres des graphiques au format français** (« 1,73 », « 25 % ») | Vega écrit à l'anglaise (« 1.73 ») | Laisser le format anglais |
| **Étiquettes de valeurs au bout des barres** quand il y a peu de barres ; texte de la couleur du texte de la page (`currentColor`), donc du thème affiché, même après une bascule | Comme les étiquettes de données de Power BI. Aucun gris n'atteint 4,5 pour 1 sur les deux fonds à la fois (calculé) | Une seule couleur de texte : illisible en thème sombre (vu dans Edge) |
| **Courbe année par année dans les tuiles KPI** quand la base a au moins trois valeurs ; pas de flèche de hausse ou de baisse | La tendance se voit sans affirmer de progrès : les effectifs sont petits (3 feux de plus de 10 ha en Gironde en 2025) | Une flèche d'écart avec l'année précédente, qui jugerait un écart de un ou deux feux |
| **Indicateurs opérationnels en petits chiffres**, sous les KPI | Les indicateurs de l'arbre restent visibles, sans concurrencer les 5 KPI | Les replier dans un volet (première version) |

Vérifié : `AppTest` sans exception pour la Gironde, la Nouvelle-Aquitaine, la Creuse et les Deux-Sèvres en 2016, 2019, 2022, 2024 et 2025, et avec des filtres croisés simulés (août ; août et malveillance ; janvier et cause naturelle, qui ne laissent aucun feu ; un massif). Dans Edge : rendu clair et sombre, bascule entre clair, sombre et « système » depuis le menu ⋮ sans recharger (tuiles, fond et étiquettes suivent, quel que soit le thème du système), et clic sur « août » qui filtre les autres graphiques. Valeurs recalculées dans DuckDB pour la Gironde en 2025 : 79 % éteints à moins de 1 ha, 0 feu de plus de 100 ha, 3,7 km au point d'eau en médiane, 2,0 départs par jour de danger élevé (8 ÷ 4), bâtiments et décès non renseignés.

## 3. Carte

| Décision | Pourquoi | Alternative écartée |
|---|---|---|
| **Surface affichée telle que la base la donne** (4 décimales au plus) ; « Surface inconnue » si elle manque | L'arrondi à 2 décimales affichait « 0,0 ha brûlés » pour 528 des 4 003 feux | « moins de 0,01 ha » : un seuil écrit en dur |
| **Légende des couleurs des feux** au-dessus de la carte (le 1er, le 11, le 21, dernier jour du mois) | Elle était absente à l'écran. Les teintes sortent de la même fonction que la carte ; le dernier jour vient de `calendar.monthrange` | Une barre en dégradé, qui demandait du HTML à part |
| **Textes d'aide** sur « Mois », « Zones » et « Afficher » | Seul « Jour » en avait un | Changer les libellés, déjà validés |
| **« Après le feu » : le compte s'affiche**, calculé sur les feux affichés (par exemple « Feux de Gironde affichés : 37, dont 2 avec une image après le feu ») | La couche pouvait rester vide sans message | Un message seulement s'il n'y a aucune image : il cache que la couverture est partielle |
| **Légende « Après le feu » corrigée** | Elle disait « pour chaque feu de Gironde de 1 ha ou plus » : faux, seuls 11 des 27 feux concernés en 2025 ont une image | — |
| **Constantes `HA_TAILLE_REELLE` (1 ha) et `PIXELS_FEU` (3 pixels)**, utilisées par le dessin et par la légende | La légende ne peut plus contredire le code | Les laisser en dur dans le texte |
| **Mois par défaut = le mois qui compte le plus de feux dans l'année affichée** ; message clair si la base n'a aucun feu | Une table vide faisait planter la carte ; le mode toutes années confondues peut tomber sur un mois vide si une année incomplète est chargée | Garder le mode toutes années confondues |
| **Mesures de vent sans vitesse ou sans direction retirées** | `round(NaN)` ferait planter la carte (aucun cas dans la base actuelle) | Les remplacer par 0 : une valeur inventée |
| **`itertuples` au lieu de `iterrows`** pour les infobulles | 293 → 56 ms mesurés, une fois par démarrage | Un cache de plus : la fonction est déjà en cache |

## 4. Chargement des données

| Décision | Pourquoi | Alternative écartée |
|---|---|---|
| **Base illisible (verrouillée par un `dbt build`, abîmée, sans schéma `marts`) → message d'erreur avec le texte exact de DuckDB, notification visible depuis tous les onglets, arrêt** ; seules `duckdb.IOException` et `duckdb.CatalogException` sont interceptées | Plus de trace Python ; la cause n'est pas devinée, celle de DuckDB est affichée telle quelle | Réessayer en boucle ; renvoyer un tableau vide (les appelants planteraient) ; intercepter toutes les erreurs (cacherait les vrais bugs) |
| **Fichier de contours ou d'images abîmé ou manquant → avertissement, le fichier est ignoré** | L'app plantait ; la carte garde les ronds à la place des contours | Mettre les contours en cache, exclu volontairement par la docstring |
| **Vent : deux colonnes inutiles (`id_mesure`, `code_station`) ne sont plus lues** | 635 → 364 ms et 30,4 → 18,7 Mo mesurés ; aucun appelant ne s'en sert (vérifié) | Ne garder que les 6 colonnes utilisées, écarté pour laisser de la marge à la carte |
| **Pas de changement sur les autres fonctions** | Gain mesuré faible | Élaguer les colonnes |

Neuf cas testés (base absente, abîmée, sans `marts`, verrouillée ; geojson tronqué ; image manquante ; index d'images abîmé ; JSON sans `features` ; cas normal) : aucun ne produit d'exception. Le premier affichage ne change pas : le vent ne se charge qu'au clic sur « Vent ».

## 5. Textes, sources et accessibilité

| Décision | Pourquoi | Alternative écartée |
|---|---|---|
| **Couleurs du thème sombre définies dans `main/.streamlit/config.toml`** | Lancée depuis la racine, l'app héritait du thème de l'app qualité : fond blanc en mode sombre, onglet actif à 2,14:1 de contraste (minimum AA : 4,5:1). Après : 8,45:1 | Modifier le `config.toml` racine, dont l'app qualité dépend |
| **« Les données » : chiffres calculés à l'exécution** (années, nombre de départements, feux avec contour) | Règle « rien en dur » ; « 16 des 136 feux » était faux : la base en donne 14 | Corriger le chiffre en dur |
| **« Contexte » : un tableau calculé des jours de danger en Gironde** (niveau 2, 3 et 4 ou plus, par été) | Seul fait de contexte calculable et utile au choix du seuil | Reprendre des fiches de `docs/`, pas issues des données |
| **« À rédiger » gardé** pour les feux de l'été 2026, les moyens du SDIS 33 et le calcul du niveau de la Météo des forêts | Absents des tables que lit l'app | Les remplir depuis `docs/` |
| **« (pas sur la carte) » retiré** pour les points d'eau des SDIS 16, 24 et 86 | Faux : ils sont sur la carte | — |
| **Méthode, étape 5 : « l'objectif est d'arrêter chaque départ avant 1 ha »** au lieu de « échappe à l'attaque » | « Échappement » désigne les feux de plus de 10 ha dans le tableau de bord : les deux se confondaient | — |
| **Garde-fous : « n'entre pas dans les moyennes par jour »** au lieu de « n'est pas affichée » | Faux : les barres de part de feux de 1 ha ou plus montrent tous les niveaux | — |
| **Vent ajouté aux sources** ; BDIFF : lien vers les mentions légales (section 7) ; année de la mention Copernicus calculée depuis `images_apres.json` | Le tableau des sources de l'app doit suivre `SOURCES.md` | — |
| **`SOURCES.md` : 16 → 14 feux avec contour sur 136 en 2025** | Vérifié dans la base (`source_position like 'contour%'`). Remplacé, à la fusion de la PR #14, par la phrase de Melissa sur 2022 et 2025 (section 7) | — |
| **`style.css` inchangé** | Tous les contrastes passent AA (texte 17,6:1 en clair, 15,2:1 en sombre ; légendes 4,6:1 et 6,1:1) | — |

## 6. Chiffres recalculés une seconde fois, directement dans la base

Requêtes DuckDB en lecture seule sur `marts.fct_feux` et `marts.fct_jours_departement`. Tous concordent avec l'app.

| Chiffre affiché | Valeur |
|---|---|
| Surface par jour de danger élevé (ancien KPI de décision), Gironde 2025 | 119,09 ha de juin à septembre ÷ 4 jours de niveau 3 ou plus = 29,8 ha ; 8 départs ces 4 jours, qui ont brûlé 20,25 ha |
| Surface par jour de danger élevé, Nouvelle-Aquitaine 2025 | 1 280 ha ÷ 78 jours-départements = 16,4 ha |
| Taux d'échappement, Gironde 2025 | 3 sur 129 = 2,3 % à plus de 10 ha ; 27 sur 129 = 20,9 % à 1 ha ou plus (seuil depuis le 10 décembre 2026) |
| Couverture en eau (proxy), Gironde 2025 | 31 % des départs à moins de 2 km ; 11 sur 129 = 9 % à moins de 1 km (seuil depuis le 10 décembre 2026) |
| Trajet médian, Gironde 2025 | 11,3 min |
| Surfaces estimées, Nouvelle-Aquitaine 2016 | 63 sur 82 renseignées ; 472 feux |
| Départs de feu dans la base | 4 003, de 2016 à 2025, 12 départements |
| Feux avec contour, 2025 | 14 sur 136 feux de 1 ha ou plus, dont 3 en Gironde |
| Jours de danger en Gironde | 2024 : 120 jours publiés, 14 au niveau 2 ou plus, 1 au niveau 3 ; 2025 : 120, 41, 4 ; premier niveau publié le 4 juin 2024 |
| Par niveau, Nouvelle-Aquitaine 2025 | départs par jour : 0,12 (niveau 1), 0,61 (niveau 2), 0,72 (niveau 3) ; ha par jour : 0,14, 1,65, 7,19 |
| Feux touchant les habitations, Gironde 2025 | case remplie pour les 129 feux, cochée pour aucun |

## 7. À décider ou à vérifier par le groupe

| Sujet | Ce qu'on a constaté | Action |
|---|---|---|
| **Mise en ligne** | `.gitignore` exclut `data/` et la base ; la base fait 247 Mo, au-dessus de la limite de 100 Mo par fichier de GitHub. Déployée depuis le dépôt (Streamlit Community Cloud), l'app n'aurait aucune donnée | Démo en local, ou décider d'un hébergement des données |
| **Licences contradictoires** | `docs/licences_sources.md` dit BDIFF « Licence Ouverte 2.0, vérifiée » ; `SOURCES.md` et l'app disent « pas de licence ouverte (mentions légales, section 7) ». EFFIS : « libres, à confirmer » contre CC BY 4.0 | Vérifier sur les sites des producteurs, puis aligner les trois |
| **« La zone brûlée y apparaît en brun sombre »** (légende de la carte) | Description visuelle, non vérifiable par les données | La garder ou la retirer |
| **Été 2026** | Les niveaux de la Météo des forêts de 2026 sont en staging (Gironde : 131 jours, 75 au niveau 2 ou plus, 14 au niveau 3), mais les marts s'arrêtent en 2025 | Étendre le calendrier des marts si on veut les montrer |
| **BD Forêt « photos de 2009 »** (`choix-app-tableau-de-bord.md`, section 5) | La fiche source dit « millésime non vérifié » | Vérifier le millésime |
| **Département du niveau de danger** | `int_feux_niveau_danger` joint sur le département déclaré du feu, `fct_jours_departement` sur le département actuel : le niveau peut différer pour quelques feux | Choisir une seule règle dans `models/` |
| **Infobulles à 4 décimales** | « 0,0001 ha brûlés » est exact mais peu lisible | Garder, ou choisir un arrondi annoncé |
| **Phrases non vérifiables par les données**, gardées dans l'app | « OpenStreetMap incomplet en forêt », « un camion roule moins vite sur les pistes », « BD Forêt V3 encore un jeu de test », critère des 200 m (fiche), « très fréquentées l'été » | Les sourcer ou les retirer |
| **Cache sans durée de vie** | Après un nouveau `dbt build`, l'app garde les anciennes données jusqu'au redémarrage | Redémarrer l'app après chaque build (déjà dit dans le README) |
| **Décimales à l'anglaise dans le tableau des communes** | « 8.7 ha », « 4.9 km » : le tableau `st.dataframe` suit la langue du navigateur, pas le format français des graphiques | Garder (le tri des colonnes reste juste), ou passer les nombres en texte et perdre le tri |
| **Base à reconstruire après la PR #14** | La PR ajoute les points d'eau du SDIS 64, l'IFM (Copernicus) et le calendrier (week-end, fériés, vacances). La base locale date d'avant : la couverture en eau et les chiffres de la section 6 peuvent changer | `python extract/telecharger_sources.py` (compte EWDS pour l'IFM), puis `dbt build` ; relancer l'app et refaire les vérifications de la section 6 |
| **Contours Sentinel-2 : « 19 sur 338 »** (`SOURCES.md`, PR #14) | Pas reproductible sur la base locale : `data/raw/sentinel/contours_feux.geojson` n'a que 67 feux traités, tous de 2025, dont 4 fiables. Le chiffre EFFIS de la même ligne est vérifié : 38 contours pour 356 feux de 1 ha ou plus en Nouvelle-Aquitaine (220 en 2022, 136 en 2025) | Relancer `extract/calculer_contours_feux.py` sur 2022 et 2025, ou corriger le chiffre |
| **Heure d'alerte dite « non publique »** (`docs/kpi/kpi.md`, section 9) | La BDIFF la donne : les 1 380 feux de Gironde ont une heure d'alerte (`fct_feux.date_heure_alerte`). Seules les heures de départ et d'arrivée des pompiers manquent | Corriger la phrase dans `kpi.md` |
| **PR ouvertes #15 et #16** | Essai de fusion à blanc avec `dev` (le 10 décembre 2026, après la PR #14) : aucune n'entre en conflit. La #15 (RIM1967) ajoute 10 tests de qualité et `docs/decisions/choix-qualite.md`, sans toucher à l'app. La #16 (Melissa) ajoute le chiffrage des recommandations, l'après-feu, le guide de présentation et le notebook (`nbformat` et `nbconvert` en plus dans `requirements.txt`) | Les relire et les fusionner ; refaire la section 8 si la #16 change encore `kpi.md` |
| **Écritures non atomiques dans `extract/`** | `calculer_contours_feux.py`, `extract_effis.py`, `extract_images_apres.py` écrivent sans fichier temporaire ; `extract/commun.py` a déjà une écriture atomique | Réutiliser celle de `commun.py` |

## 8. Écart avec la liste de KPI retenue (`docs/kpi/kpi.md`, PR #14)

La PR #14 de Melissa fait de `docs/kpi/kpi.md` la référence. Le tableau de bord a été construit sur l'arbre de `KPI.pdf`. Le 10 décembre 2026, il a été aligné sur `kpi.md` et sur le pptx « Feux de forêt en Gironde KPI et recommandations » (colonne « Fait »).

La PR #16 (ouverte) va dans le même sens : sa présentation suit `kpi.md` (slides 4 à 7 : D, P1, P2, P3 et T), et la slide 10 annonce « suivre ces KPI dans le tableau de bord » comme la suite du projet. Si le jury ouvre l'app après les slides, il verra l'ancien arbre : le dire à l'oral, ou aligner les tuiles avant.

| KPI de `kpi.md` | Dans le tableau de bord avant | Fait le 10 décembre 2026 |
|---|---|---|
| **D · Taux d'échappement à 1 ha** (KPI de décision), par massif et par classe d'IFM | Tuile « Taux d'échappement (1 ha ou plus) » (passée de 10 à 1 ha le 10 décembre 2026). La part des feux de 1 ha ou plus est dans les graphiques (niveau de danger, trajet, point d'eau) et par intercommunalité ; rien par classe d'IFM | Tuile de décision, en tête (bordure verte). Reste à faire : la classe d'IFM, une fois l'IFM chargé dans la base |
| **P1 · Seuil d'IFM** | Seuil lu sur le niveau de la Météo des forêts et sur la grille température × humidité | Remplacer le niveau par la classe d'IFM (`fct_jours_departement.classe_ifm`) |
| **P2 · Départs hors portée** (15 min ou plus d'une caserne) | Graphique par trajet en 3 tranches : moins de 10, 10 à 20, 20 min ou plus | Tranches de `kpi.md` : moins de 10, 10 à 15, 15 min ou plus. Le tableau « Où créer des points d'eau » devient « Où renforcer en priorité ? » : communes à 15 min ou plus des secours (le « Où » du pptx) |
| **P3 · Créneaux** (heure, jour, vacances, mois) | Mois et heures, cliquables ; part du week-end dans la lecture critique ; pas de vacances | Ajouter le jour de la semaine et les vacances (`fct_feux.jour_semaine`, `est_vacances_scolaires`) |
| **T · Test de l'eau** (moins de 1, 1 à 3, plus de 3 km) | Tuile « Couverture en eau » (part des départs à moins de 2 km) et graphique en 3 tranches : moins de 2, 2 à 5, 5 km ou plus | Tranches de `kpi.md` (moins de 1, 1 à 3, 3 km ou plus) ; la tuile compte les départs à moins de 1 km |
| **S · Surface évitable et ROI** | Absent | Sur `dev`, `kpi.md` le dit non calculé. La PR #16 (ouverte) le calcule : coûts publics sourcés (Cour des comptes 2023, Sénat 2022) et ROI de R1 à R4 en 3 scénarios, dans `notebooks/analyse_kpi.ipynb`. Une fois fusionnée : afficher le seuil de rentabilité de chaque recommandation |
| **C · Contexte** (surface brute, feux de plus de 10 ha et de plus de 100 ha) | La surface par jour de danger élevé est la tuile du KPI de décision ; les feux de plus de 100 ha sont dans la rangée opérationnelle | La surface par jour de danger élevé passe en deuxième tuile |
| Délai d'intervention (écarté, remplacé par P2) | Tuile « Non mesuré » | Tuile retirée |
| Feux touchant les habitations (écarté en Gironde, aucun cas) | Tuile, et la liste des feux dans un volet | Retirer la tuile |

Les valeurs de `kpi.md` (sections 5 et 6) n'ont pas été recalculées ici.


## 9. Présentation pour les métiers (10 décembre 2026)

Le pptx et l'onglet Synthèse s'adressent au SDIS 33 et à la préfecture : ils ne montrent que des chiffres utiles à la décision, pas d'indicateur sur les données elles-mêmes.

| Changement | Pourquoi |
|---|---|
| Pptx, diapo 2 : le pied de page donne « moins de 1 % de probabilité d'être dus au hasard » pour Où, Quand et À quel danger, sans la liste des 4 tests | Le détail (0,3 %, 0,6 %, 0,5 %, points d'eau 17 %) reste dans `methode_calculs.md`, section 11 ; le pied de page ne chevauche plus l'encadré « Surprise » |
| Pptx, diapo 3, mesure 3 : « indispensable pour mesurer l'effet du plan » au lieu de « 99 % des feux sans coordonnées, 62 % sans cause » | Le directeur décide sur l'effet de la mesure, pas sur l'état de la BDIFF |
| Synthèse : les chiffres IFM (39 jours, 53 %, 24 % contre 15 %, colonne, plan, 3 à 9 ans) viennent des résultats 2016-2019 du notebook tant que la base locale n'a pas l'IFM ; plus d'encadré « IFM non chargé » | Mêmes chiffres que la diapo, recalculés dès que l'IFM est dans la base |
| App : « Prototype, chiffres à valider » et « À rédiger » retirés ; décès et bâtiments masqués les années où la BDIFF ne les donne pas | Pas de message « on n'a pas la donnée » face aux métiers |
| Tableau « Options de la décision » : la création de points d'eau n'est plus présentée comme un moyen d'éteindre avant 1 ha | Contredisait la mesure 4 du pptx (aucun effet mesuré) |
