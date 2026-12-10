-- Centre et intercommunalité de chaque commune (API Découpage administratif).
-- Grain : une commune (code INSEE du COG en vigueur).
--
-- La BDIFF ne donne pas de coordonnées : un feu est placé au centre de sa commune actuelle.
-- Le centre est le point fourni par l'API (dans la commune), pas le centre de gravité exact.
-- L'API couvre aussi des collectivités d'outre-mer absentes du COG (Saint-Martin, Saint-Pierre-et-Miquelon...).

select
    code                         as code_commune,
    nom                          as nom_commune,
    "codeDepartement"            as code_departement,
    "codeRegion"                 as code_region,
    centre.coordinates[2]        as lat,
    centre.coordinates[1]        as lon,
    epci.code                    as code_intercommunalite,
    epci.nom                     as intercommunalite

from {{ source('geo', 'communes') }}
