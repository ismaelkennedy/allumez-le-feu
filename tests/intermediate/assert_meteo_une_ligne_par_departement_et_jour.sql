-- int_meteo_departement_jour : une seule ligne par département et par jour.

select code_departement, date_jour, count(*) as nb_lignes
from {{ ref('int_meteo_departement_jour') }}
group by code_departement, date_jour
having count(*) > 1
