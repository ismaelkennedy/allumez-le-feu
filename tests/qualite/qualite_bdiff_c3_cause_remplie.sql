-- Règle C3 (docs/regles_qualite.md, BDIFF) : la cause du feu est remplie pour au moins 70 % des feux.
-- Pourquoi : en dessous, la partie connue ne représente peut-être pas le reste, et toute
-- conclusion sur les causes devient fragile.
-- Résultat : une ligne par département contrôlé sous le seuil. Le test alerte, il ne bloque pas le chargement.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).

{{ config(severity = 'warn') }}

select
    code_departement,
    count(*)                                                     as nb_feux,
    count(cause)                                                 as nb_feux_avec_cause,
    round(100.0 * count(cause) / count(*), 1)                    as pct_cause_remplie

from {{ ref('stg_bdiff_incendies') }}
where code_departement in {{ departements_qualite() }}
group by code_departement
having 100.0 * count(cause) / count(*) < 70
