-- Niveau de danger feux de forêt par département et par jour (Météo des forêts).
-- Grain : un département x un jour de validité du niveau.
--
-- Piège de date : la colonne `date` est l'heure de PUBLICATION du bulletin (l'après-midi),
-- et niveau_j1 est le niveau prévu pour le LENDEMAIN. Le niveau du jour J est donc le
-- niveau_j1 du bulletin publié la veille : date_niveau = date du bulletin + 1 jour.
-- (Choix consigné dans le journal de décision.)

with source as (

    select * from {{ source('meteo_des_forets', 'bulletins') }}

),

harmonise as (

    select
        -- 2024-2025 : "1", 2026 : "01" ; la Corse reste "2A" / "2B".
        lpad(trim(num_dep), 2, '0')                       as code_departement,
        -- Colonne renommée en 2025 (dep_nom), revenue à nom_dep en 2026.
        coalesce(nom_dep, dep_nom)                        as nom_departement,
        cast("date" as timestamptz)                       as horodatage_bulletin,
        cast(cast("date" as timestamptz) at time zone 'UTC' as date) as date_bulletin,
        cast(niveau_j1 as integer)                        as niveau_danger,
        cast(niveau_j2 as integer)                        as niveau_danger_lendemain,
        regexp_extract(filename, '[^/]+$')                as fichier_source

    from source

)

select
    code_departement,
    nom_departement,
    cast(date_bulletin + interval 1 day as date)          as date_niveau,
    niveau_danger,
    case niveau_danger
        when 1 then 'faible'
        when 2 then 'modéré'
        when 3 then 'élevé'
        when 4 then 'très élevé'
    end                                                   as libelle_niveau_danger,
    -- Prévision à J+2 du même bulletin : utile pour l'anticipation, pas pour l'analyse.
    niveau_danger_lendemain,
    date_bulletin,
    horodatage_bulletin,
    fichier_source

from harmonise
