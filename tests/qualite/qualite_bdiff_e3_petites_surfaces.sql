-- Règle E3 (docs/regles_qualite.md, BDIFF) : les très petites surfaces (10 m² ou moins) sont rares,
-- moins de 5 % des feux.
-- Pourquoi : beaucoup de feux à 1 m² pile ressemblent à une valeur mise par défaut, pas à une mesure.
-- Les surfaces sont en hectares dans le staging : on les remet en m² (× 10 000), arrondies,
-- pour éviter les erreurs d'arrondi des nombres à virgule.
-- Résultat : une ligne par département contrôlé au-dessus du seuil. Le test alerte, il ne bloque pas.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).
-- Période contrôlée : 2016 et après, comme les mesures du document (la BDIFF peut être exportée depuis 2006).

{{ config(severity = 'warn') }}

select
    code_departement,
    count(*)                                                          as nb_feux,
    count(*) filter (where round(surface_parcourue_ha * 10000) <= 10) as nb_feux_10m2_ou_moins,
    count(*) filter (where round(surface_parcourue_ha * 10000) = 1)   as nb_feux_1m2,
    round(100.0 * count(*) filter (where round(surface_parcourue_ha * 10000) <= 10) / count(*), 1)
                                                                      as pct_petites_surfaces

from {{ ref('stg_bdiff_incendies') }}
where code_departement in {{ departements_qualite() }}
    and annee >= 2016
group by code_departement
having 100.0 * count(*) filter (where round(surface_parcourue_ha * 10000) <= 10) / count(*) >= 5
