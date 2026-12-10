-- Une seule valeur d'IFM par département et par jour (sinon fct_jours_departement dupliquerait des jours).
select code_departement, date_jour, count(*) as nb
from {{ ref('int_ifm_departement_jour') }}
group by 1, 2
having count(*) > 1
