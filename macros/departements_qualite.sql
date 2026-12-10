-- Départements contrôlés par les tests de qualité (tests/qualite/).
-- Par défaut : la Gironde seulement, la zone de notre question.
-- Pour contrôler toute la Nouvelle-Aquitaine :
--   dbt test --select path:tests/qualite --vars "{departements_qualite: ['16','17','19','23','24','33','40','47','64','79','86','87']}"
-- Renvoie la liste SQL à mettre après « in », par exemple ('33').

{% macro departements_qualite() %}
    {%- set departements = var('departements_qualite', ['33']) -%}
    ({%- for d in departements -%}'{{ d }}'{%- if not loop.last -%}, {% endif -%}{%- endfor -%})
{% endmacro %}
