-- Faits feux : un feu de forêt de la BDIFF avec tout ce que la carte et le tableau de bord affichent.
-- Grain : un feu (France entière, pour le benchmark ; l'app filtre code_region = '75').
--
-- Position : la BDIFF ne donne pas de coordonnées. Le feu est placé au centre de sa commune
-- ACTUELLE (après fusions, voir int_feux_rattachement_communes) : les feux des communes fusionnées
-- gardent une position.
-- Temps de trajet et distance au point d'eau : calculés par commune, en Nouvelle-Aquitaine seulement
-- (vides ailleurs).

select
    -- Identité du feu
    feux.id_feu,
    feux.numero,
    feux.annee,
    feux.date_heure_alerte,
    feux.date_alerte,

    -- Calendrier du jour de l'alerte (vacances : Nouvelle-Aquitaine, zone A ; fériés : métropole)
    cal.jour_semaine,
    cal.est_weekend,
    case when feux.code_departement not like '97%' then cal.est_ferie end             as est_ferie,
    case when feux.code_region = '75' then cal.est_vacances_zone_a end                 as est_vacances_scolaires,

    -- Territoire actuel
    feux.code_region,
    feux.nom_region,
    feux.code_departement,
    feux.nom_departement,
    feux.code_commune,
    feux.nom_commune,
    geo.intercommunalite,
    geo.lat,
    geo.lon,
    feux.code_commune_declare,
    feux.statut_rattachement,

    -- Surfaces (ha)
    feux.surface_parcourue_ha,
    feux.surface_parcourue_ha >= 1                    as depasse_1ha,
    feux.precision_surfaces,
    feux.surface_foret_ha,
    feux.surface_maquis_garrigues_ha,
    feux.surface_autres_naturelles_ha,
    feux.surface_agricole_ha,
    feux.surface_autres_ha,

    -- Cause et conséquences
    feux.cause,
    feux.deces_ou_batiments_touches,
    feux.nb_deces,
    feux.nb_batiments_detruits,
    feux.nb_batiments_partiellement_detruits,

    -- Danger du jour (Météo des forêts, depuis juin 2024 et en saison seulement)
    danger.niveau_danger,
    danger.libelle_niveau_danger,
    danger.couverture_indice,

    -- Secours
    trajet.minutes_trajet,
    trajet.caserne_la_plus_proche,
    eau.km_point_eau,
    eau.km_point_eau_massif

from {{ ref('int_feux_communes') }} as feux
left join {{ ref('int_feux_niveau_danger') }} as danger
    on danger.id_feu = feux.id_feu
left join {{ ref('stg_geo_communes') }} as geo
    on geo.code_commune = feux.code_commune
left join {{ ref('stg_temps_trajet') }} as trajet
    on trajet.code_commune = feux.code_commune
left join {{ ref('int_communes_distance_point_eau') }} as eau
    on eau.code_commune = feux.code_commune
left join {{ ref('int_calendrier_jours') }} as cal
    on cal.date_jour = feux.date_alerte
