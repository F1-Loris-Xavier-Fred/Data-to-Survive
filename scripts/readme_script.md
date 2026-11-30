clean_circuits.ipynb
    -> nettoyage : 02_silver/circuits.csv + 02_silver/traces_drapeaux_circuits.csv (+ 02_silver/countries.csv si besoin pour codes ISO-3166 alpha_2_code)
    -> création : 03_gold/circuits.csv
- Charge les 78 circuits sur 4 colonnes, renomme les champs et ajoute le booléen est_circuit_cible (monza, spa, silverstone, monaco, suzuka)
- Fusionne à gauche avec traces_drapeaux_circuits.csv (pays_code -> id_pays, url_img_circuit) en gardant tous les circuits
- Exporte circuits.csv (78 lignes, 6 colonnes)

clean_constructors.ipynb
    -> nettoyage : 02_silver/f1db-constructors-chronology.csv (+ 02_silver/constructors.csv & 02_silver/countries.csv pour id_pays via alpha_2_code)
    -> création : 03_gold/constructeurs_chronologie.csv
- Charge les 217 lignes sur constructorId, yearFrom, yearTo et renomme en id_ecurie, annee_debut, annee_fin
- Convertit annee_debut et annee_fin en entier nullable Int64
- Exporte constructeurs_chronologie.csv sans écraser circuits.csv

clean_drivers.ipynb
    -> nettoyage : 02_silver/drivers.csv + 02_silver/countries.csv (+ optionnel 02_silver/url_casques.csv)
    -> création : 03_gold/pilotes.csv
- Charge les 885 pilotes, renomme les colonnes, nettoie les chaînes et dédoublonne sur id_pilote
- Ajoute id_pays (codes ISO-3166 alpha_2_code en minuscules, ex. fr) via 02_silver/countries.csv (avec mapping de secours pour les libellés F1)
- Fusionne avec url_casques.csv si présent (sinon colonne url_casque vide) et exporte pilotes.csv

clean_f1db_races.ipynb
    -> nettoyage : 02_silver/f1db-races.csv
    -> création : 03_gold/f1db_races.csv
- Charge les 1 171 courses sur 5 colonnes et renomme id, year, round, circuitId, courseLength
- Normalise nom_circuit (ex. spa-francorchamps -> spa) pour faciliter les jointures Gold
- Ajoute les indicateurs est_circuit_cible et est_ere_axe1 (annee >= 1997) sans filtrer l'historique
- Exporte f1db_races.csv

clean_lap_times.ipynb
    -> nettoyage : 02_silver/lap_times.csv + 02_silver/races.csv + 03_gold/circuits.csv + 02_silver/results.csv + 03_gold/status.csv
    -> création : 03_gold/resultats_laps.csv
- Charge les 640 262 tours, renomme les colonnes et joint races.csv (annee, id_circuit) puis circuits.csv (nom_circuit, est_circuit_cible) sur tout le périmètre
- Joint results.csv et status.csv pour récupérer id_statu et calculer est_valide (Finished ou retard en tours "+...")
- Garde 10 colonnes Gold et exporte resultats_laps.csv (640 262 lignes)

clean_status.ipynb
    -> nettoyage : 02_silver/status.csv
    -> création : 03_gold/status.csv
- Charge les 141 statuts et renomme statusId -> id_statu et status -> libelle_statu
- Nettoie les libellés (strip, suppression des vides/nuls/doublons sur id_statu), trie et caste id_statu en int
- Exporte status.csv
