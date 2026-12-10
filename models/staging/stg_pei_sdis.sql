-- Points d'eau incendie publiés par les SDIS de Charente, Dordogne, Pyrénées-Atlantiques et Vienne (PIGMA).
-- Grain : un point d'eau.
--
-- Types de chaque SDIS ramenés à ceux d'OpenStreetMap (stg_osm_secours) :
--   poteaux et bouches incendie                            -> fire_hydrant ;
--   réserves et citernes                                   -> water_tank ;
--   points d'aspiration, plans d'eau, puisards, irrigation -> suction_point.
-- Écartés : types absents de la liste (dont « Point d'eau prescrit », pas encore en service),
-- points indisponibles et points sans position.
--
-- SDIS 64 : ses codes courts ne suivent pas ceux des autres (« CI » y désigne une réserve naturelle) :
-- le type est lu dans le libellé complet (nom_typerd) ; disponible = '0' -> indisponible.
-- Écartés aussi : châteaux d'eau, colonnes humides, poteaux relais et « autre ».

with couches as (

    select
        regexp_extract(filename, 'pei_(\d+)\.geojson', 1)           as code_departement,
        content
    from {{ source('pei', 'sdis') }}

),

points as (

    select code_departement, unnest(json_extract(content::json, '$.features[*]')) as point
    from couches

),

champs as (

    select
        code_departement,
        -- PIGMA renumérote les points à chaque appel : extract_pei.py retire ces numéros (fichier stable).
        -- L'identifiant est donc une empreinte du point (département + contenu), stable d'un chargement à l'autre.
        coalesce(point ->> 'id', code_departement || '-' || md5(point::varchar)) as id_pei,
        -- La colonne du type s'appelle « type » en Vienne, « nom_typerd » (libellé) dans les
        -- Pyrénées-Atlantiques, « type_pei » ailleurs.
        case when code_departement = '86' then point -> 'properties' ->> 'type'
             when code_departement = '64' then point -> 'properties' ->> 'nom_typerd'
             else point -> 'properties' ->> 'type_pei' end          as type_sdis,
        case when code_departement = '64' and (point -> 'properties' ->> 'disponible') = '0' then 'INDISPONIBLE'
             else point -> 'properties' ->> 'etat' end               as etat,
        cast(point -> 'geometry' -> 'coordinates' ->> 0 as double)   as lon,
        cast(point -> 'geometry' -> 'coordinates' ->> 1 as double)   as lat
    from points

),

types as (

    select
        code_departement,
        id_pei,
        case
            when code_departement = '64' then
                case
                    when type_sdis like 'POTEAU INCENDIE%' or type_sdis = 'BOUCHE INCENDIE' then 'fire_hydrant'
                    when type_sdis = 'RESERVE ARTIFICIELLE' then 'water_tank'
                    when type_sdis in ('RESERVE NATURELLE', 'POTEAU D''ASPIRATION') or type_sdis like 'POINT ASPIRATION%'
                        then 'suction_point'
                end
            when type_sdis in ('PI', 'BI', 'Poteau incendie', 'Bouche incendie', 'Poteau Incendie', 'Bouche Incendie')
                then 'fire_hydrant'
            when type_sdis in ('CI', 'Réserves (PEI artificiels)', 'CIterne souple', 'Réserve Artificielle')
                then 'water_tank'
            when type_sdis in ('PA', 'PEI naturels', 'Forages, puisards', 'Réseau d''irrigation', 'Point d''Aspiration')
                then 'suction_point'
        end                                                          as type,
        etat,
        lat,
        lon
    from champs

)

select id_pei, code_departement, type, lat, lon
from types
where type is not null
  and lat is not null
  and coalesce(etat, '') <> 'INDISPONIBLE'
