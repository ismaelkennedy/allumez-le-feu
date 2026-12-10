-- Règle C1 (docs/regles_qualite.md, Interventions des SDIS) : le nombre de feux de végétation est rempli
-- pour les 12 départements de Nouvelle-Aquitaine, chaque année.
-- Pourquoi : cette source sert à situer la Gironde dans la région. S'il manque un département ou une année,
-- la comparaison est fausse sans que rien ne le montre.
-- Résultat : la liste des départements et des années sans valeur (ligne absente ou case vide).
-- Le test alerte, il ne bloque pas.

-- Zone contrôlée : toujours les 12 départements de la région, et pas seulement la Gironde,
-- puisque la règle porte sur la comparaison régionale.

{{ config(severity = 'warn') }}

with departements as (

    select unnest(['16', '17', '19', '23', '24', '33', '40', '47', '64', '79', '86', '87']) as code_departement

),

annees as (

    select distinct annee
    from {{ ref('stg_sdis_interventions') }}

),

valeurs as (

    select code_departement, annee, nb_feux_vegetation
    from {{ ref('stg_sdis_interventions') }}
    -- BSPP est rattachée à 75 et BMPM à 13 : aucun des deux n'est en Nouvelle-Aquitaine.
    where code_sdis not in ('BSPP', 'BMPM')

)

select
    d.code_departement,
    a.annee,
    case when v.code_departement is null then 'ligne absente' else 'case vide' end as probleme

from departements as d
cross join annees as a
left join valeurs as v
    on v.code_departement = d.code_departement
    and v.annee = a.annee
where v.nb_feux_vegetation is null
order by d.code_departement, a.annee
