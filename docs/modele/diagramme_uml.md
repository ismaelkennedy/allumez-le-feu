# Modèle de données : diagramme de classes UML

Ce diagramme décrit le modèle **réellement construit** par le pipeline (dbt + DuckDB), tel que la carte et le
tableau de bord le lisent. Il remplace, pour la partie structure, le diagramme entité-relation de
`docs/docs_specification.md` (branche `docs/specifications`), qui décrivait le modèle cible avant la construction.

Notation : diagramme de classes UML (Mermaid, affiché directement par GitHub).
- Une classe = une entité métier ; ses attributs sont les colonnes utiles, avec leur type.
- Les multiplicités se lisent comme en UML : `1` exactement un, `0..1` zéro ou un, `0..*` zéro ou plusieurs, `1..*` au moins un.
- `«calculé»` : la donnée est produite par un calcul du pipeline, pas lue dans une source.
- `«à venir»` : entité de la spécification pas encore alimentée (source à obtenir).

## 1. Diagramme

```mermaid
classDiagram
    direction LR

    class Region {
        +String code_region
        +String nom_region
    }

    class Departement {
        +String code_departement
        +String nom_departement
    }

    class Commune {
        +String code_commune
        +String nom_commune
        +Float lat
        +Float lon
        +String intercommunalite
    }

    class Feu {
        +String id_feu
        +Integer numero
        +Integer annee
        +DateTime date_heure_alerte
        +Integer jour_semaine
        +Boolean est_weekend
        +Boolean est_ferie
        +Boolean est_vacances_scolaires
        +String code_commune_declare
        +String statut_rattachement
        +Float surface_parcourue_ha
        +Boolean depasse_1ha
        +String precision_surfaces
        +Float surface_foret_ha
        +Float surface_maquis_garrigues_ha
        +Float surface_autres_naturelles_ha
        +Float surface_agricole_ha
        +Float surface_autres_ha
        +String cause
        +Boolean deces_ou_batiments_touches
        +Integer nb_deces
        +Integer nb_batiments_detruits
        +Integer nb_batiments_partiellement_detruits
    }

    class JourDepartement {
        +Date date_jour
        +Integer jour_semaine
        +Boolean est_weekend
        +Boolean est_ferie
        +Boolean est_vacances_scolaires
        +String nom_vacances
        +Integer nb_departs
        +Integer nb_departs_1ha
        +Float ha_brules
        +Float temperature_max
        +Float humidite_min
    }

    class NiveauDanger {
        +Date date_niveau
        +Integer niveau_danger
        +String libelle_niveau_danger
    }

    class StationMeteo {
        +String code_station
        +String nom_station
        +Float lat
        +Float lon
    }

    class MesureMeteo {
        +Date date_mesure
        +Float temperature_max
        +Integer humidite_min
        +Float vent_max_ms
        +Integer direction_vent_max
    }

    class Secours {
        +String id_secours
        +String categorie
        +String type
        +String nom
        +Float lat
        +Float lon
        +Boolean est_point_eau_massif
    }

    class AccesSecours {
        <<calculé>>
        +Float minutes_trajet
        +Float km_route
        +Float km_point_eau
        +Float km_point_eau_massif
    }

    class ContourFeu {
        <<calculé>>
        +Float ha_bdiff
        +Float ha_satellite
        +Integer taches_comparables
        +Boolean fiable
        +Float ha_effis
        +DateTime date_effis
        +Geometry contour
    }

    class ControleSDIS {
        <<calculé>>
        +Integer annee
        +Integer nb_feux_vegetation_sdis
        +Integer nb_feux_bdiff
        +Float part_bdiff_sur_sdis
    }

    class FeuRejete {
        +String id_feu
        +String motif_rejet
    }

    class Intervention {
        <<à venir>>
        +DateTime heure_alerte
        +DateTime heure_arrivee
        +Integer nb_engins
    }

    class DispositifSDIS {
        <<à venir>>
        +Integer niveau_danger
        +String moyens_prevus
    }

    Region "1" -- "1..*" Departement : regroupe
    Departement "1" -- "1..*" Commune : regroupe
    Commune "1" -- "0..*" Feu : lieu du feu (commune actuelle)
    Departement "1" -- "1..*" JourDepartement : un par jour
    JourDepartement "1" -- "0..*" Feu : jour de l'alerte
    JourDepartement "1" -- "0..1" NiveauDanger : danger du jour
    Departement "1" -- "0..*" StationMeteo : héberge
    Departement "1" -- "0..*" ControleSDIS : un par année
    StationMeteo "1" -- "0..*" MesureMeteo : mesure
    JourDepartement "1" o-- "0..*" MesureMeteo : moyenne des stations
    Commune "1" -- "0..1" AccesSecours : depuis le centre
    AccesSecours "0..*" --> "1" Secours : caserne et point d'eau les plus proches
    Feu "1" *-- "0..2" ContourFeu : Sentinel-2, EFFIS
    Feu "1" -- "0..1" Intervention : donne lieu à
    NiveauDanger "0..*" --> "1" DispositifSDIS : dispositif prévu
```

## 2. Lecture du diagramme

**Le feu est au centre.** Un feu de la BDIFF a lieu dans **une** commune et part **un** jour donné, dans un département.
Il est identifié par `id_feu` = année-département-numéro, car le numéro BDIFF n'est unique que par année et département.

**Commune actuelle.** La BDIFF donne le code de la commune au moment du feu (`code_commune_declare`). Le pipeline le
rattache à la commune **actuelle** du COG en suivant les fusions (`statut_rattachement`), pour comparer les communes
d'une année à l'autre. Un feu qu'on ne peut pas rattacher va dans `FeuRejete` avec son motif : aucun feu n'est perdu.

**Position.** La BDIFF ne donne pas de coordonnées : un feu est placé au centre (`lat`, `lon`) de sa commune.
C'est pourquoi l'accès aux secours (`AccesSecours`) est calculé par commune et non par feu.

**Jour × département.** `JourDepartement` existe pour **chaque** jour et **chaque** département, même sans feu
(`nb_departs = 0`). Sans les jours sans feu, le nombre moyen de départs par jour à chaque niveau de danger serait faux.
Le niveau de danger (`NiveauDanger`) et la météo (moyenne des `MesureMeteo` des stations du département) s'y rattachent.

**Couverture des sources** (multiplicités `0..1` et `0..*`) :
- `NiveauDanger` : seulement depuis juin 2024, en saison (juin à septembre), en métropole ;
- `MesureMeteo` et `AccesSecours` : seulement en Nouvelle-Aquitaine ;
- `ContourFeu` : seulement pour les feux de 1 ha ou plus de Nouvelle-Aquitaine, quand une image satellite l'a permis.

## 3. Correspondance avec les tables

| Classe UML | Table(s) dans `data/warehouse/feux.duckdb` | Couche |
|---|---|---|
| Feu | `marts.fct_feux` (calendrier repris de `intermediate.int_calendrier_jours`) | gold |
| JourDepartement | `marts.fct_jours_departement` (calendrier repris de `intermediate.int_calendrier_jours`) | gold |
| Secours | `marts.dim_secours` | gold |
| NiveauDanger | `staging.stg_meteo_des_forets` (attributs repris dans `fct_feux` et `fct_jours_departement`) | silver |
| Commune | `staging.stg_cog_communes` + `staging.stg_geo_communes` (attributs repris dans `fct_feux`) | silver |
| Departement, Region | `staging.stg_cog_departements`, `staging.stg_cog_regions` | silver |
| StationMeteo, MesureMeteo | `staging.stg_meteo_quotidienne` ; moyennes dans `intermediate.int_meteo_departement_jour` ; vent par station dans `marts.fct_vent_stations` (gold, pour la carte) | silver |
| AccesSecours | `staging.stg_temps_trajet` (par commune) + `intermediate.int_feux_distance_point_eau` (par feu, depuis `intermediate.int_feux_position` ; points d'eau OSM et `staging.stg_pei_sdis`, ceux des SDIS 16, 24, 64 et 86) | silver |
| ControleSDIS | `marts.fct_controle_sdis_bdiff` (interventions des SIS 2016-2024 comparées à la BDIFF) | gold |
| FeuRejete | `intermediate.int_feux_rejets` | silver |
| ContourFeu | `staging.stg_contours_feux` (centre de la surface brûlée, qui sert de position du feu) ; les fichiers GeoJSON `data/raw/sentinel/` et `data/raw/effis/` restent lus directement par la carte pour le tracé | silver |
| Intervention, DispositifSDIS | à venir : interventions une par une à demander au SDIS 33 (le jeu national ne donne qu'un total par année, voir ControleSDIS), dispositif à saisir dans `seeds/` | — |

Dans les tables de faits, les attributs des classes liées (commune, département, région, niveau de danger, accès aux
secours) sont **recopiés** dans chaque ligne (dénormalisation) : l'app lit une seule table sans jointure.

## 4. Écarts avec le modèle de la spécification

| Spécification (22/11) | Modèle construit | Raison |
|---|---|---|
| MASSIF (BD Forêt V2, part de pin maritime) | Pas encore construit ; les communes sont regroupées par intercommunalité. Prévu : massifs ARDFCI (accès PIGMA demandé) ou, à défaut, communes boisées à 50 % ou plus (taux de boisement IGN) | Les photos de la BD Forêt V2 datent de 2009 en Gironde |
| CASERNE et POINT_EAU séparés | Une classe `Secours` avec `categorie` | Même source (OSM), mêmes attributs |
| Caserne et point d'eau les plus proches portés par le feu | Caserne portée par la commune ; point d'eau porté par le feu, depuis sa position | Le temps de trajet est calculé une fois par commune (OSRM) ; le feu est placé au centre de son contour quand on l'a, sinon de sa commune |
| JOUR (calendrier national) | `JourDepartement` (un département × un jour) | Le niveau de danger et la météo sont départementaux |
| METEO par station, rattachée à la commune | Moyenne d'un panel fixe de stations par département et par jour | Même grain que le niveau de danger |
| INDICE_FWI (Copernicus) | Pas encore construit : IFM 2016-2025 en cours de téléchargement (`extract_ifm.py`), prévu en attribut `ifm` de Feu et de JourDepartement | Téléchargement long (file d'attente Copernicus) |
| PROJECTION (Copernicus) | Pas construit | Hors du périmètre des KPI retenus |
| INTERVENTION, DISPOSITIF_SDIS | `«à venir»` | Données SDIS à obtenir, dispositif à saisir |
