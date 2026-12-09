-- Cohérence des surfaces d'un feu :
--   - surface parcourue strictement positive (un feu enregistré a brûlé quelque chose) ;
--   - aucune surface négative ;
--   - la surface de forêt ne dépasse pas la surface totale parcourue.

select id_feu, surface_parcourue_ha, surface_foret_ha
from {{ ref('stg_bdiff_incendies') }}
where surface_parcourue_ha <= 0
    or least(surface_foret_ha, surface_maquis_garrigues_ha, surface_autres_naturelles_ha,
             surface_agricole_ha, surface_autres_ha) < 0
    or surface_foret_ha > surface_parcourue_ha + 0.0001  -- tolérance d'arrondi
