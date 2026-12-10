-- Jours fériés de métropole.
-- Grain : un jour férié (de 2006 à 5 ans après l'année en cours).
--
-- Le fichier est un seul objet JSON { "2024-07-14": "14 juillet", ... } : json_each en fait une ligne par date.
-- Les deux jours fériés propres à l'Alsace-Moselle (Vendredi saint, 26 décembre) n'y sont pas.

select
    cast(jour.key as date)                      as date_jour,
    jour.value ->> '$'                          as nom_jour_ferie

from {{ source('calendrier', 'jours_feries') }} as fichier,
    json_each(fichier.content) as jour
