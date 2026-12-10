-- Règle E3 (docs/regles_qualite.md, météo quotidienne) : les valeurs sont dans des plages plausibles.
-- Plages : température max (TX) entre -20 et 50 °C, humidité min (UN) entre 0 et 100 %, vent max ≥ 0 m/s.
-- Pourquoi : une valeur hors plage est une erreur de mesure ou de saisie, elle fausserait les moyennes.
-- Résultat : la liste des mesures hors plage. Le test alerte, il ne bloque pas.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).

{{ config(severity = 'warn') }}

select
    id_mesure,
    nom_station,
    date_mesure,
    temperature_max,
    humidite_min,
    vent_max_ms

from {{ ref('stg_meteo_quotidienne') }}
where code_departement in {{ departements_qualite() }}
    and (
        temperature_max not between -20 and 50
        or humidite_min not between 0 and 100
        or vent_max_ms < 0
    )
