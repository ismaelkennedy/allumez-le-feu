-- Température maximale, humidité minimale et vent le plus fort par station Météo-France et par jour.
-- Grain : une station x un jour (depuis 2016, première année de la BDIFF chargée).
--
-- Deux fichiers par station : TX (température max, °C), FXY (vent le plus fort, m/s) et DXY (sa direction,
-- degrés depuis le nord) viennent de RR-T-Vent, UN (humidité relative min, %) de autres-parametres.
-- Moins de stations mesurent l'humidité et la direction du vent : UN et DXY sont souvent vides.
-- Codes qualité Météo-France : 1 = validée, 0 = protégée, 9 = non vérifiée (écartée, quelques dizaines).
-- Le département est donné par les 2 premiers chiffres du numéro de station (NUM_POSTE).
--
-- Exception à la règle « staging = vue » : les fichiers 1950-2024 font ~290 Mo compressés.
-- En table, ils ne sont relus qu'au dbt build, pas à chaque requête sur les marts.

{{ config(materialized='table') }}

with temperatures as (

    select
        "NUM_POSTE"                                       as code_station,
        "NOM_USUEL"                                       as nom_station,
        "AAAAMMJJ"                                        as jour,
        case when "QTX" in ('0', '1') then cast("TX" as double) end as temperature_max,
        case when "QFXY" in ('0', '1') then cast("FXY" as double) end as vent_max_ms,
        case when "QDXY" in ('0', '1') then cast("DXY" as integer) end as direction_vent_max,
        cast("LAT" as double)                             as lat,
        cast("LON" as double)                             as lon
    from {{ source('meteo_quotidienne', 'temperatures') }}
    where "AAAAMMJJ" >= '20160101'

),

humidites as (

    select
        "NUM_POSTE"                                       as code_station,
        "NOM_USUEL"                                       as nom_station,
        "AAAAMMJJ"                                        as jour,
        case when "QUN" in ('0', '1') then cast("UN" as integer) end as humidite_min,
        cast("LAT" as double)                             as lat,
        cast("LON" as double)                             as lon
    from {{ source('meteo_quotidienne', 'autres_parametres') }}
    where "AAAAMMJJ" >= '20160101'

)

select
    code_station || '-' || jour                                     as id_mesure,
    code_station,
    coalesce(t.nom_station, h.nom_station)                          as nom_station,
    left(code_station, 2)                                           as code_departement,
    strptime(jour, '%Y%m%d')::date                                  as date_mesure,
    t.temperature_max,
    h.humidite_min,
    t.vent_max_ms,
    t.direction_vent_max,
    coalesce(t.lat, h.lat)                                          as lat,
    coalesce(t.lon, h.lon)                                          as lon

from temperatures as t
full join humidites as h using (code_station, jour)
-- Jours où la station n'a rien mesuré de tout ça : rien à garder.
where t.temperature_max is not null or h.humidite_min is not null or t.vent_max_ms is not null
