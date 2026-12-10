-- Calendrier : pour chaque jour, jour de la semaine, vacances scolaires (zone A) et jour férié.
-- Grain : un jour, sur la période couverte par le fichier des vacances (1990-2028).
-- Sert à fct_jours_departement (un jour) et à fct_feux (jour de l'alerte).

select
    vacances.date_jour,
    isodow(vacances.date_jour)                          as jour_semaine,      -- 1 = lundi ... 7 = dimanche
    isodow(vacances.date_jour) in (6, 7)                as est_weekend,
    vacances.est_vacances_zone_a,
    vacances.nom_vacances,
    -- Hors de la période du fichier des jours fériés (avant 2006, après l'année en cours + 5) : inconnu, pas « non ».
    case
        when vacances.date_jour between periode.premier_jour and periode.dernier_jour
        then feries.date_jour is not null
    end                                                 as est_ferie,
    feries.nom_jour_ferie

from {{ ref('stg_calendrier_vacances') }} as vacances
cross join (
    select
        make_date(year(min(date_jour)), 1, 1)    as premier_jour,
        make_date(year(max(date_jour)), 12, 31)  as dernier_jour
    from {{ ref('stg_calendrier_jours_feries') }}
) as periode
left join {{ ref('stg_calendrier_jours_feries') }} as feries
    on feries.date_jour = vacances.date_jour
