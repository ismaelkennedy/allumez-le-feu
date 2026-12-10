-- Vacances scolaires de la zone A, jour par jour.
-- Grain : un jour (de 1990 à 2028).
--
-- Toute la Nouvelle-Aquitaine est en zone A (académies de Bordeaux, Limoges et Poitiers) : seule
-- cette zone est gardée. Le pont de l'Ascension n'est pas toujours compté en vacances par la source
-- (le jeudi est de toute façon férié, voir stg_calendrier_jours_feries).

select
    cast("date" as date)                        as date_jour,
    "vacances_zone_a" = 'True'                  as est_vacances_zone_a,
    nullif("nom_vacances", '')                  as nom_vacances

from {{ source('calendrier', 'vacances') }}
