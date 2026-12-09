-- Feux de forêt de la BDIFF, typés et renommés.
-- Grain : un feu.
--
-- La source lit toutes les lignes du fichier (colonnes c01 à c24, dans l'ordre de l'export) :
-- on ne garde que les lignes de données, celles qui commencent par une année. Ça écarte les
-- lignes d'informations et la ligne des titres, quel que soit leur nombre.
-- Surfaces : publiées en m², converties en hectares (1 ha = 10 000 m²).
-- Minimisation : le nom de commune (fourni par le COG) et le détail des surfaces non boisées
-- (absent depuis 2023, formulaire modifié) ne sont pas repris.

with source as (

    select * from {{ source('bdiff', 'incendies') }}
    where regexp_full_match(c01, '\d{4}')

),

type as (

    select
        cast(c01 as integer)                                  as annee,
        cast(c02 as integer)                                  as numero,
        c03                                                   as code_departement,
        c04                                                   as code_commune_declare,
        strptime(c06, '%Y-%m-%d %H:%M:%S')                    as date_heure_alerte,
        cast(c07 as double) / 10000                           as surface_parcourue_ha,
        cast(c08 as double) / 10000                           as surface_foret_ha,
        cast(c09 as double) / 10000                           as surface_maquis_garrigues_ha,
        cast(c10 as double) / 10000                           as surface_autres_naturelles_ha,
        cast(c11 as double) / 10000                           as surface_agricole_ha,
        cast(c12 as double) / 10000                           as surface_autres_ha,
        lower(c17)                                            as precision_surfaces,
        cast(c18 as integer)                                  as code_type_peuplement,
        c19                                                   as cause,
        case c20 when 'Oui' then true when 'Non' then false end as deces_ou_batiments_touches,
        cast(c21 as integer)                                  as nb_deces,
        cast(c22 as integer)                                  as nb_batiments_detruits,
        cast(c23 as integer)                                  as nb_batiments_partiellement_detruits,
        c24 is not null                                       as donnees_partielles,
        regexp_extract(filename, '[^/]+$')                    as fichier_source

    from source

)

select
    -- Le numéro seul n'est pas unique : il l'est par année et département.
    annee || '-' || code_departement || '-' || numero          as id_feu,
    annee,
    numero,
    code_departement,
    -- Code INSEE au moment du feu : il peut désigner une commune fusionnée depuis
    -- (rattachement à la commune actuelle dans la couche intermediate).
    code_commune_declare,
    date_heure_alerte,
    cast(date_heure_alerte as date)                            as date_alerte,
    surface_parcourue_ha,
    surface_foret_ha,
    surface_maquis_garrigues_ha,
    surface_autres_naturelles_ha,
    surface_agricole_ha,
    surface_autres_ha,
    precision_surfaces,
    code_type_peuplement,
    -- Vide pour environ la moitié des feux : cause non renseignée, et non pas « inconnue ».
    cause,
    deces_ou_batiments_touches,
    nb_deces,
    nb_batiments_detruits,
    nb_batiments_partiellement_detruits,
    donnees_partielles,
    code_departement like '97%'                                as est_outre_mer,
    fichier_source

from type
