-- Règle H3 (docs/regles_qualite.md, BDIFF) : le code INSEE a 5 caractères et commence par le code
-- du département. Exemple : un feu en Gironde (33) a un code commune qui commence par 33.
-- Pourquoi : un code qui ne commence pas par le bon département place le feu au mauvais endroit
-- sur la carte et dans les comptes par commune.
-- Le test de Melissa (relationships) vérifie que le code existe ; celui-ci vérifie qu'il est cohérent
-- avec le département déclaré.
-- Résultat : la liste des feux en défaut. Le test alerte, il ne bloque pas.

-- Zone contrôlée : la Gironde par défaut (voir macros/departements_qualite.sql).

{{ config(severity = 'warn') }}

select
    id_feu,
    code_departement,
    code_commune_declare

from {{ ref('stg_bdiff_incendies') }}
where code_departement in {{ departements_qualite() }}
    and (length(code_commune_declare) <> 5
         or left(code_commune_declare, length(code_departement)) <> code_departement)
