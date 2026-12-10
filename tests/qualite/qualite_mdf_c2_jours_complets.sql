-- Règle C2 (docs/regles_qualite.md, Météo des forêts) : chaque jour de la saison a une ligne
-- pour chaque département, sans jour manquant.
-- Pourquoi : un jour sans niveau, c'est un feu qu'on ne peut pas relier au danger du jour.
-- La saison va du premier au dernier jour publié de chaque année (de fin mai-début juin à fin septembre-début octobre).
-- Résultat : la liste des jours manquants, par département. Le test alerte, il ne bloque pas.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).

{{ config(severity = 'warn') }}

with niveaux as (

    select code_departement, date_niveau
    from {{ ref('stg_meteo_des_forets') }}

),

saisons as (

    select
        year(date_niveau)   as annee,
        min(date_niveau)    as premier_jour,
        max(date_niveau)    as dernier_jour
    from niveaux
    group by year(date_niveau)

),

jours as (

    select annee, cast(unnest(generate_series(premier_jour, dernier_jour, interval 1 day)) as date) as jour
    from saisons

),

departements as (

    select unnest(list_value{{ departements_qualite() }}) as code_departement

)

select
    d.code_departement,
    j.annee,
    j.jour as jour_manquant

from jours as j
cross join departements as d
left join niveaux as n
    on n.code_departement = d.code_departement
    and n.date_niveau = j.jour
where n.date_niveau is null
order by d.code_departement, j.jour
