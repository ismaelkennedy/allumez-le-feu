-- Contour retenu pour chaque feu : le nôtre, tracé sur Sentinel-2, s'il est fiable, sinon celui d'EFFIS
-- (même choix que la carte, main/donnees.py). Grain : un feu qui a un contour.
-- On n'en garde que le centre de la surface brûlée, qui sert de position du feu (int_feux_position).
-- Vide au premier lancement : les contours partent des feux de la base (voir pipeline.py).

with contours as (

    select 'Sentinel-2' as source_contour, 1 as priorite, unnest(json_extract(content::json, '$.features[*]')) as contour
    from {{ source('contours', 'sentinel') }}

    union all

    select 'EFFIS', 2, unnest(json_extract(content::json, '$.features[*]'))
    from {{ source('contours', 'effis') }}

),

retenus as (

    select
        contour -> 'properties' ->> 'id_feu'                                as id_feu,
        source_contour,
        st_centroid(st_geomfromgeojson(cast(contour -> 'geometry' as varchar))) as centre
    from contours
    where source_contour = 'EFFIS' or cast(contour -> 'properties' ->> 'fiable' as boolean)
    qualify row_number() over (partition by contour -> 'properties' ->> 'id_feu' order by priorite) = 1

)

select
    id_feu,
    source_contour,
    st_y(centre)    as lat,
    st_x(centre)    as lon

from retenus
