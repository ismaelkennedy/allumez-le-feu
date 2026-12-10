-- IFM moyen d'un département de Nouvelle-Aquitaine pour un jour : moyenne des cases de la grille Copernicus
-- les plus proches de ses communes (chaque case comptée une fois).
-- Grain : un département x un jour (années téléchargées seulement).

with cases_departement as (

    select distinct code_departement, lat_case, lon_case
    from {{ ref('int_ifm_cases') }}
    where type_point = 'commune'

)

select
    cases.code_departement,
    ifm.date_jour,
    round(avg(ifm.ifm), 1)          as ifm,
    max(ifm.ifm)                    as ifm_max

from cases_departement as cases
inner join {{ ref('stg_ifm_copernicus') }} as ifm
    on ifm.lat_case = cases.lat_case
    and ifm.lon_case = cases.lon_case
group by cases.code_departement, ifm.date_jour
