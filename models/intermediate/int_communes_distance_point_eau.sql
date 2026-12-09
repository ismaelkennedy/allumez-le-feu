-- Distance du centre de chaque commune de Nouvelle-Aquitaine au point d'eau incendie le plus proche.
-- Grain : une commune.
--
-- Les feux sont placés au centre de leur commune (la BDIFF ne donne pas de coordonnées) :
-- la distance d'un feu est donc celle de sa commune, calculée une fois par commune.
-- Deux distances :
--   km_point_eau        : tous les points d'eau OSM, poteaux incendie (fire_hydrant) compris ;
--   km_point_eau_massif : sans les poteaux, qui sont surtout en ville, le long du réseau d'eau.
-- Approximation plane (1 degré de latitude = 111 km, longitude corrigée par cos(latitude)),
-- identique au calcul de l'app : l'erreur est négligeable à l'échelle de quelques kilomètres.

with communes as (

    select code_commune, lat, lon
    from {{ ref('stg_geo_communes') }}
    where code_region = '75'

),

points_eau as (

    select type, lat, lon
    from {{ ref('stg_osm_secours') }}
    where categorie = 'point d''eau'

),

distances as (

    select
        communes.code_commune,
        points_eau.type,
        111 * sqrt(
            power(communes.lat - points_eau.lat, 2)
            + power((communes.lon - points_eau.lon) * cos(radians(communes.lat)), 2)
        ) as km
    from communes
    cross join points_eau

)

select
    code_commune,
    round(min(km), 2)                                              as km_point_eau,
    round(min(km) filter (where type <> 'fire_hydrant'), 2)        as km_point_eau_massif

from distances
group by code_commune
