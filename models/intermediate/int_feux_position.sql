-- Position de chaque feu. Grain : un feu (France entière).
-- La BDIFF ne donne pas de coordonnées, seulement la commune. Le feu est placé au centre de la surface brûlée
-- quand on a son contour (stg_contours_feux : surtout les grands feux, années calculées seulement), sinon au
-- centre de sa commune actuelle.

select
    feux.id_feu,
    feux.code_region,
    coalesce(contours.lat, communes.lat)                     as lat,
    coalesce(contours.lon, communes.lon)                     as lon,
    case
        when contours.id_feu is not null then 'contour ' || contours.source_contour
        else 'centre de la commune'
    end                                                      as source_position

from {{ ref('int_feux_communes') }} as feux
left join {{ ref('stg_contours_feux') }} as contours
    on contours.id_feu = feux.id_feu
left join {{ ref('stg_geo_communes') }} as communes
    on communes.code_commune = feux.code_commune
