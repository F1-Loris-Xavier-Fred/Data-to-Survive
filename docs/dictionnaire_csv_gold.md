# Dictionnaire CSV Gold
Dictionnaires des CSV filtrés et nettoyés de la couche `data/03_gold/` (`F1_Data`).

---

## CSV : circuits.csv

Script : `clean_circuits.ipynb`  
Data silver : `circuits.csv` | `traces_drapeaux_circuits.csv` | `countries.csv`  
Data gold : `circuits.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_circuit` | `INT` | `PK, AUTOINCREMENT` | Identifiant du circuit |
| `nom_circuit` | `VARCHAR(255)` | `NOT NULL` | Slug / nom normalisé du circuit (ex. `spa`) |
| `nom_officiel` | `VARCHAR(255)` | `NOT NULL` | Nom officiel du circuit |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 (`MC`, `GB`, `BE`, `IT`, `JP`) |
| `url_img_circuit` | `TEXT` | `NULL` | URL du visuel / tracé du circuit |

---

## CSV : pilotes.csv

Script : `clean_drivers.ipynb`  
Data silver : `drivers.csv` | `countries.csv` (+ optionnel `url_casques.csv`)  
Data gold : `pilotes.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_pilote` | `INT` | `PK, AUTOINCREMENT` | Identifiant du pilote |
| `nom_pilote` | `VARCHAR(255)` | `NOT NULL` | Nom de famille |
| `prenom_pilote` | `VARCHAR(255)` | `NOT NULL` | Prénom |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 via `countries.csv` (`alpha_2_code`) |
| `url_img_casque` | `TEXT` | `NULL` | URL du visuel casque |

---

## CSV : grand_prix.csv

Script : `clean_lap_times.ipynb`  
Data silver : `races.csv` | `circuits.csv`  
Data gold : `grand_prix.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `INT` | `PK, AUTOINCREMENT` | Identifiant du Grand Prix (`raceId`) |
| `id_saison` | `INT` | `NOT NULL, FK -> saisons.id_saison` | Saison (`year`, filtrée sur `1997–2026`) |
| `id_circuit` | `INT` | `NOT NULL, FK -> circuits.id_circuit` | Identifiant du circuit (`circuitId`, filtré sur les 5 circuits) |
| `nom_grand_prix` | `VARCHAR(255)` | `NOT NULL` | Nom du Grand Prix (`name`) |
| `date_grand_prix` | `DATE` | `NOT NULL` | Date du Grand Prix (`date`) |

---

## CSV : status.csv

Script : `clean_status.ipynb`  
Data silver : `status.csv`  
Data gold : `status.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_statu` | `INT` | `PK, AUTOINCREMENT` | Identifiant du statu (`statusId`) |
| `libelle_statu` | `VARCHAR(255)` | `NOT NULL` | Libellé du statu (`status`) |

---

## CSV : resultats_laps.csv

Script : `clean_lap_times.ipynb`  
Data silver : `lap_times.csv` | `races.csv` | `results.csv` | `f1db-races.csv`  
Data gold : `circuits.csv` | `status.csv` -> `resultats_laps.csv`  

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `INT` | `PK (1/3), NOT NULL, FK -> grand_prix.id_grand_prix` | Grand Prix (`raceId`) |
| `id_pilote` | `INT` | `PK (2/3), NOT NULL, FK -> pilotes.id_pilote` | Pilote (`driverId`) |
| `id_lap` | `INT` | `PK (3/3), NOT NULL` | Numéro de tour (`lap`) |
| `id_ecurie` | `INT` | `NOT NULL, FK -> ecuries.id_ecurie` | Écurie (`constructorId`) |
| `id_statu` | `INT` | `NOT NULL, FK -> status.id_statu` | Statu de fin de course (`statusId`) |
| `lap_time` | `TIME` | `NULL` | Temps du tour (`time` / `milliseconds`) |
| `lap_length` | `FLOAT` | `NULL` | Longueur du tour en km (`courseLength`) |