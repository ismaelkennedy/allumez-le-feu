-- Garde-fou contre une source vide ou tronquée (couche WFS renommée, réponse Overpass vide, fichier manquant...) :
-- les autres tests passent sur 0 ligne. Seuils autour de la moitié des volumes de décembre 2026.
-- Renvoie chaque contrôle sous son seuil.

with attendus (controle, minimum) as (

    values
        ('points d''eau SDIS 16', 3000),
        ('points d''eau SDIS 24', 4000),
        ('points d''eau SDIS 86', 5000),
        ('casernes OpenStreetMap', 400),
        ('points d''eau OpenStreetMap', 15000),
        ('communes COG', 30000),
        ('centres des communes (geo.api.gouv.fr)', 30000)

),

annees_bdiff as (

    select range as annee
    from range(2016, (select max(annee) + 1 from {{ ref('stg_bdiff_incendies') }}))

),

mesures as (

    select 'points d''eau SDIS ' || code_departement as controle, count(*) as nb
    from {{ ref('stg_pei_sdis') }}
    group by code_departement

    union all

    select case categorie when 'caserne' then 'casernes OpenStreetMap' else 'points d''eau OpenStreetMap' end, count(*)
    from {{ ref('stg_osm_secours') }}
    group by categorie

    union all

    select 'communes COG', count(*) from {{ ref('stg_cog_communes') }}

    union all

    select 'centres des communes (geo.api.gouv.fr)', count(*) from {{ ref('stg_geo_communes') }}

),

controles as (

    select attendus.controle, attendus.minimum, coalesce(mesures.nb, 0) as nb
    from attendus
    left join mesures
        on mesures.controle = attendus.controle

    union all

    -- Chaque année de la BDIFF depuis 2016 (au moins 1 300 feux par an en France).
    select 'feux BDIFF ' || annees_bdiff.annee, 500, count(feux.id_feu)
    from annees_bdiff
    left join {{ ref('stg_bdiff_incendies') }} as feux
        on feux.annee = annees_bdiff.annee
    group by annees_bdiff.annee

    union all

    -- Température chaque jour dans chaque département de la région, jusqu'à la dernière année de la BDIFF
    -- (un fichier « latest » manquant ferait disparaître les dernières années).
    select 'jours de température ' || departements.code_departement || ' ' || annees_bdiff.annee, 300,
        count(distinct meteo.date_mesure)
    from {{ ref('stg_cog_departements') }} as departements
    cross join annees_bdiff
    left join {{ ref('stg_meteo_quotidienne') }} as meteo
        on meteo.code_departement = departements.code_departement
        and year(meteo.date_mesure) = annees_bdiff.annee
        and meteo.temperature_max is not null
    where departements.code_region = '75'
    group by departements.code_departement, annees_bdiff.annee

)

select *
from controles
where nb < minimum
