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
| `ID_SAISON` | `INT` | PK | Année de la saison (valeurs du CSV : 1950–2026, 77 lignes) ; correspond à `GRAND_PRIX.ID_SAISON` |
| `ID_REGLEMENTATION` | `INT` | FK vers `REGLEMENTATIONS.ID_REGLEMENTATION`, nullable (48 valeurs vides) | Ère associée ; 2026 reste sans rattachement, hors des cinq ères étudiées |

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

La clé `GRAND_PRIX.ID_SAISON` correspond à `SAISONS.ID_SAISON` : les deux CSV utilisent l'année. La saison 2026 a volontairement un `ID_REGLEMENTATION` vide ; l'application la conserve consultable, en dehors des cinq ères étudiées.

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

La table est créée par `sql/snowflake_init.sql`, qui insère également un compte initial. Les autres comptes sont gérés séparément dans Snowflake. `scripts/load_snowflake.py` ne charge pas cette table. L'onglet Admin, réservé au rôle `admin`, permet de consulter et rechercher les noms et rôles des utilisateurs ; il ne modifie pas leurs comptes.

### `LOGIN_LOGS` — journal d'accès, sans CSV Gold

| Colonne | Type | Contraintes | Description |
| :--- | :--- | :--- | :--- |
| `DATE_TENTATIVE` | `VARCHAR` | Nullable | Date et heure de la tentative, fuseau Europe/Paris |
| `NOM_USER` | `VARCHAR` | Nullable | Identifiant soumis ; `<vide>` si aucun identifiant n'est saisi |
| `STATUT` | `VARCHAR` | Nullable | Résultat : `SUCCESS` ou `FAILED` |
| `MOTIF` | `VARCHAR` | Nullable | Résultat explicatif de la vérification de connexion |

La table est créée par `sql/snowflake_init.sql` avec `CREATE TABLE IF NOT EXISTS`, puis alimentée par `onglets/auth.py` à chaque tentative de connexion. `scripts/load_snowflake.py` ne la charge pas. L'onglet Admin, réservé au rôle `admin`, consulte les événements et permet de les filtrer par statut.
