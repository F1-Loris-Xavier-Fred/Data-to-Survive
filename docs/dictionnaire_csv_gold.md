# Dictionnaire CSV Gold
Dictionnaires des CSV filtrés et nettoyés de la couche `data/03_gold/` (`F1_Data`) générés par les notebooks `scripts/clean_*.ipynb`.

---

## CSV : countries.csv

Script : `clean_country.ipynb`  
Data silver : `countries.csv`  
Data gold : `pays.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 (`pays_code` via `traces_drapeaux_circuits.csv`) |
| `nom_pays` | `VARCHAR(255)` | `NOT NULL` | Nom du pays en anglais |

---

## CSV : circuits.csv (export intermédiaire `circuits_test.csv`)

Script : `clean_circuits.ipynb`  
Data silver : `circuits.csv` | `traces_drapeaux_circuits.csv`  
Data gold : `circuits_test.csv` -> `circuits.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_circuit` | `INT` | `PK, UNIQUE, NOT NULL` | Identifiant du circuit (`circuitId`) |
| `ref_circuit` | `VARCHAR(255)` | `UNIQUE, NOT NULL` | Slug / nom normalisé du circuit (`circuitRef`, ex. `spa`, `monza`) |
| `nom_circuit` | `VARCHAR(255)` | `NOT NULL` | Nom officiel du circuit (`name`) |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 (`pays_code` via `traces_drapeaux_circuits.csv`) |

---

## CSV : ecuries.csv

Script : `clean_constructors.ipynb` (version 1 : chronologie / version 2 : référentiel complet + pays)  
Data silver : `constructors.csv` | `f1db-constructors-chronology.csv` | `countries.csv`  
Data gold : `ecuries.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_ecurie` | `INT` | `PK, UNIQUE, NOT NULL` | Identifiant de l'écurie (`constructorId`) |
| `ref_ecurie` | `VARCHAR(255)` | `NOT NULL` | Clé normalisée du constructeur (`constructorRef` sans `_`, `-` ni espaces) |
| `nom_ecurie` | `VARCHAR(255)` | `NOT NULL` | Nom officiel de l'écurie (`name`) |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 via `countries.csv` (`alpha_2_code`) |

---

## CSV : pilotes.csv

Script : `clean_drivers.ipynb`  
Data silver : `drivers.csv` | `countries.csv`  
Data gold : `pilotes.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_pilote` | `INT` | `PK, UNIQUE, NOT NULL` | Identifiant du pilote (`driverId`) |
| `nom_pilote` | `VARCHAR(255)` | `NOT NULL` | Nom de famille (`surname`) |
| `prenom_pilote` | `VARCHAR(255)` | `NOT NULL` | Prénom (`forename`) |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 via `countries.csv` (`alpha_2_code`) |

---

## CSV : grand_prix.csv

Script : `clean_lap_times.ipynb`  
Data silver : `lap_times.csv` | `races.csv` | `f1db-races.csv` | `results.csv`  
Data gold : `grand_prix.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `INT` | `PK, UNIQUE, NOT NULL` | Identifiant historique du Grand Prix (`id` issu de `f1db-races.csv`, joint sur `year` + `round`) |
| `id_saison` | `INT` | `NOT NULL, FK -> saisons.id_saison` | Saison (`year`) |
| `id_circuit` | `INT` | `NOT NULL, FK -> circuits.id_circuit` | Identifiant du circuit (`circuitId` issu de `races.csv`) |
| `nom_grand_prix` | `VARCHAR(255)` | `NOT NULL` | Nom du Grand Prix (`name`) |
| `date_grand_prix` | `DATE` | `NOT NULL` | Date du Grand Prix (`date`) |

---

## CSV : status.csv

Script : `clean_status.ipynb`  
Data silver : `status.csv`  
Data gold : `status.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_statu` | `INT` | `PK, UNIQUE, NOT NULL` | Identifiant du statu (`statusId`) |
| `libelle_statu` | `VARCHAR(255)` | `NOT NULL` | Libellé du statu (`status`) |

---

## CSV : resultats_laps.csv

Script : `clean_lap_times.ipynb`  
Data silver : `lap_times.csv` | `races.csv` | `f1db-races.csv` | `results.csv`  
Data gold : `resultats_laps.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `INT` | `PK (1/3), NOT NULL, FK -> grand_prix.id_grand_prix` | Grand Prix (`id` issu de `f1db-races.csv`) |
| `id_pilote` | `INT` | `PK (2/3), NOT NULL, FK -> pilotes.id_pilote` | Pilote (`driverId`) |
| `id_lap` | `INT` | `PK (3/3), NOT NULL` | Numéro de tour (`lap`) |
| `id_ecurie` | `INT` | `NOT NULL, FK -> ecuries.id_ecurie` | Écurie (`constructorId` via `results.csv`) |
| `id_statu` | `INT` | `NOT NULL, FK -> status.id_statu` | Statu de fin de course (`statusId`, filtré sur `1` et `11..19`) |
| `lap_time` | `TIME` | `NULL` | Temps du tour (`time`) |
| `lap_length` | `FLOAT` | `NULL` | Longueur du tour en km (`courseLength` via `f1db-races.csv`) |