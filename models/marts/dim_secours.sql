-- Dimension secours : casernes de pompiers et points d'eau incendie de Nouvelle-Aquitaine (OpenStreetMap).
-- Grain : une caserne ou un point d'eau. Affichés sur la carte.

select
    id_secours,
    categorie,
    type,
    nom,
    lat,
    lon,
    -- Point d'eau utilisable en forêt : tout sauf les poteaux incendie (réseau d'eau urbain).
    categorie = 'point d''eau' and type <> 'fire_hydrant'   as est_point_eau_massif

from {{ ref('stg_osm_secours') }}
