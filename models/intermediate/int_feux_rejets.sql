-- Feux écartés de la suite du pipeline, avec le motif du rejet.
-- Grain : un feu rejeté. Rien n'est supprimé en silence : un feu est soit dans
-- int_feux_communes, soit ici (vérifié par le test assert_feux_aucune_perte_staging_intermediate).
-- Motifs possibles : commune introuvable dans le COG, commune scindée (rattachement ambigu).
-- Avec la BDIFF 2016-2025 et le COG 2026 : 0 rejet. La table reste en place pour les
-- prochains chargements.

select
    feux.id_feu,
    feux.annee,
    feux.date_alerte,
    feux.code_departement,
    feux.code_commune_declare,
    feux.surface_parcourue_ha,
    coalesce(rattachement.statut_rattachement, 'commune introuvable') as motif_rejet,
    feux.fichier_source

from {{ ref('stg_bdiff_incendies') }} as feux
left join {{ ref('int_feux_rattachement_communes') }} as rattachement
    on rattachement.code_commune_declare = feux.code_commune_declare
    and rattachement.date_alerte = feux.date_alerte
where feux.id_feu not in (select id_feu from {{ ref('int_feux_communes') }})
