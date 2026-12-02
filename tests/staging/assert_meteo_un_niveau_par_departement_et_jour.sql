-- Unicité du grain : un seul niveau de danger par département et par jour.
-- Échoue si un jour a deux bulletins (ex. un fichier de saison téléchargé en double).

select code_departement, date_niveau, count(*) as nb_lignes
from {{ ref('stg_meteo_des_forets') }}
group by code_departement, date_niveau
having count(*) > 1
