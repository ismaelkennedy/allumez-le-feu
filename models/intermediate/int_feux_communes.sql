-- Feux rattachés à leur commune actuelle, avec département et région actuels.
-- Grain : un feu. Les feux non rattachables sont dans int_feux_rejets (jamais perdus).
-- Le territoire est celui du COG actuel : un feu de 2016 sur Marcillac compte pour
-- Val-de-Livenne, ce qui permet de comparer les communes d'une année à l'autre.

select
    feux.id_feu,
    feux.annee,
    -- Numéro BDIFF : unique seulement par année et département (d'où id_feu).
    feux.numero,
    feux.date_heure_alerte,
    feux.date_alerte,
    feux.code_commune_declare,
    rattachement.code_commune,
    communes.nom_commune,
    communes.code_departement,
    departements.nom_departement,
    communes.code_region,
    regions.nom_region,
    -- Département noté dans la BDIFF, conservé pour la jointure avec la Météo des forêts
    -- (identique au département actuel, sauf si la commune a changé de département).
    feux.code_departement                as code_departement_declare,
    rattachement.statut_rattachement,
    feux.surface_parcourue_ha,
    feux.surface_foret_ha,
    feux.surface_maquis_garrigues_ha,
    feux.surface_autres_naturelles_ha,
    feux.surface_agricole_ha,
    feux.surface_autres_ha,
    feux.precision_surfaces,
    feux.code_type_peuplement,
    feux.cause,
    feux.deces_ou_batiments_touches,
    feux.nb_deces,
    feux.nb_batiments_detruits,
    feux.nb_batiments_partiellement_detruits,
    feux.donnees_partielles,
    feux.est_outre_mer

from {{ ref('stg_bdiff_incendies') }} as feux
join {{ ref('int_feux_rattachement_communes') }} as rattachement
    on rattachement.code_commune_declare = feux.code_commune_declare
    and rattachement.date_alerte = feux.date_alerte
join {{ ref('stg_cog_communes') }} as communes
    on communes.code_commune = rattachement.code_commune
join {{ ref('stg_cog_departements') }} as departements
    on departements.code_departement = communes.code_departement
join {{ ref('stg_cog_regions') }} as regions
    on regions.code_region = communes.code_region
