-- fct_jours_departement : une seule ligne (donc un seul niveau de danger) par département et par jour.
-- Un doublon fausserait les « départs par jour » à chaque niveau.

select code_departement, date_jour, count(*) as nb_lignes
from {{ ref('fct_jours_departement') }}
group by code_departement, date_jour
having count(*) > 1
