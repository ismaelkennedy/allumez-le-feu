-- Non-perte : le staging contient exactement le nombre de feux annoncé dans l'en-tête de
-- chaque export BDIFF (« Nombre d'incendies suivant les critères de sélection : N »).
-- Échoue (renvoie une ligne) si des feux ont été perdus ou dupliqués à la lecture.

with annonce as (

    select
        regexp_extract(filename, '[^/]+$')                                  as fichier_source,
        cast(regexp_extract(content, 'critères de sélection : (\d+)', 1) as integer) as nb_annonce
    from read_text('data/raw/bdiff/incendies_france_*.csv')

),

lu as (

    select fichier_source, count(*) as nb_lu
    from {{ ref('stg_bdiff_incendies') }}
    group by fichier_source

)

select annonce.fichier_source, nb_annonce, nb_lu
from annonce
full outer join lu using (fichier_source)
where nb_annonce is distinct from nb_lu
