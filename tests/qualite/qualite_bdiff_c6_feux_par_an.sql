-- Règle C6 (docs/regles_qualite.md, BDIFF) : chaque année a un nombre de feux plausible,
-- c'est-à-dire au moins la moitié de la moyenne des autres années du même département.
-- Pourquoi : une année très creuse peut vouloir dire que des feux manquent dans l'export.
-- Ce n'est pas toujours une erreur (2024 est surtout une année calme en Gironde) : il faut vérifier.
-- Résultat : une ligne par département contrôlé et par année sous le seuil. Le test alerte, il ne bloque pas.
-- Années déjà vérifiées : en Gironde, 2021 et 2024 sont sous le seuil, mais la décision est prise
-- (on les garde, ce sont surtout des années calmes, confirmées par les Interventions des SDIS).
-- Elles ne sont plus signalées, pour que le test n'alerte que sur une NOUVELLE année anormale.
-- Elles comptent quand même dans la moyenne des autres années.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).
-- Période contrôlée : 2016 et après, comme les mesures du document (la BDIFF peut être exportée depuis 2006).

{{ config(severity = 'warn') }}

with par_annee as (

    select code_departement, annee, count(*) as nb_feux
    from {{ ref('stg_bdiff_incendies') }}
    where code_departement in {{ departements_qualite() }}
        and annee >= 2016
    group by code_departement, annee

),

avec_moyenne as (

    select
        code_departement,
        annee,
        nb_feux,
        -- Moyenne des AUTRES années du département (on retire l'année elle-même).
        (sum(nb_feux) over (partition by code_departement) - nb_feux)
            / nullif(count(*) over (partition by code_departement) - 1, 0) as moyenne_autres_annees

    from par_annee

)

select
    code_departement,
    annee,
    nb_feux,
    round(moyenne_autres_annees, 1)                              as moyenne_autres_annees,
    round(100.0 * nb_feux / moyenne_autres_annees, 1)            as pct_de_la_moyenne

from avec_moyenne
where nb_feux < 0.5 * moyenne_autres_annees
    and not (code_departement = '33' and annee in (2021, 2024))
