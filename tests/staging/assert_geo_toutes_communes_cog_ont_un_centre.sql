-- Chaque commune du COG doit avoir un centre dans geo.api.gouv.fr :
-- sinon ses feux n'auraient pas de position sur la carte.
-- Échoue si les deux sources ne sont plus au même millésime (ex. nouvelle fusion de communes).

select cog.code_commune, cog.nom_commune
from {{ ref('stg_cog_communes') }} as cog
left join {{ ref('stg_geo_communes') }} as geo
    on geo.code_commune = cog.code_commune
where geo.code_commune is null
