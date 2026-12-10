-- Une seule ligne par SDIS et par année : un fichier téléchargé en double compterait deux fois.
select code_sdis, annee, count(*) as nb_lignes
from {{ ref('stg_sdis_interventions') }}
group by code_sdis, annee
having count(*) > 1
