-- Chaque feu avec le niveau de danger Météo des forêts de son département le jour de l'alerte.
-- Grain : un feu (tous les feux, même sans niveau).
-- Sert à la question du seuil : à quel niveau de l'indice les feux partent-ils ?
--
-- Le niveau n'existe que si un bulletin couvrait ce jour-là :
--   - l'indice n'est publié qu'en saison (début juin à fin septembre environ) et depuis 2024 ;
--   - il ne couvre pas l'outre-mer.
-- Les autres feux restent présents avec un niveau vide et le motif dans couverture_indice.

with jours_couverts as (

    select distinct date_niveau
    from {{ ref('stg_meteo_des_forets') }}

)

select
    feux.id_feu,
    feux.annee,
    feux.date_alerte,
    feux.code_commune,
    feux.code_departement,
    feux.code_region,
    feux.surface_parcourue_ha,
    feux.cause,
    niveaux.niveau_danger,
    niveaux.libelle_niveau_danger,
    case
        when niveaux.niveau_danger is not null       then 'couvert'
        when feux.est_outre_mer                      then 'outre-mer : hors indice'
        when jours_couverts.date_niveau is null      then 'jour sans bulletin (hors saison ou avant juin 2024)'
        else 'département absent du bulletin'
    end as couverture_indice

from {{ ref('int_feux_communes') }} as feux
left join {{ ref('stg_meteo_des_forets') }} as niveaux
    on niveaux.code_departement = feux.code_departement_declare
    and niveaux.date_niveau = feux.date_alerte
left join jours_couverts
    on jours_couverts.date_niveau = feux.date_alerte
