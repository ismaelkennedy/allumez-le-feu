-- Événements sur les communes (fusions, changements de nom, de code...) depuis 1943.
-- Grain : une ligne avant -> après d'un événement (une fusion de 3 communes = 3 lignes).
-- Sert à rattacher un code commune ancien (ex. feu de 2016) à la commune actuelle.
-- Codes d'événement (MOD) : voir la documentation du COG sur insee.fr.

select
    cast("MOD" as integer)          as code_evenement,
    cast("DATE_EFF" as date)        as date_effet,
    "TYPECOM_AV"                    as type_commune_avant,
    "COM_AV"                        as code_commune_avant,
    "LIBELLE_AV"                    as nom_commune_avant,
    "TYPECOM_AP"                    as type_commune_apres,
    "COM_AP"                        as code_commune_apres,
    "LIBELLE_AP"                    as nom_commune_apres

from {{ source('cog', 'mouvements') }}
