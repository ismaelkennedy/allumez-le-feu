-- Régions au 1er janvier du millésime du COG.
-- Grain : une région.

select
    "REG"                as code_region,
    "LIBELLE"            as nom_region,
    "CHEFLIEU"           as code_commune_chef_lieu

from {{ source('cog', 'regions') }}
