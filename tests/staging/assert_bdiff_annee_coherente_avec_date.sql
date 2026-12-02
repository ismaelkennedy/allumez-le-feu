-- L'année du feu correspond à l'année de sa date de première alerte.

select id_feu, annee, date_alerte
from {{ ref('stg_bdiff_incendies') }}
where annee <> year(date_alerte)
