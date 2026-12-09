-- Communes au 1er janvier du millésime du COG.
-- Grain : une commune (code INSEE).
-- On garde les communes de plein exercice (COM). Les communes déléguées et associées
-- (COMD, COMA) et les arrondissements de Paris, Lyon, Marseille (ARM) ne sont pas des communes
-- au sens de la dimension territoire : un ancien code se rattache via stg_cog_mouvements.

select
    "COM"                as code_commune,
    "LIBELLE"            as nom_commune,
    "DEP"                as code_departement,
    "REG"                as code_region,
    {{ var('millesime_cog') }} as millesime_cog

from {{ source('cog', 'communes') }}
where "TYPECOM" = 'COM'
