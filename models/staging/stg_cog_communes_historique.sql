-- Historique des communes depuis 1943 : base de la dimension commune historisée (SCD2).
-- Grain : une commune x une période de validité (une nouvelle période à chaque changement
-- de nom ou à chaque disparition / réapparition du code).

select
    "COM"                                   as code_commune,
    "LIBELLE"                               as nom_commune,
    cast("DATE_DEBUT" as date)              as date_debut,
    -- Vide = période toujours en cours.
    cast("DATE_FIN" as date)                as date_fin,
    "DATE_FIN" is null                      as est_en_cours

from {{ source('cog', 'communes_depuis_1943') }}
where "TYPECOM" = 'COM'
    -- 2 périodes de 0 jour dans le millésime 2026 (commune créée et fusionnée le même jour,
    -- ex. Freigné 2018-01-01 -> 2018-01-01) : elles ne recouvrent aucune date, on les écarte.
    and ("DATE_FIN" is null or "DATE_FIN" > "DATE_DEBUT")
