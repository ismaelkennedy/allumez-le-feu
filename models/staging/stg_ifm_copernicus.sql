-- IFM journalier de Copernicus (Fire Weather Index), sur une grille de 0,25° (~25 km).
-- Grain : une case de la grille x un jour.
-- Coordonnées arrondies à 0,01° : elles servent de clé de jointure (int_ifm_cases).

select
    cast("date" as date)                     as date_jour,
    round(cast(lat as double), 2)            as lat_case,
    round(cast(lon as double), 2)            as lon_case,
    cast(ifm as double)                      as ifm

from {{ source('copernicus', 'ifm') }}
where ifm is not null
