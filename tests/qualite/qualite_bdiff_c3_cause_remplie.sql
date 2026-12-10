-- Règle C3 (docs/regles_qualite.md, BDIFF) : la cause du feu est remplie pour au moins 70 % des feux.
-- Pourquoi : en dessous, la partie connue ne représente peut-être pas le reste, et toute
-- conclusion sur les causes devient fragile.
-- Résultat : une ligne par département contrôlé sous le seuil. Le test alerte, il ne bloque pas le chargement.
-- Alerte attendue : c'est un état connu de la source (38,1 % en Gironde sur 2016-2025).
-- On garde le test pour suivre l'évolution du taux à chaque nouvel export.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).
-- Période contrôlée : 2016 et après, comme les mesures du document (la BDIFF peut être exportée depuis 2006).

{{ config(severity = 'warn') }}

select
    code_departement,
    count(*)                                                     as nb_feux,
    count(cause)                                                 as nb_feux_avec_cause,
    round(100.0 * count(cause) / count(*), 1)                    as pct_cause_remplie

from {{ ref('stg_bdiff_incendies') }}
where code_departement in {{ departements_qualite() }}
    and annee >= 2016
group by code_departement
having 100.0 * count(cause) / count(*) < 70
