-- Dimension secours : casernes de pompiers et points d'eau incendie de Nouvelle-Aquitaine. Affichés sur la carte.
-- Grain : une caserne ou un point d'eau.
-- Mêmes points d'eau que le calcul des distances (int_feux_distance_point_eau) : OpenStreetMap, plus ceux publiés
-- par les SDIS 16, 24 et 86. Un point présent dans les deux sources apparaît deux fois, l'un sur l'autre.

with secours as (

    select id_secours, categorie, type, nom, lat, lon, 'OpenStreetMap' as source
    from {{ ref('stg_osm_secours') }}

    union all

    select 'pei/' || id_pei, 'point d''eau', type, null, lat, lon, 'SDIS ' || code_departement
    from {{ ref('stg_pei_sdis') }}

)

select
    id_secours,
    categorie,
    type,
    nom,
    lat,
    lon,
    source,
    -- Point d'eau utilisable en forêt : tout sauf les poteaux incendie (réseau d'eau urbain).
    categorie = 'point d''eau' and type <> 'fire_hydrant'   as est_point_eau_massif

from secours
