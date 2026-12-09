-- Faits vent : le vent le plus fort du jour à une station Météo-France de Nouvelle-Aquitaine.
-- Grain : une station x un jour. Seules les stations qui mesurent aussi la direction (la carte dessine
-- une flèche dans le sens où souffle le vent).

select
    id_mesure,
    code_station,
    nom_station,
    code_departement,
    date_mesure,
    lat,
    lon,
    vent_max_ms,
    direction_vent_max

from {{ ref('stg_meteo_quotidienne') }}
where vent_max_ms is not null
  and direction_vent_max is not null
