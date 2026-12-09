-- Départements au 1er janvier du millésime du COG.
-- Grain : un département.

select
    "DEP"                as code_departement,
    "LIBELLE"            as nom_departement,
    "REG"                as code_region,
    "CHEFLIEU"           as code_commune_chef_lieu

from {{ source('cog', 'departements') }}
