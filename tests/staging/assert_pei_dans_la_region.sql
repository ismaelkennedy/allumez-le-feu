-- Des points d'eau hors de la région trahiraient une autre projection ou des axes inversés.
select *
from {{ ref('stg_pei_sdis') }}
where lon not between -2 and 3
   or lat not between 42.5 and 47.5
