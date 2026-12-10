-- Faits feux : un feu de forêt de la BDIFF avec tout ce que la carte et le tableau de bord affichent.
-- Grain : un feu (France entière, pour le benchmark ; l'app filtre code_region = '75').
--
-- Position : la BDIFF ne donne pas de coordonnées. Le feu est placé au centre de la surface brûlée quand on a
-- son contour, sinon au centre de sa commune ACTUELLE (après fusions, voir int_feux_rattachement_communes) :
-- les feux des communes fusionnées gardent une position (int_feux_position).
-- Distance au point d'eau : depuis cette position. Temps de trajet : depuis le centre de la commune (OSRM).
-- Les deux en Nouvelle-Aquitaine seulement (vides ailleurs).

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
    position.lat,
    position.lon,
    position.source_position,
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

    -- IFM du jour de l'alerte (Copernicus, case de 0,25° la plus proche de la position du feu ;
    -- Nouvelle-Aquitaine et années téléchargées seulement). Classes de danger d'EFFIS.
    ifm.ifm,
    case
        when ifm.ifm is null then null
        when ifm.ifm < 5.2  then '1 très faible (< 5,2)'
        when ifm.ifm < 11.2 then '2 faible (5,2-11,2)'
        when ifm.ifm < 21.3 then '3 modéré (11,2-21,3)'
        when ifm.ifm < 38   then '4 élevé (21,3-38)'
        when ifm.ifm < 50   then '5 très élevé (38-50)'
        else '6 extrême (≥ 50)'
    end                                                         as classe_ifm,

    -- Secours
    trajet.minutes_trajet,
    trajet.caserne_la_plus_proche,
    eau.km_point_eau,
    eau.km_point_eau_massif

from {{ ref('int_feux_communes') }} as feux
left join {{ ref('int_feux_niveau_danger') }} as danger
    on danger.id_feu = feux.id_feu
left join {{ ref('int_feux_position') }} as position
    on position.id_feu = feux.id_feu
left join {{ ref('stg_geo_communes') }} as geo
    on geo.code_commune = feux.code_commune
left join {{ ref('stg_temps_trajet') }} as trajet
    on trajet.code_commune = feux.code_commune
left join {{ ref('int_feux_distance_point_eau') }} as eau
    on eau.id_feu = feux.id_feu
left join {{ ref('int_calendrier_jours') }} as cal
    on cal.date_jour = feux.date_alerte
left join {{ ref('int_ifm_cases') }} as case_ifm
    on case_ifm.type_point = 'feu'
    and case_ifm.id_point = feux.id_feu
left join {{ ref('stg_ifm_copernicus') }} as ifm
    on ifm.lat_case = case_ifm.lat_case
    and ifm.lon_case = case_ifm.lon_case
    and ifm.date_jour = feux.date_alerte
