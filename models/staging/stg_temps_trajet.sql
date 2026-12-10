-- Temps de trajet par la route depuis la caserne la plus proche, par commune de Nouvelle-Aquitaine.
-- Grain : une commune.
--
-- Estimation du délai d'arrivée des pompiers (itinéraire en voiture depuis le centre de la commune,
-- OSRM) : elle ne compte ni le traitement de l'alerte ni le départ de la caserne.
-- Limite connue : en montagne (Pyrénées), OSRM peut passer par des pistes lentes (jusqu'à ~100 min).

select
    code_commune,
    caserne                      as caserne_la_plus_proche,
    cast(km_route as double)     as km_route,
    cast(minutes as double)      as minutes_trajet

from {{ source('osrm', 'temps_trajet') }}
