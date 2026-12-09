-- Contrôle de volume : feux de végétation comptés par les SDIS face aux feux de forêt de la BDIFF.
-- Grain : un département x une année, sur les années présentes dans les deux sources.
--
-- Les deux sources ne comptent pas la même chose : le SDIS compte toutes ses interventions sur de la
-- végétation (herbes, broussailles, talus, forêt), la BDIFF seulement les feux de forêt et d'espaces
-- naturels. Le rapport n'est donc pas censé valoir 1 ; c'est sa STABILITÉ d'une année à l'autre qui compte :
-- un rapport qui s'effondre une année signale un trou de déclaration dans la BDIFF.
-- Feux BDIFF comptés dans leur département actuel (comme fct_feux).

with sdis as (

    select code_departement, annee, sum(nb_feux_vegetation) as nb_feux_vegetation_sdis
    from {{ ref('stg_sdis_interventions') }}
    group by code_departement, annee

),

bdiff as (

    select code_departement, annee, count(*) as nb_feux_bdiff
    from {{ ref('int_feux_communes') }}
    group by code_departement, annee

)

select
    departements.code_departement,
    departements.nom_departement,
    departements.code_region,
    sdis.annee,
    sdis.nb_feux_vegetation_sdis,
    coalesce(bdiff.nb_feux_bdiff, 0)                                        as nb_feux_bdiff,
    round(coalesce(bdiff.nb_feux_bdiff, 0) / nullif(sdis.nb_feux_vegetation_sdis, 0), 3)
                                                                            as part_bdiff_sur_sdis

from sdis
inner join {{ ref('stg_cog_departements') }} as departements
    on departements.code_departement = sdis.code_departement
left join bdiff
    on bdiff.code_departement = sdis.code_departement
    and bdiff.annee = sdis.annee
where sdis.annee between (select min(annee) from {{ ref('int_feux_communes') }})
                     and (select max(annee) from {{ ref('int_feux_communes') }})
