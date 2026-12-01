clean_circuits.ipynb
    -> nettoyage : 02_silver/circuits.csv + 02_silver/traces_drapeaux_circuits.csv
    -> création : 03_gold/circuits_test.csv
- Charge les 78 circuits sur 4 colonnes (`circuitId`, `circuitRef`, `name`, `country`) et renomme en `id_circuit`, `nom_circuit`, `nom_officiel`
- Prépare un sous-ensemble de vérification (`df_circuits_test`) sur les 5 circuits cibles (`monza`, `spa`, `silverstone`, `monaco`, `suzuka`)
- Réalise une jointure croisée filtrée (`nom_circuit in circuit.lower()`) avec `traces_drapeaux_circuits.csv`, renomme `pays_code -> id_pays` et conserve `url_img_circuit`
- Exporte `circuits_test.csv` (5 colonnes : `id_circuit`, `nom_circuit`, `nom_officiel`, `id_pays`, `url_img_circuit`)

clean_constructors.ipynb (version 1 — chronologie + constructeurs)
    -> nettoyage : 02_silver/f1db-constructors-chronology.csv + 02_silver/constructors.csv
    -> création : 03_gold/ecuries.csv
- Charge `f1db-constructors-chronology.csv` (217 lignes) et filtre les écuries actives sur la période 1997–2026 (`yearTo` nul ou `>= 1997`, `yearFrom <= 2026`, soit 167 lignes)
- Normalise les clés (`constructorId` / `constructorRef` sans `_`, `-` ni espaces) et joint à gauche `constructors.csv` (214 lignes)
- Renomme en `id_ecurie`, `ref_ecurie`, `nom_ecurie`, `nationality`, trie, dédoublonne et exporte `ecuries.csv` (4 clés sans correspondance directe : `alfaromeo`, `kicksauber`, `midland`, `racingbulls`)

clean_constructors.ipynb (version 2 — référentiel constructeurs + pays ISO-3166)
    -> nettoyage : 02_silver/constructors.csv + 02_silver/countries.csv
    -> création : 03_gold/ecuries.csv
- Charge les 214 constructeurs sur `constructorId`, `constructorRef`, `name`, `nationality`, normalise `constructorRef` et dédoublonne
- Joint à gauche `countries.csv` (249 lignes) après nettoyage de `nationality` pour récupérer `alpha_2_code -> id_pays`
- Corrige les cas particuliers (`East German -> DE`, `American -> US`, `New Zealander -> NZ`, `Rhodesian -> ZW`), conserve `id_ecurie`, `ref_ecurie`, `nom_ecurie`, `id_pays` et exporte `ecuries.csv`

clean_drivers.ipynb
    -> nettoyage : 02_silver/drivers.csv + 02_silver/countries.csv
    -> création : 03_gold/pilotes.csv
- Charge les 885 pilotes sur `driverId`, `surname`, `forename`, `nationality`, renomme en `id_pilote`, `nom_pilote`, `prenom_pilote` et filtre les nationalités non nulles
- Nettoie les nationalités et joint à gauche `countries.csv` pour récupérer `alpha_2_code -> id_pays`
- Corrige les cas particuliers (`East German -> DE`, `American -> US`, `Argentinian -> AR`, `Liechtensteiner -> LI`, `New Zealander -> NZ`, `Rhodesian -> ZW`), trie par `id_pilote`, dédoublonne et exporte `pilotes.csv`

clean_lap_times.ipynb
    -> nettoyage : 02_silver/lap_times.csv + 02_silver/races.csv + 02_silver/f1db-races.csv + 02_silver/results.csv
    -> création : 03_gold/resultats_laps.csv + 03_gold/grand_prix.csv
- Audite les formats et faux nuls sur `lap_times.csv` (640 262 lignes) et renomme `raceId -> id_grand_prix`, `driverId -> id_pilote`, `lap -> id_lap`, `time -> lap_time`
- Joint à gauche `races.csv` sur `id_grand_prix` (`year`, `round`, `id_circuit`, `nom_grand_prix`, `date`), puis `f1db-races.csv` (1 171 courses) sur `(year, round)` pour récupérer `id -> id_grand_prix` (en conservant `id_ergast`) et `courseLength -> lap_length`
- Joint à gauche `results.csv` sur `(id_ergast, id_pilote)` pour récupérer `constructorId -> id_ecurie` et `statusId -> id_statu`, et renomme `year -> id_saison`, `date -> date_grand_prix`
- Filtre les statuts valides (`id_statu` égal à `1` ou compris entre `11` et `19`) et caste `id_statu` en entier
- Exporte `resultats_laps.csv` (trié par `id_grand_prix`, `id_pilote`, `id_lap` sur 7 colonnes) et `grand_prix.csv` (dédupliqué et trié par `date_grand_prix` sur 5 colonnes)

clean_status.ipynb
    -> nettoyage : 02_silver/status.csv
    -> création : 03_gold/status.csv
- Charge les 141 statuts sur `statusId`, `status` et renomme en `id_statu`, `libelle_statu`
- Nettoie les libellés (`strip`, suppression des valeurs nulles/vides et doublons sur `id_statu`), trie par `id_statu`, caste `id_statu` en `int` et exporte `status.csv`