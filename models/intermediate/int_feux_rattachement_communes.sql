-- Rattachement du code commune déclaré dans la BDIFF (code valable à la date du feu)
-- à la commune actuelle du COG.
-- Grain : un couple (code commune déclaré, date du feu).
--
-- Pourquoi : une commune qui a fusionné depuis le feu a disparu du COG actuel (ex. Marcillac,
-- fusionnée dans Val-de-Livenne en 2019). Sans ce rattachement, ses feux n'auraient pas de
-- commune dans la dimension territoire.
--
-- Méthode : on suit les événements du COG (stg_cog_mouvements) POSTÉRIEURS à la date du feu,
-- d'une commune de plein exercice vers une autre, jusqu'à tomber sur une commune actuelle.
-- Si le chemin mène à plusieurs communes actuelles (commune scindée), on ne choisit pas au hasard :
-- le rattachement est marqué ambigu et le feu part dans int_feux_rejets.
--
-- Défaut de qualité constaté : environ une centaine de feux sont déclarés APRÈS la fusion avec
-- l'ancien code (souvent celui de la commune déléguée). Pour eux, on part de la date de
-- disparition du code et non de la date du feu ; le statut « code périmé à la date du feu »
-- les signale.

with recursive

fin_des_codes as (

    -- Date de disparition d'un code (vide s'il existe encore).
    select
        code_commune,
        case when bool_or(est_en_cours) then null else max(date_fin) end as date_disparition
    from {{ ref('stg_cog_communes_historique') }}
    group by code_commune

),

paires as (

    select distinct
        feux.code_commune_declare,
        feux.date_alerte,
        fin_des_codes.date_disparition is not null
            and feux.date_alerte >= fin_des_codes.date_disparition as code_perime,
        -- Point de départ du chemin : la date du feu, ou la veille de la disparition du code
        -- si le code n'existait déjà plus.
        case
            when feux.date_alerte >= fin_des_codes.date_disparition
                then cast(fin_des_codes.date_disparition - interval 1 day as date)
            else feux.date_alerte
        end as date_depart
    from {{ ref('stg_bdiff_incendies') }} as feux
    left join fin_des_codes
        on fin_des_codes.code_commune = feux.code_commune_declare

),

communes_actuelles as (

    select code_commune from {{ ref('stg_cog_communes') }}

),

liens as (

    select code_commune_avant, code_commune_apres, date_effet
    from {{ ref('stg_cog_mouvements') }}
    where type_commune_avant = 'COM'
        and type_commune_apres = 'COM'
        and code_commune_avant <> code_commune_apres

),

chemins as (

    -- Point de départ : le code déclaré, à la date du feu.
    select
        code_commune_declare,
        date_alerte,
        code_commune_declare as code_commune,
        date_depart          as date_courante,
        0                    as nb_etapes
    from paires

    union all

    -- Étape suivante : un événement postérieur fait passer le code vers une autre commune.
    -- On s'arrête dès que le code est une commune actuelle.
    select
        chemins.code_commune_declare,
        chemins.date_alerte,
        liens.code_commune_apres,
        liens.date_effet,
        chemins.nb_etapes + 1
    from chemins
    join liens
        on liens.code_commune_avant = chemins.code_commune
        and liens.date_effet > chemins.date_courante
    where chemins.code_commune not in (select code_commune from communes_actuelles)
        and chemins.nb_etapes < 10  -- garde-fou

),

arrivees as (

    select
        code_commune_declare,
        date_alerte,
        count(distinct code_commune) as nb_communes_possibles,
        min(code_commune)            as code_commune,
        max(nb_etapes)               as nb_etapes
    from chemins
    where code_commune in (select code_commune from communes_actuelles)
    group by code_commune_declare, date_alerte

)

select
    paires.code_commune_declare,
    paires.date_alerte,
    case when arrivees.nb_communes_possibles = 1 then arrivees.code_commune end as code_commune,
    arrivees.nb_etapes,
    paires.code_perime,
    case
        when arrivees.nb_communes_possibles is null then 'commune introuvable'
        when arrivees.nb_communes_possibles > 1      then 'commune scindée : rattachement ambigu'
        when arrivees.nb_etapes = 0                  then 'code actuel'
        when paires.code_perime                      then 'code périmé à la date du feu, rattaché'
        else 'rattaché via les mouvements du COG'
    end as statut_rattachement

from paires
left join arrivees
    on arrivees.code_commune_declare = paires.code_commune_declare
    and arrivees.date_alerte = paires.date_alerte
