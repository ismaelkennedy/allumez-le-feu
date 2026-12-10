-- Casernes de pompiers et points d'eau incendie de Nouvelle-Aquitaine (OpenStreetMap).
-- Grain : un objet OSM (nœud, chemin ou relation).
--
-- Le classement se fait sur les balises qui ont servi à la requête Overpass :
--   amenity=fire_station -> caserne ;
--   emergency=...        -> point d'eau (citerne, point d'aspiration, réserve, poteau incendie).
-- On ne se fie pas à amenity pour les points d'eau : quelques poteaux portent une balise amenity
-- sans rapport (boîte aux lettres, poubelle).
-- Un bâtiment ou un bassin n'a pas de position mais un centre (center) : on prend l'un ou l'autre.

with elements as (

    select unnest(json_extract(content::json, '$.elements[*]')) as element
    from {{ source('osm', 'secours') }}

),

balises as (

    select
        element ->> 'type'                                           as type_objet_osm,
        element ->> 'id'                                             as id_objet_osm,
        element -> 'tags' ->> 'amenity'                              as amenity,
        element -> 'tags' ->> 'emergency'                            as emergency,
        element -> 'tags' ->> 'name'                                 as nom,
        cast(coalesce(element ->> 'lat', element -> 'center' ->> 'lat') as double) as lat,
        cast(coalesce(element ->> 'lon', element -> 'center' ->> 'lon') as double) as lon
    from elements

)

select
    -- L'identifiant OSM n'est unique que par type d'objet.
    type_objet_osm || '/' || id_objet_osm                            as id_secours,
    case when amenity = 'fire_station' then 'caserne' else 'point d''eau' end as categorie,
    case when amenity = 'fire_station' then 'fire_station' else emergency end as type,
    nom,
    lat,
    lon

from balises
