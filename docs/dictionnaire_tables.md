# Dictionnaire des tables Snowflake

Schéma défini dans `sql/snowflake_init.sql`, dans la base `DTOS` et le schéma `GOLD`. Les tables descriptives et les tables alimentées par CSV sont indiquées séparément : `USERS` n'a pas d'export Gold et est alimentée directement dans Snowflake.

Les définitions suivantes décrivent le schéma SQL. Les clés étrangères déclarées ne corrigent pas les incohérences de clés déjà présentes dans les CSV ; voir la note sur `SAISONS` et `GRAND_PRIX`.

## Tables de référence

### `PAYS` — `data/03_gold/pays.csv`

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_PAYS` | `VARCHAR(2)` | PK | Code pays ISO alpha-2 |
| `NOM_PAYS` | `VARCHAR(255)` | NOT NULL | Nom anglais du pays |

### `CIRCUITS` — `data/03_gold/circuits.csv`

Référentiel des 78 circuits ; la sélection des cinq circuits prioritaires est faite dans l'application.

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_CIRCUIT` | `INT` | PK | Identifiant du circuit |
| `REF_CIRCUIT` | `VARCHAR(255)` | UNIQUE, NOT NULL | Référence/slug du circuit |
| `NOM_CIRCUIT` | `VARCHAR(255)` | NOT NULL | Nom du circuit |
| `ID_PAYS` | `VARCHAR(2)` | NOT NULL, FK vers `PAYS.ID_PAYS` | Code pays ISO alpha-2 |

### `ECURIES` — `data/03_gold/ecuries.csv`

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_ECURIE` | `INT` | PK | Identifiant constructeur |
| `REF_ECURIE` | `VARCHAR(255)` | UNIQUE, NOT NULL | Référence normalisée |
| `NOM_ECURIE` | `VARCHAR(255)` | NOT NULL | Nom du constructeur |
| `ID_PAYS` | `VARCHAR(2)` | NOT NULL, FK vers `PAYS.ID_PAYS` | Code pays ISO alpha-2 |
| `CODE_COULEUR` | `VARCHAR(9)` | NOT NULL | Couleur hexadécimale ; valeur de remplacement `#FFFFFF00` si absente |

### `PILOTES` — `data/03_gold/pilotes.csv`

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_PILOTE` | `INT` | PK | Identifiant pilote |
| `NOM_PILOTE` | `VARCHAR(255)` | NOT NULL | Nom |
| `PRENOM_PILOTE` | `VARCHAR(255)` | NOT NULL | Prénom |
| `NATIONALITY` | `VARCHAR(255)` | NOT NULL | Nationalité source normalisée |
| `ID_PAYS` | `VARCHAR(2)` | NOT NULL, FK vers `PAYS.ID_PAYS` | Code pays ISO alpha-2 |

### `REGLEMENTATIONS` — `data/03_gold/reglementations.csv`

Contient les cinq ères étudiées, de 1997 à 2025. L'année 2026 est consultable mais n'appartient pas à l'ère Effet de sol dans le projet.

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_REGLEMENTATION` | `INT` | PK | Identifiant de l'ère |
| `NOM_ERE` | `VARCHAR(255)` | NOT NULL | Nom de l'ère |
| `CARACTERISTIQUES` | `VARCHAR(255)` | NOT NULL | Description synthétique |
| `ANNEE_DEB_REGLE` | `INT` | NOT NULL | Première année |
| `ANNEE_FIN_REGLE` | `INT` | Nullable | Dernière année |

### `SAISONS` — `data/03_gold/saisons.csv`

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_SAISON` | `INT` | PK | Identifiant de ligne de saison (valeurs du CSV : 1–76) |
| `ID_REGLEMENTATION` | `INT` | FK vers `REGLEMENTATIONS.ID_REGLEMENTATION`, nullable (47 valeurs vides dans l'export actuel) | Ère associée |

### `STATUS` — `data/03_gold/status.csv`

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_STATU` | `INT` | PK | Identifiant de statut |
| `LIBELLE_STATU` | `VARCHAR(255)` | NOT NULL | Libellé du statut |

## Tables de faits

### `GRAND_PRIX` — `data/03_gold/grand_prix.csv`

589 éditions de Grands Prix dans l'export actuel ; les années vont de 1996 à 2026.

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_GRAND_PRIX` | `INT` | PK | Identifiant F1DB du Grand Prix |
| `ID_SAISON` | `INT` | NOT NULL, FK vers `SAISONS.ID_SAISON` dans le DDL | Année civile de la saison dans le CSV |
| `ID_CIRCUIT` | `INT` | NOT NULL, FK vers `CIRCUITS.ID_CIRCUIT` | Circuit associé |
| `NOM_GRAND_PRIX` | `VARCHAR(255)` | NOT NULL | Nom du Grand Prix |
| `DATE_GRAND_PRIX` | `DATE` | NOT NULL | Date du Grand Prix |

> **Incohérence actuelle :** la colonne `ID_SAISON` du CSV `grand_prix.csv` contient les années 1996–2026. La colonne `ID_SAISON` de `saisons.csv` contient les identifiants 1–76. La clé étrangère déclarée dans le DDL relie donc deux valeurs de sens différent et les lignes du Grand Prix ne trouvent pas leur saison correspondante. L'application utilise directement l'année de `GRAND_PRIX` et ne charge pas `SAISONS`, ce qui explique pourquoi cette incohérence n'empêche pas ses filtres par année. Pour exploiter le modèle relationnel, il faut harmoniser les clés ou ajouter une colonne année distincte.

### `RESULTATS_LAPS` — `data/03_gold/resultats_laps.csv`

Grain : un tour effectué par un pilote dans un Grand Prix. Clé primaire composite : `(ID_GRAND_PRIX, ID_PILOTE, ID_LAP)`.

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_GRAND_PRIX` | `INT` | NOT NULL, FK vers `GRAND_PRIX.ID_GRAND_PRIX`, PK (1/3) | Grand Prix |
| `ID_PILOTE` | `INT` | NOT NULL, FK vers `PILOTES.ID_PILOTE`, PK (2/3) | Pilote |
| `ID_LAP` | `INT` | NOT NULL, PK (3/3) | Numéro du tour |
| `ID_ECURIE` | `INT` | NOT NULL, FK vers `ECURIES.ID_ECURIE` | Constructeur |
| `ID_STATU` | `INT` | NOT NULL, FK vers `STATUS.ID_STATU` | Statut du pilote au Grand Prix |
| `LAP_TIME` | `TIME` | Nullable | Temps au tour |
| `LAP_LENGTH` | `FLOAT` | Nullable | Longueur du circuit en kilomètres |

L'export contient plusieurs statuts. L'application active filtre les statuts dont le libellé est `Finished` ou `+N Lap(s)` ; si ces libellés ne sont pas trouvés, elle utilise les identifiants 1 et 11–19 comme solution de repli.

## Table d'accès applicatif

### `USERS` — pas de CSV Gold

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `ID_USER` | `INT AUTOINCREMENT` | PK | Identifiant utilisateur |
| `NOM_USER` | `VARCHAR(255)` | UNIQUE, NOT NULL | Identifiant de connexion |
| `MDP_USER` | `VARCHAR(255)` | NOT NULL | Hash du mot de passe (bcrypt attendu par l'application) |
| `ROLE` | `VARCHAR(255)` | NOT NULL | Rôle stocké et affiché par l'application |

La table est créée par `sql/snowflake_init.sql` et les comptes sont ajoutés séparément dans Snowflake. `scripts/load_snowflake.py` ne charge pas cette table.
