-- Non-perte entre staging et intermediate : chaque feu du staging se retrouve
-- soit dans int_feux_communes, soit dans int_feux_rejets, jamais dans les deux, jamais dans aucun.
-- Et int_feux_niveau_danger garde tous les feux rattachés.
-- Échoue (renvoie des lignes) en cas de perte ou de doublon.

with staging as (
    select id_feu from {{ ref('stg_bdiff_incendies') }}
),

retenus as (
    select id_feu, 'rattaché' as destination from {{ ref('int_feux_communes') }}
    union all
    select id_feu, 'rejeté' as destination from {{ ref('int_feux_rejets') }}
),

controle_rattachement as (
    select
        coalesce(staging.id_feu, retenus.id_feu) as id_feu,
        count(retenus.id_feu) as nb_destinations,
        bool_or(staging.id_feu is null) as absent_du_staging
    from staging
    full outer join retenus using (id_feu)
    group by 1
)

select id_feu, 'perdu, en double ou inconnu du staging' as probleme
from controle_rattachement
where nb_destinations <> 1 or absent_du_staging

union all

select id_feu, 'absent de int_feux_niveau_danger'
from {{ ref('int_feux_communes') }}
where id_feu not in (select id_feu from {{ ref('int_feux_niveau_danger') }})
