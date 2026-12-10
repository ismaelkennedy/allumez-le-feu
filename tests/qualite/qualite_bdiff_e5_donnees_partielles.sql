-- Règle E5 (docs/regles_qualite.md, BDIFF) : aucun feu n'est marqué « Données partielles ou non valides ».
-- Pourquoi : le producteur dit lui-même que les informations de ces feux ne sont pas fiables.
-- Décision proposée : les garder et les repérer, les exclure seulement si un résultat en dépend.
-- Résultat : la liste des feux marqués. Le test alerte, il ne bloque pas.
-- Alerte attendue : 10 feux connus en Gironde, tous en 2017. Un nouveau feu marqué apparaîtrait en plus dans la liste.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).

{{ config(severity = 'warn') }}

select
    id_feu,
    code_departement,
    annee,
    date_alerte,
    surface_parcourue_ha

from {{ ref('stg_bdiff_incendies') }}
where donnees_partielles
    and code_departement in {{ departements_qualite() }}
