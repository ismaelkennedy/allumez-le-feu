-- Température maximale et humidité minimale par département et par jour : moyenne des stations.
-- Grain : un département x un jour (départements de Nouvelle-Aquitaine, depuis 2016).
--
-- Moyenne simple des stations qui ont mesuré ce jour-là (même calcul que l'app avant les marts).
-- Les deux moyennes ne portent pas sur les mêmes stations : moins de stations mesurent l'humidité.

select
    code_departement,
    date_mesure                                        as date_jour,
    round(avg(temperature_max), 1)                     as temperature_max,
    round(avg(humidite_min), 0)                        as humidite_min,
    count(temperature_max)                             as nb_stations_temperature,
    count(humidite_min)                                as nb_stations_humidite

from {{ ref('stg_meteo_quotidienne') }}
group by code_departement, date_mesure
