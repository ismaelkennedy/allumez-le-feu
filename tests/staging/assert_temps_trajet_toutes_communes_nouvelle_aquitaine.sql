-- Chaque commune de Nouvelle-Aquitaine doit avoir un temps de trajet (relancer
-- extract/calculer_temps_trajet.py après un changement de millésime du COG).
-- Avertissement seulement : une commune sans itinéraire routable (île) est possible.

{{ config(severity='warn') }}

select cog.code_commune, cog.nom_commune
from {{ ref('stg_cog_communes') }} as cog
left join {{ ref('stg_temps_trajet') }} as trajet
    on trajet.code_commune = cog.code_commune
where cog.code_region = '75'
  and trajet.code_commune is null
