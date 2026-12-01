# Dictionnaire des données — Data to Survive

Modèle relationnel cible (**`F1_Data`**) pour le projet **Data to Survive (1997–2026)**, alimenté depuis la couche **`data/03_gold/`**, filtré sur 5 circuits (**Monza, Monaco, Spa-Francorchamps, Silverstone, Suzuka**) et centré sur l'**Axe 1 : Vitesse & Chronos**.

---

## 1. Tables de dimension

### `pays` (`data/03_gold/pays.csv`)
Référentiel des pays associés aux circuits, écuries et pilotes (résolution via `02_silver/countries.csv` — `alpha_2_code` ISO 3166-1).

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_pays` | `VARCHAR(2)` | `PK, NOT NULL` | Code pays ISO 3166-1 alpha-2 (ex. `FR`, `GB`, `IT`, `BE`, `MC`, `JP`) |
| `nom_pays` | `VARCHAR(255)` | `NOT NULL` | Nom du pays ou nationalité |
| `url_drapeau` | `TEXT` | `NULL` | URL du visuel drapeau |

### `circuits` (`data/03_gold/circuits.csv` / `circuits_test.csv`)
Les 5 circuits retenus pour l'étude (et référentiel global des tracés).

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_circuit` | `INT` | `PK, AUTOINCREMENT` | Identifiant du circuit (`circuitId`) |
| `nom_circuit` | `VARCHAR(255)` | `NOT NULL` | Slug / nom normalisé du circuit (`circuitRef`, ex. `spa`) |
| `nom_officiel` | `VARCHAR(255)` | `NOT NULL` | Nom officiel du circuit (`name`) |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 (`pays_code` via `traces_drapeaux_circuits.csv`) |
| `url_img_circuit` | `TEXT` | `NULL` | URL du visuel / tracé du circuit |

### `ecuries` (`data/03_gold/ecuries.csv`)
Constructeurs engagés sur les courses filtrées (généré par `clean_constructors.ipynb`).

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_ecurie` | `INT` | `PK, AUTOINCREMENT` | Identifiant de l'écurie (`constructorId`) |
| `ref_ecurie` | `VARCHAR(255)` | `NOT NULL` | Clé normalisée du constructeur (`constructorRef`) |
| `nom_ecurie` | `VARCHAR(255)` | `NOT NULL` | Nom de l'écurie (`name`) |
| `id_pays` | `VARCHAR(2)` | `NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 (via nationalité et `countries.csv`) |
| `code_couleur` | `VARCHAR(10)` | `NULL` | Code couleur hexadécimal ou identifiant couleur de l'écurie |
| `url_logo` | `TEXT` | `NULL` | URL du logo de l'écurie |

### `pilotes` (`data/03_gold/pilotes.csv`)
Pilotes ayant pris le départ des Grands Prix filtrés (généré par `clean_drivers.ipynb`).

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_pilote` | `INT` | `PK, AUTOINCREMENT` | Identifiant du pilote (`driverId`) |
| `nom_pilote` | `VARCHAR(255)` | `NOT NULL` | Nom de famille (`surname`) |
| `prenom_pilote` | `VARCHAR(255)` | `NOT NULL` | Prénom (`forename`) |
| `id_pays` | `VARCHAR(2)` | `NOT NULL, FK -> pays.id_pays` | Code pays ISO 3166-1 alpha-2 (via nationalité et `countries.csv`) |
| `url_img_casque` | `TEXT` | `NULL` | URL du visuel casque (optionnel) |

### `reglementations` (`data/03_gold/reglementations.csv`)
Découpage des ères réglementaires de la F1.

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_reglementation` | `INT` | `PK, AUTOINCREMENT` | Identifiant unique de la réglementation |
| `nom_ere` | `VARCHAR(255)` | `NOT NULL` | Nom de l'ère réglementaire |
| `caracteristiques` | `VARCHAR(255)` | `NOT NULL` | Caractéristiques techniques de la réglementation |
| `annee_deb_regle` | `INT` | `NOT NULL` | Année de début de la réglementation |
| `annee_fin_regle` | `INT` | `NULL` | Année de fin de la réglementation |

### `saisons` (`data/03_gold/saisons.csv`)
Saisons rattachées à une réglementation.

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_saison` | `INT` | `PK, NOT NULL` | Saison (`year`, 1997–2026) |
| `id_reglementation` | `INT` | `NOT NULL, FK -> reglementations.id_reglementation` | Réglementation associée |

### `grand_prix` (`data/03_gold/grand_prix.csv`)
Éditions des Grands Prix disputés (généré par `clean_lap_times.ipynb`).

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `INT` | `PK, AUTOINCREMENT` | Identifiant historique du Grand Prix (`id` issu de `f1db-races.csv`) |
| `id_saison` | `INT` | `NOT NULL, FK -> saisons.id_saison` | Saison associée (`year`) |
| `id_circuit` | `INT` | `NOT NULL, FK -> circuits.id_circuit` | Circuit associé (`circuitId` issu de `races.csv`) |
| `nom_grand_prix` | `VARCHAR(255)` | `NOT NULL` | Nom du Grand Prix (`name`) |
| `date_grand_prix` | `DATE` | `NOT NULL` | Date du Grand Prix (`date`) |

### `status` (`data/03_gold/status.csv`)
Statuts d'arrivée ou d'abandon en course (généré par `clean_status.ipynb`).

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_statu` | `INT` | `PK, AUTOINCREMENT` | Identifiant du statu (`statusId`) |
| `libelle_statu` | `VARCHAR(255)` | `NOT NULL` | Libellé du statu (`status`) |

### `users` (`data/03_gold/users.csv`)
Comptes et rôles applicatifs.

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_user` | `INT` | `PK, AUTOINCREMENT` | Identifiant utilisateur |
| `nom_user` | `VARCHAR(255)` | `NOT NULL` | Nom d'utilisateur |
| `mdp_user` | `VARCHAR(255)` | `NOT NULL` | Mot de passe (hashé de préférence) |
| `role` | `VARCHAR(255)` | `NOT NULL` | Rôle utilisateur |

---

## 2. Table de faits

### `resultats_laps` (`data/03_gold/resultats_laps.csv`)
Performances tour par tour par Grand Prix et par pilote (généré par `clean_lap_times.ipynb`, filtré sur les courses terminées avec `id_statu` égal à `1` ou compris entre `11` et `19`). Clé primaire composite : `(id_grand_prix, id_pilote, id_lap)`.

| Colonne | Type | Contraintes | Source / Description |
| :--- | :--- | :--- | :--- |
| `id_grand_prix` | `INT` | `PK (1/3), NOT NULL, FK -> grand_prix.id_grand_prix` | Grand Prix (`id` issu de `f1db-races.csv`) |
| `id_pilote` | `INT` | `PK (2/3), NOT NULL, FK -> pilotes.id_pilote` | Pilote (`driverId`) |
| `id_lap` | `INT` | `PK (3/3), NOT NULL` | Numéro de tour (`lap`) |
| `id_ecurie` | `INT` | `NOT NULL, FK -> ecuries.id_ecurie` | Écurie (`constructorId`) |
| `id_statu` | `INT` | `NOT NULL, FK -> status.id_statu` | Statu de fin de course (`statusId`, filtré sur `1` et `11..19`) |
| `lap_time` | `TIME` | `NULL` | Temps du tour (`time`) |
| `lap_length` | `FLOAT` | `NULL` | Longueur du tour en km (`courseLength` via `f1db-races.csv`) |