-- Case de la grille IFM (Copernicus, 0,25°) la plus proche de chaque point de Nouvelle-Aquitaine qui en a besoin :
-- position de chaque feu (int_feux_position) et centre de chaque commune (moyenne par département).
-- La grille part de 42,5° N et 2,1° O, au pas de 0,25° : la case la plus proche s'obtient en arrondissant.
-- Grain : un point (feu ou commune).

with points as (

    select 'feu' as type_point, id_feu as id_point, null as code_departement, lat, lon
    from {{ ref('int_feux_position') }}
    where code_region = '75' and lat is not null

    union all

    select 'commune', code_commune, code_departement, lat, lon
    from {{ ref('stg_geo_communes') }}
    where code_region = '75' and lat is not null

)

select
    type_point,
    id_point,
    code_departement,
    round(42.5 + round((lat - 42.5) / 0.25) * 0.25, 2)    as lat_case,
    round(-2.1 + round((lon + 2.1) / 0.25) * 0.25, 2)     as lon_case

from points
