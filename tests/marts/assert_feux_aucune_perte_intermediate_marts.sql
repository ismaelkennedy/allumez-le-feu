-- Non-perte entre intermediate et marts : chaque feu rattaché à une commune est dans fct_feux,
-- une seule fois, et fct_feux ne contient aucun feu inconnu de l'intermediate.
-- Échoue (renvoie des lignes) en cas de perte, de doublon ou de feu en trop.

with intermediate as (
    select id_feu from {{ ref('int_feux_communes') }}
),

marts as (
    select id_feu, count(*) as nb_lignes
    from {{ ref('fct_feux') }}
    group by id_feu
)

select coalesce(intermediate.id_feu, marts.id_feu) as id_feu,
    case
        when marts.id_feu is null       then 'perdu entre intermediate et marts'
        when intermediate.id_feu is null then 'dans fct_feux mais pas dans l''intermediate'
        else 'en double dans fct_feux'
    end as probleme
from intermediate
full outer join marts using (id_feu)
where marts.id_feu is null or intermediate.id_feu is null or marts.nb_lignes > 1
