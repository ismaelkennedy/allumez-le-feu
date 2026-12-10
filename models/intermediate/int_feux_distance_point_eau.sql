-- Distance de chaque feu de Nouvelle-Aquitaine au point d'eau incendie le plus proche.
-- Grain : un feu de Nouvelle-Aquitaine. Position du feu : int_feux_position (centre de la surface brûlée
-- ou de la commune).
--
-- Points d'eau d'OpenStreetMap et ceux publiés par les SDIS 16, 24, 64 et 86 (PIGMA) : un point présent
-- dans les deux ne change pas le plus proche.
-- Deux distances :
--   km_point_eau        : tous les points d'eau, poteaux incendie (fire_hydrant) compris ;
--   km_point_eau_massif : sans les poteaux, qui sont surtout en ville, le long du réseau d'eau.
-- Approximation plane (1 degré de latitude = 111 km, longitude corrigée par cos(latitude)),
-- identique au calcul de l'app : l'erreur est négligeable à l'échelle de quelques kilomètres.
--
-- Pour aller vite, chaque feu n'est comparé qu'aux points d'eau d'un carré de ±0,3° de latitude et ±0,45° de
-- longitude (au moins 33 km de chaque côté en Nouvelle-Aquitaine), et on ne garde que ceux à 30 km au plus :
-- le plus proche trouvé est donc le vrai plus proche. Sans point d'eau à 30 km, la distance reste vide et les
-- tests not_null de fct_feux le signalent (la plus grande distance mesurée est de 23 km).

with feux as (

    select id_feu, lat, lon
    from {{ ref('int_feux_position') }}
    where code_region = '75'

),

points_eau as (

    select type, lat, lon
    from {{ ref('stg_osm_secours') }}
    where categorie = 'point d''eau'

    union all

    select type, lat, lon
    from {{ ref('stg_pei_sdis') }}

),

distances as (

    select
        feux.id_feu,
        points_eau.type,
        111 * sqrt(
            power(feux.lat - points_eau.lat, 2)
            + power((feux.lon - points_eau.lon) * cos(radians(feux.lat)), 2)
        ) as km
    from feux
    join points_eau
        on points_eau.lat between feux.lat - 0.3 and feux.lat + 0.3
        and points_eau.lon between feux.lon - 0.45 and feux.lon + 0.45

)

select
    id_feu,
    round(min(km), 2)                                              as km_point_eau,
    round(min(km) filter (where type <> 'fire_hydrant'), 2)        as km_point_eau_massif

from distances
where km <= 30
group by id_feu
