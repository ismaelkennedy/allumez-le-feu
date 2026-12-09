-- Prérequis de la dimension historisée (SCD2) : pour une même commune, les périodes de
-- validité ne se chevauchent pas. Sinon un feu daté pourrait se rattacher à deux versions.

select a.code_commune, a.date_debut, a.date_fin, b.date_debut as date_debut_suivante
from {{ ref('stg_cog_communes_historique') }} as a
join {{ ref('stg_cog_communes_historique') }} as b
    on a.code_commune = b.code_commune
    and a.date_debut < b.date_debut
    and coalesce(a.date_fin, date '9999-12-31') > b.date_debut
