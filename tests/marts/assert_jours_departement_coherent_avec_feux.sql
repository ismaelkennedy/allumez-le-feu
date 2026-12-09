-- Les deux tables de faits racontent la même chose : par département et par année,
-- le nombre de départs et les hectares de fct_jours_departement égalent ceux de fct_feux.
-- Échoue si un feu tombe hors du calendrier ou dans un département absent du COG.

with par_jours as (
    select code_departement, annee, sum(nb_departs) as nb_departs, sum(ha_brules) as ha_brules
    from {{ ref('fct_jours_departement') }}
    group by all
),

par_feux as (
    select code_departement, annee, count(*) as nb_departs, sum(surface_parcourue_ha) as ha_brules
    from {{ ref('fct_feux') }}
    group by all
)

select *
from par_feux
full outer join par_jours using (code_departement, annee)
where coalesce(par_feux.nb_departs, 0) <> coalesce(par_jours.nb_departs, 0)
   or abs(coalesce(par_feux.ha_brules, 0) - coalesce(par_jours.ha_brules, 0)) > 0.01
