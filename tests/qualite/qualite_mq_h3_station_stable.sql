-- Règle H3 (docs/regles_qualite.md, météo quotidienne) : une station garde le même nom
-- et les mêmes coordonnées.
-- Pourquoi : on relie chaque commune à la station la plus proche avec ses coordonnées.
-- Si une station a bougé, la distance calculée serait fausse pour une partie des jours.
-- Résultat : la liste des stations qui ont plusieurs noms ou plusieurs positions. Le test alerte, il ne bloque pas.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).

{{ config(severity = 'warn') }}

select
    code_station,
    count(distinct nom_station)       as nb_noms,
    count(distinct (lat, lon))        as nb_positions,
    string_agg(distinct nom_station, ' / ') as noms

from {{ ref('stg_meteo_quotidienne') }}
where code_departement in {{ departements_qualite() }}
group by code_station
having count(distinct nom_station) > 1
    or count(distinct (lat, lon)) > 1
