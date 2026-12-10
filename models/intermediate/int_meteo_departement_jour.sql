-- Température maximale et humidité minimale par département et par jour : moyenne d'un panel fixe de stations.
-- Grain : un département x un jour (départements de Nouvelle-Aquitaine, depuis 2016).
--
-- Panel fixe : seules comptent les stations qui ont mesuré au moins 90 % des jours de la période, une liste par
-- variable (moins de stations mesurent l'humidité). Avec toutes les stations, la moyenne bougeait chaque fois qu'une
-- station manquait ou ouvrait (de 20 à 26 stations par jour en Gironde) : jusqu'à 2 °C d'écart un jour donné,
-- sans que le temps ait changé. Une station ouverte en cours de période n'entre donc pas dans le panel.

with mesures as (

    select * from {{ ref('stg_meteo_quotidienne') }}

),

panel as (

    select
        code_station,
        count(temperature_max) >= 0.9 * (select count(distinct date_mesure) from mesures)  as dans_panel_temperature,
        count(humidite_min)    >= 0.9 * (select count(distinct date_mesure) from mesures)  as dans_panel_humidite
    from mesures
    group by code_station

)

select
    mesures.code_departement,
    mesures.date_mesure                                                              as date_jour,
    round(avg(mesures.temperature_max) filter (where panel.dans_panel_temperature), 1) as temperature_max,
    round(avg(mesures.humidite_min) filter (where panel.dans_panel_humidite), 0)      as humidite_min,
    count(mesures.temperature_max) filter (where panel.dans_panel_temperature)        as nb_stations_temperature,
    count(mesures.humidite_min) filter (where panel.dans_panel_humidite)              as nb_stations_humidite

from mesures
join panel
    on panel.code_station = mesures.code_station
group by mesures.code_departement, mesures.date_mesure
