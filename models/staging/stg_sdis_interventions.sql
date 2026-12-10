-- Interventions des SDIS : feux de végétation, incendies et total des interventions.
-- Grain : un SDIS x une année (2016 à la dernière année publiée).
--
-- Numéros normalisés en codes département du COG : « 1 » -> « 01 », « 2a » -> « 2A ».
-- Deux services n'ont pas de numéro : la brigade des sapeurs-pompiers de Paris (BSPP, Paris et petite
-- couronne, rattachée ici à 75) et le bataillon de marins-pompiers de Marseille (BMPM, rattaché à 13, qui a
-- aussi son SDIS). Les nombres perdent leur séparateur des milliers (espace ou « ? » selon l'année).
-- « N.C. » (non communiqué) ou case vide -> vide : quelques cas en outre-mer.

select
    "Numéro"                                                                            as code_sdis,
    case
        when "Numéro" = 'BSPP' then '75'
        when "Numéro" = 'BMPM' then '13'
        when length("Numéro") = 1 then lpad("Numéro", 2, '0')
        else upper("Numéro")
    end                                                                                 as code_departement,
    cast("Année" as integer)                                                            as annee,
    cast(nullif(regexp_replace("Feux de végétations", '[^0-9]', '', 'g'), '') as integer) as nb_feux_vegetation,
    cast(nullif(regexp_replace("Incendies", '[^0-9]', '', 'g'), '') as integer)          as nb_incendies,
    cast(nullif(regexp_replace("Total interventions", '[^0-9]', '', 'g'), '') as integer) as nb_interventions

from {{ source('sdis', 'interventions') }}
