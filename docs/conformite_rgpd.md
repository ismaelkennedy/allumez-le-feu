# Vérification RGPD du dépôt

Rim Zougarh, data quality. Vérification faite le 08/12/2026 sur toutes les branches présentes sur GitHub.

## La question

Est-ce que ce qu'on a mis sur GitHub, et ce que nos outils affichent, permet de reconnaître une personne vivante ?

Le seul point à discuter vient de la BDIFF : pour chaque feu, elle indique le nombre de décès et de bâtiments détruits ou endommagés, avec la commune et la date.

- **Décès** : ce n'est pas une donnée personnelle au sens du RGPD, qui ne s'applique pas aux personnes décédées (considérant 27).
- **Bâtiments** : ils concernent des personnes vivantes (propriétaires, habitants). En théorie, la commune et la date pourraient permettre de retrouver un propriétaire, mais il faudrait chercher l'information ailleurs : le tableau ne donne ni nom ni adresse. Le risque est jugé faible.

Les autres sources ne contiennent aucune donnée personnelle : des niveaux de danger par département, des mesures de stations météo, des cartes, des totaux par service d'incendie.

## Ce que j'ai vérifié

| Ce qu'on a regardé | Ce qu'on a trouvé | Conforme ? |
|---|---|---|
| Fichiers de données sur GitHub | Aucun. Les données restent dans `data/`, sur l'ordinateur de chacun | Oui |
| Fichiers géographiques de Hoa (`main/geo/`) | Contours de la région et des départements, centre des communes (code INSEE, longitude, latitude, intercommunalité) | Oui |
| Adresses e-mail, numéros de téléphone | Aucun | Oui |
| Images des graphiques (`docs/viz/`) | Totaux par jour, par département ou par distance, d'après le nom des fichiers. Images pas ouvertes une par une | Oui, à confirmer en les regardant |
| Noms de l'équipe dans les documents | Nos propres noms, comme auteurs | Oui |
| Pipeline de Melissa (`stg_bdiff_incendies`, `int_feux_communes`) | Garde le nombre de décès et de bâtiments feu par feu, dans la base | Oui |
| Tableau de bord de Hoa (`main/tableau_de_bord.py`, lignes 437 à 458) | Tableau feu par feu avec la commune, la date, les bâtiments touchés et les décès | Oui, risque faible (voir la décision ci-dessous) |

## Décision

Tableau des feux ayant touché des bâtiments : **gardé**. Les décès ne sont pas des données personnelles. Le risque de reconnaître un propriétaire à partir des bâtiments est jugé faible : ni nom ni adresse, seulement la commune et la date. En Gironde, aucun feu n'a touché de bâtiment entre 2016 et 2025. Décision prise avec Hoa le 08/12/2026.

## Point de vigilance

Ma branche `docs/analyse` : le dossier `data/` n'est pas dans le `.gitignore`. Il ne faut jamais faire `git add .` ou `git add -A`, sinon les données brutes partent sur GitHub. À corriger en ajoutant `data/` au `.gitignore`.

## Bilan

Le dépôt GitHub ne contient aucune donnée personnelle, et ce que l'application affiche présente un risque jugé faible. La règle L2 de `regles_qualite.md` a été reformulée en ce sens : le risque ne vient pas des décès, mais seulement, et faiblement, des bâtiments. Elle a été validée avec Hoa le 08/12/2026.
