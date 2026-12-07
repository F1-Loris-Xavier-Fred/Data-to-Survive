# Fusion, nettoyage et utilisation des données (`02_silver` → `03_gold` → Streamlit)

Ce document synthétise :
1. Les transformations et fusions effectuées par les scripts de nettoyage entre `data/02_silver/` et `data/03_gold/`, ainsi que le schéma et le typage de chaque CSV Gold.
2. L'utilisation réelle de ces CSV dans l'application Streamlit (`app.py` et `onglets/`).

---

## 1. Correspondances `02_silver/` → `03_gold/` et typage des colonnes

> Aucune colonne de type `bool` n'est présente dans `data/03_gold/` (les deux booléens de `02_silver/f1db-races.csv` ne sont pas conservés).

### 1.1 `countries.csv` → `pays.csv` (249 lignes)

- **Script** : `scripts/clean_country.ipynb`
- **Source Silver** : `data/02_silver/countries.csv`
- **Cible Gold** : `data/03_gold/pays.csv`
- **Modifications** :
  - Sélection de `alpha_2_code` et `en_short_name`.
  - Gestion des faux nuls sans exclure `"NA"` (Namibie).
  - Renommage `alpha_2_code -> id_pays` et `en_short_name -> nom_pays`.
  - Suppression des lignes sans `nom_pays`, nettoyage par `rstrip()`, tri croissant sur `id_pays` et dédoublonnage.

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_pays` | `text` (code ISO-2) | `VARCHAR(2)` (PK) | Non |
| `nom_pays` | `text` | `VARCHAR(255)` | Non |

---

### 1.2 `circuits.csv` + `races.csv` + `f1db-races.csv` (+ `03_gold/pays.csv`) → `circuits.csv` (78 lignes)

- **Script** : `scripts/clean_circuits.ipynb`
- **Sources Silver** : `data/02_silver/circuits.csv`, `data/02_silver/races.csv`, `data/02_silver/f1db-races.csv` (+ dépendance `data/03_gold/pays.csv`)
- **Cible Gold** : `data/03_gold/circuits.csv`
- **Modifications** :
  - Sélection de `circuitId`, `circuitRef`, `name`, `country` dans `02_silver/circuits.csv`.
  - Jointure interne `02_silver/races.csv` + `02_silver/f1db-races.csv` sur `(year, round)` pour mapper `id_circuit_ergast` vers le slug F1DB le plus fréquent (`ref_circuit`), en remplaçant l'ancien `circuitRef`.
  - Renommage `circuitId -> id_circuit`, `name -> nom_circuit`.
  - Conversion de `country` en `id_pays` via `03_gold/pays.csv` avec 6 alias manuels (`UK`, `USA`, `United States`, `UAE`, `Korea`, `Russia`).

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_circuit` | `int` | `INT` (PK) | Non |
| `ref_circuit` | `text` (slug) | `VARCHAR(255)` (UNIQUE) | Non |
| `nom_circuit` | `text` | `VARCHAR(255)` | Non |
| `id_pays` | `text` (code ISO-2) | `VARCHAR(2)` (FK → `PAYS`) | Non |

---

### 1.3 `constructors.csv` + `countries.csv` → `ecuries.csv` (214 lignes)

- **Script** : `scripts/clean_constructors.ipynb` *(Note : `scripts/clean_constructors copy.ipynb` est une ancienne variante qui filtrait la période 1997–2026 via `f1db-constructors-chronology.csv`, absent de `02_silver/`.)*
- **Sources Silver** : `data/02_silver/constructors.csv`, `data/02_silver/countries.csv`
- **Cible Gold** : `data/03_gold/ecuries.csv`
- **Modifications** :
  - Sélection de `constructorId`, `constructorRef`, `name`, `nationality` dans `02_silver/constructors.csv`.
  - Normalisation de `constructorRef` (suppression de `_`, `-` et espaces) et dédoublonnage.
  - Nettoyage de `02_silver/countries.csv` (`nationality` : 1er terme avant `,`, `é -> e`, `rstrip()`) puis jointure à gauche sur `nationality` pour récupérer `alpha_2_code -> id_pays` (en préservant `"NA"`).
  - Correction manuelle de 4 nationalités (`East German -> DE`, `American -> US`, `New Zealander -> NZ`, `Rhodesian -> ZW`).
  - Renommage `constructorId -> id_ecurie`, `constructorRef -> ref_ecurie`, `name -> nom_ecurie`, tri par `id_ecurie`, suppression de `nationality` et dédoublonnage.

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_ecurie` | `int` | `INT` (PK) | Non |
| `ref_ecurie` | `text` | `VARCHAR(255)` (UNIQUE) | Non |
| `nom_ecurie` | `text` | `VARCHAR(255)` | Non |
| `id_pays` | `text` (code ISO-2) | `VARCHAR(2)` (FK → `PAYS`) | Non |

---

### 1.4 `drivers.csv` + `countries.csv` → `pilotes.csv` (879 lignes)

- **Script** : `scripts/clean_drivers.ipynb`
- **Sources Silver** : `data/02_silver/drivers.csv`, `data/02_silver/countries.csv`
- **Cible Gold** : `data/03_gold/pilotes.csv`
- **Modifications** :
  - Sélection de `driverId`, `surname`, `forename`, `nationality` ; filtrage des `nationality` non nulles ; découpage au 1er `-` et `rstrip()`.
  - Jointure à gauche avec `02_silver/countries.csv` nettoyé (1er terme avant `,`, `é -> e`, `rstrip()`), puis 6 corrections manuelles (`East German -> DE`, `American -> US`, `Argentinian -> AR`, `Liechtensteiner -> LI`, `New Zealander -> NZ`, `Rhodesian -> ZW`).
  - Renommage `driverId -> id_pilote`, `surname -> nom_pilote`, `forename -> prenom_pilote`, `alpha_2_code -> id_pays`, tri sur `id_pilote` et dédoublonnage.
  - La colonne `nationality` reste conservée dans le CSV final (en phase avec `sql/snowflake_init.sql`, bien qu'absente de `docs/dictionnaire_csv_gold.md`).

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_pilote` | `int` | `INT` (PK) | Non |
| `prenom_pilote` | `text` | `VARCHAR(255)` | Non |
| `nom_pilote` | `text` | `VARCHAR(255)` | Non |
| `nationality` | `text` | `VARCHAR(255)` | Non |
| `id_pays` | `text` (code ISO-2) | `VARCHAR(2)` (FK → `PAYS`) | Non |

---

### 1.5 `status.csv` → `status.csv` (141 lignes)

- **Script** : `scripts/clean_status.ipynb`
- **Source Silver** : `data/02_silver/status.csv`
- **Cible Gold** : `data/03_gold/status.csv`
- **Modifications** :
  - Sélection de `statusId` et `status`.
  - Renommage `statusId -> id_statu` et `status -> libelle_statu`.
  - Nettoyage de `libelle_statu` (`strip()`), suppression des valeurs nulles/vides et doublons, tri croissant et cast de `id_statu` en `int`.

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_statu` | `int` | `INT` (PK) | Non |
| `libelle_statu` | `text` | `VARCHAR(255)` | Non |

---

### 1.6 `lap_times.csv` + `races.csv` + `f1db-races.csv` + `results.csv` → `resultats_laps.csv` (640 262 lignes) & `grand_prix.csv` (589 lignes)

- **Script** : `scripts/clean_lap_times.ipynb`
- **Sources Silver** : `data/02_silver/lap_times.csv`, `data/02_silver/races.csv`, `data/02_silver/f1db-races.csv`, `data/02_silver/results.csv`
- **Cibles Gold** : `data/03_gold/resultats_laps.csv` et `data/03_gold/grand_prix.csv`
- **Modifications** :
  - Audit des formats et faux nuls sur `02_silver/lap_times.csv` (`raceId`, `driverId`, `lap`, `time`, `milliseconds`), renommage `raceId -> id_grand_prix`, `driverId -> id_pilote`, `lap -> id_lap`, `time -> lap_time`.
  - Jointure à gauche avec `02_silver/races.csv` sur `raceId` pour récupérer `year`, `round`, `circuitId -> id_circuit`, `date`, `name -> nom_grand_prix`.
  - Jointure à gauche avec `02_silver/f1db-races.csv` sur `(year, round)` pour remplacer `id_grand_prix` par l'`id` historique F1DB (`Int64`, en conservant `id_ergast`) et récupérer `courseLength -> lap_length`.
  - Jointure à gauche avec `02_silver/results.csv` sur `(id_ergast, id_pilote)` pour récupérer `constructorId -> id_ecurie` et `statusId -> id_statu`, et renommage `year -> id_saison`, `date -> date_grand_prix`.
  - *(Remarque : le notebook mentionne en Markdown le périmètre 1997–2026 et les statuts `1` / `11..19`, mais ne filtre pas ces lignes à l'export : `grand_prix.csv` commence en `1996` et `resultats_laps.csv` conserve tous les statuts ; le filtrage est appliqué dynamiquement dans `app.py`.)*
  - Export de `resultats_laps.csv` (trié par `id_grand_prix`, `id_pilote`, `id_lap`) et de `grand_prix.csv` (dédupliqué et trié par `date_grand_prix`).

#### `grand_prix.csv`

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `int` | `INT` (PK) | Non |
| `id_saison` | `int` (année, ex. `1996`) | `INT` (FK → `SAISONS`) | Non |
| `id_circuit` | `int` | `INT` (FK → `CIRCUITS`) | Non |
| `nom_grand_prix` | `text` | `VARCHAR(255)` | Non |
| `date_grand_prix` | `date` (`YYYY-MM-DD`) | `DATE` | Non |

#### `resultats_laps.csv`

| Colonne Gold | Type logique | Type SQL (`sql/snowflake_init.sql`) | Nullable |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `int` | `INT` (PK 1/3, FK → `GRAND_PRIX`) | Non |
| `id_pilote` | `int` | `INT` (PK 2/3, FK → `PILOTES`) | Non |
| `id_lap` | `int` | `INT` (PK 3/3) | Non |
| `id_ecurie` | `int` | `INT` (FK → `ECURIES`) | Non |
| `id_statu` | `int` | `INT` (FK → `STATUS`) | Non |
| `lap_time` | `time` (`M:SS.fff`, préfixé `00:` dans `scripts/load_snowflake.py`) | `TIME` | Oui (en SQL, 0 vide observé) |
| `lap_length` | `float` (km) | `FLOAT` | Oui (en SQL, 0 vide observé) |

---

### 1.7 Fichiers Gold sans script de nettoyage et Silver non utilisés

- **`data/03_gold/reglementations.csv`** (5 lignes) — référentiel statique sans script Silver :
  - `id_reglementation` : `int` (`INT`, PK, Non nul)
  - `nom_ere` : `text` (`VARCHAR(255)`, Non nul)
  - `caracteristiques` : `text` (`VARCHAR(255)`, Non nul)
  - `annee_deb_regle` : `int` (`INT`, Non nul)
  - `annee_fin_regle` : `int` (`INT`, Nullable en SQL)
- **`data/03_gold/saisons.csv`** (76 lignes) — référentiel statique sans script Silver :
  - `id_saison` : `int` (`INT`, PK, Non nul — numéroté `1` à `76`, alors que `grand_prix.csv` stocke l'année dans `id_saison`)
  - `id_reglementation` : `int` (`INT`, FK → `REGLEMENTATIONS`, Nullable — 47 lignes vides sur 76)
- **`data/02_silver/f1db-races-fastest-laps.csv`** : présent en Silver mais utilisé par aucun script dans `scripts/`.

---

## 2. Utilisation des CSV dans les fichiers Python pour Streamlit

**Non**, tous les CSV ne sont pas utilisés par l'application Streamlit, et celle-ci ne lit quasiment plus les CSV locaux directement depuis son passage à Snowflake.

### 2.1 Fonctionnement actuel (`app.py` et `onglets/`)

- Dans `app.py`, la fonction active `charger_donnees_gold()` lit **6 tables depuis Snowflake (`DTOS.GOLD.*`)** : `CIRCUITS`, `GRAND_PRIX`, `STATUS`, `RESULTATS_LAPS`, `ECURIES` et `PILOTES` (en plus de `DTOS.GOLD.USERS` dans `onglets/auth.py`).
- L'ancienne fonction `charger_donnees_gold_csv()` est encore présente dans `app.py` (marquée obsolète) mais **n'est plus appelée**.
- Le **seul CSV local encore lu directement** dans le code Streamlit est `data/03_gold/pilotes.csv` dans `onglets/ecuries.py`, uniquement en repli si `df_pilotes` est vide dans `contexte`.
- Aucun fichier de `data/01_bronze/` ou `data/02_silver/` n'est utilisé par les fichiers Python de Streamlit.

### 2.2 Récapitulatif des 9 CSV de `data/03_gold/`

| CSV dans `data/03_gold/` | Utilisé dans Streamlit ? | Détails |
| :--- | :--- | :--- |
| `circuits.csv` | **Oui** (via Snowflake `CIRCUITS`) | Filtres (`app.py`), `onglets/circuits.py`, `onglets/graph.py` |
| `grand_prix.csv` | **Oui** (via Snowflake `GRAND_PRIX`) | Filtres (`app.py`), `onglets/circuits.py`, `onglets/graph.py` |
| `status.csv` | **Oui** (via Snowflake `STATUS`) | Filtrage des tours validés dans `app.py` |
| `resultats_laps.csv` | **Oui** (via Snowflake `RESULTATS_LAPS`) | `accueil.py`, `entonnoir.py`, `graph.py`, `circuits.py`, `ecuries.py` |
| `ecuries.csv` | **Oui** (via Snowflake `ECURIES`) | `onglets/ecuries.py` |
| `pilotes.csv` | **Oui** (via Snowflake `PILOTES` + repli CSV) | `onglets/ecuries.py` |
| `pays.csv` | **Non** | Jamais chargé dans `app.py` ni `onglets/` (chargé uniquement dans Snowflake via `scripts/load_snowflake.py`) |
| `reglementations.csv` | **Non** | Les ères sont codées en dur dans `ERES` (`app.py`) et `_ere_reglementaire()` (`onglets/graph.py`) |
| `saisons.csv` | **Non** | Jamais chargé dans `app.py` ni `onglets/` |
