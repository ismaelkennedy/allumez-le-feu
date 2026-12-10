-- Faits jours : un département et un jour, AVEC OU SANS feu.
-- Grain : un département x un jour, sur les années couvertes par la BDIFF chargée.
--
-- Tous les jours sont présents, même sans départ de feu : sinon la moyenne des « départs par jour »
-- à chaque niveau de danger ne compterait que les jours où il y a eu un feu, et serait trop haute.
-- Le calendrier s'arrête à la dernière année de la BDIFF : au-delà, « 0 départ » voudrait dire
-- « pas encore publié », pas « aucun feu ».
--
-- Les feux sont comptés dans leur département actuel (comme fct_feux).
-- Colonnes vides selon la couverture des sources :
--   niveau_danger                  : depuis juin 2024, en saison, en métropole ;
--   temperature_max, humidite_min  : départements de Nouvelle-Aquitaine seulement ;
--   est_vacances_scolaires         : Nouvelle-Aquitaine seulement (toute la région est en zone A) ;
--   est_ferie                      : métropole seulement (jours fériés de métropole) ;
--   ifm, classe_ifm                : Nouvelle-Aquitaine, années de l'IFM téléchargées (Copernicus).

with bornes as (

    select
        make_date(min(annee), 1, 1)       as premier_jour,
        make_date(max(annee), 12, 31)     as dernier_jour
    from {{ ref('int_feux_communes') }}

),

calendrier as (

    select cast(jour as date) as date_jour
    from bornes, generate_series(premier_jour, dernier_jour, interval 1 day) as serie(jour)

),

departements_jours as (

    select
        departements.code_departement,
        departements.nom_departement,
        departements.code_region,
        calendrier.date_jour
    from {{ ref('stg_cog_departements') }} as departements
    cross join calendrier

),

feux_par_jour as (

    select
        code_departement,
        date_alerte                                         as date_jour,
        count(*)                                            as nb_departs,
        count(*) filter (where surface_parcourue_ha >= 1)   as nb_departs_1ha,
        sum(surface_parcourue_ha)                           as ha_brules
    from {{ ref('int_feux_communes') }}
    group by code_departement, date_alerte

)

select
    jours.code_departement,
    jours.nom_departement,
    jours.code_region,
    jours.date_jour,
    extract(year from jours.date_jour)                      as annee,
    danger.niveau_danger,
    danger.libelle_niveau_danger,
    meteo.temperature_max,
    meteo.humidite_min,
    ifm.ifm,
    case
        when ifm.ifm is null then null
        when ifm.ifm < 5.2  then '1 très faible (< 5,2)'
        when ifm.ifm < 11.2 then '2 faible (5,2-11,2)'
        when ifm.ifm < 21.3 then '3 modéré (11,2-21,3)'
        when ifm.ifm < 38   then '4 élevé (21,3-38)'
        when ifm.ifm < 50   then '5 très élevé (38-50)'
        else '6 extrême (≥ 50)'
    end                                                         as classe_ifm,
    cal.jour_semaine,
    cal.est_weekend,
    case when jours.code_departement not like '97%' then cal.est_ferie end            as est_ferie,
    case when jours.code_region = '75' then cal.est_vacances_zone_a end                as est_vacances_scolaires,
    case when jours.code_region = '75' then cal.nom_vacances end                       as nom_vacances,
    coalesce(feux.nb_departs, 0)                            as nb_departs,
    coalesce(feux.nb_departs_1ha, 0)                        as nb_departs_1ha,
    coalesce(feux.ha_brules, 0)                             as ha_brules

from departements_jours as jours
left join {{ ref('stg_meteo_des_forets') }} as danger
    on danger.code_departement = jours.code_departement
    and danger.date_niveau = jours.date_jour
left join {{ ref('int_meteo_departement_jour') }} as meteo
    on meteo.code_departement = jours.code_departement
    and meteo.date_jour = jours.date_jour
left join {{ ref('int_calendrier_jours') }} as cal
    on cal.date_jour = jours.date_jour
left join {{ ref('int_ifm_departement_jour') }} as ifm
    on ifm.code_departement = jours.code_departement
    and ifm.date_jour = jours.date_jour
left join feux_par_jour as feux
    on feux.code_departement = jours.code_departement
    and feux.date_jour = jours.date_jour
