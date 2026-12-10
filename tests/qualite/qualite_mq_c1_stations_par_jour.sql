-- Règle C1 (docs/regles_qualite.md, météo quotidienne) : chaque jour d'été a des mesures en Gironde.
-- Seuil : au moins 10 stations avec la température max (TX) et 5 avec l'humidité min (UN), chaque jour
-- de juin à septembre, depuis 2016.
-- Pourquoi : avec trop peu de stations, une commune serait reliée à une station très éloignée.
-- Résultat : la liste des jours d'été sous le seuil, y compris les jours sans aucune mesure.
-- Le test alerte, il ne bloque pas.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).
-- Les seuils ont été fixés pour la Gironde : un petit département peut avoir moins de stations.

{{ config(severity = 'warn') }}

with mesures as (

    select code_departement, date_mesure, temperature_max, humidite_min
    from {{ ref('stg_meteo_quotidienne') }}
    where code_departement in {{ departements_qualite() }}

),

annees as (

    select unnest(generate_series(2016, year(max(date_mesure)))) as annee, max(date_mesure) as derniere_mesure
    from mesures

),

jours_ete as (

    select cast(unnest(generate_series(
        make_date(annee, 6, 1),
        least(make_date(annee, 9, 30), derniere_mesure),
        interval 1 day
    )) as date) as jour
    from annees
    where make_date(annee, 6, 1) <= derniere_mesure

),

departements as (

    select unnest(list_value{{ departements_qualite() }}) as code_departement

),

comptes as (

    select
        d.code_departement,
        j.jour,
        count(m.temperature_max) as nb_stations_tx,
        count(m.humidite_min)    as nb_stations_un
    from jours_ete as j
    cross join departements as d
    left join mesures as m
        on m.code_departement = d.code_departement
        and m.date_mesure = j.jour
    group by d.code_departement, j.jour

)

select *
from comptes
where nb_stations_tx < 10
    or nb_stations_un < 5
order by code_departement, jour
