# 🏎️ Projet Data Analyst : Évolution de la Formule 1 (historique 1996–2026)

L'historique consultable couvre **1996–2026**. L'analyse comparative des ères réglementaires porte sur **1997–2025** : 1996 est classée comme ancienne ère et 2026 comme nouvelle ère, sans rattachement à l'ère Effet de sol. L'application conserve ces deux saisons hors période réglementaire pour permettre leur consultation.

**Équipe :** Fred • Xavier • Loris  
**Durée :** 10 jours (2 semaines)  
**Stack Technique :** Python (Pandas / Jupyter) • Snowflake • Streamlit

## 🎯 1. Problématique & Périmètre d'Analyse

### Problématique retenue

> **« Entre 1997 et 2025, sur cinq circuits historiques de Formule 1 (Monza, Monaco, Spa-Francorchamps, Silverstone, Suzuka), comment les grandes ères réglementaires ont-elles fait évoluer la vitesse pure des monoplaces (chronos et vitesses en course) ? »**

### Pourquoi ce périmètre est optimal

* **Réponse directe aux questions de performance :** Permet de mesurer précisément quelles ères techniques ont bridé ou relancé les chronos.
* **5 tracés complémentaires et stables :** Monza (vitesse pure), Monaco (appui maximal urbain), Spa (puissance & dénivelé), Silverstone (aéro haute vitesse) et Suzuka (équilibre technique global).
* **Données historiques :** les CSV Gold actuellement chargés couvrent 1996–2026. L'analyse des ères commence en 1997 ; les années 1996 et 2026 restent accessibles dans l'application à titre de comparaison hors des cinq ères retenues.

### Découpage des Ères Réglementaires (`reglementations`)

1. **1997–2005 :** Ère Moteurs V10 (puissance brute, ravitaillements en course).
2. **2006–2013 :** Ère Moteurs V8 atmosphériques (limitation des régimes, interdiction des ravitaillements en 2010).
3. **2014–2016 :** Ère Hybride V6 Turbo (première génération, monoplaces étroites).
4. **2017–2021 :** Ère Aéro Large & Hybride (monoplaces élargies, appui aérodynamique record).
5. **2022–2025 :** Ère Effet de Sol (nouvelle philosophie aérodynamique destinée à favoriser les dépassements).

2026 n'est pas ajouté à l'ère Effet de sol. Dans les graphiques, il est affiché séparément sous le libellé « Nouvelle ère (>2025) » et reste sélectionnable via les filtres de saison.

---

## 📦 2. Sources de Datasets & Pipeline Médaillon (`scripts/`)

### Sources utilisées (format multi-tables CSV)

1. **TracingInsights RaceData (`TracingInsights/RaceData` — Licence CC0-1.0)**
   * *Archive :* `data/01_bronze/TracingInsights.zip`
   * *Fichiers clés :* `circuits.csv`, `races.csv`, `results.csv`, `lap_times.csv`, `status.csv`, `drivers.csv`, `constructors.csv`.
2. **F1DB (`f1db/f1db` — Licence CC-BY-4.0)**
   * *Archive :* `data/01_bronze/f1db.zip`
   * *Fichier utilisé par le notebook des tours :* `f1db-races.csv` (identifiants historiques de GP `id` et longueurs de tracé `courseLength`). `f1db-races-fastest-laps.csv` est présent en Silver, mais n'est pas utilisé par les notebooks de production actuels.
3. **Country List (`Imagin-io/country-nationality-list`)**
   * *Archive :* `data/01_bronze/country_list.zip`, préparée dans `data/02_silver/countries.csv` pour associer les nationalités aux codes pays.
4. **Couleurs d'écuries**
   * *Fichier :* `data/02_silver/Code_Couleur.csv`, utilisé pour renseigner `code_couleur` dans `ecuries.csv`.

### Architecture Médaillon & Notebooks de Nettoyage (`scripts/*.ipynb`)

* **`data/01_bronze/` (Brut) :** Stockage des archives `.zip` et des exports CSV bruts non modifiés.
* **`data/02_silver/` (Intermédiaire) :** Extraction, audit des formats et des faux nuls (`\N`, `-`, `?`, `null` -> `NaN`), et préparation des tables intermédiaires.
* **`data/03_gold/` (Prêt pour Snowflake & Streamlit) :** Les notebooks `clean_country.ipynb`, `clean_circuits.ipynb`, `clean_constructors.ipynb`, `clean_drivers.ipynb`, `clean_lap_times.ipynb` et `clean_status.ipynb` produisent les référentiels et tables de faits du modèle **`DTOS.GOLD`** :
  * `pays.csv` et `circuits.csv` (référentiel pays et 78 circuits avec codes pays)
  * `ecuries.csv` (référentiel constructeurs, codes pays et couleurs)
  * `pilotes.csv` (pilotes avec nationalité et code pays)
  * `status.csv` (libellés de statuts nettoyés sur `id_statu`)
  * `grand_prix.csv` et `resultats_laps.csv` (historique 1996–2026, chronos au tour `lap_time`, longueur `lap_length` et statuts non filtrés à l'export ; les filtres sont appliqués par l'application).

---

## 👥 3. Répartition des 3 Axes Analytiques (Fred, Xavier, Loris)

Le périmètre actuellement livré dans Streamlit est l'Axe 1. Les axes 2 et 3 sont des extensions envisagées dans le cahier des charges, pas des analyses actuellement livrées comme onglets :

* **Axe 1 — Vitesse pure & Chronos (Focus prioritaire) :** Évolution des temps au tour et des vitesses moyennes en course par circuit, saison et ère réglementaire.
* **Axe 2 — Serrage de la grille & Compétitivité *(extension)* :** Écarts de performance entre pilotes/écuries et diversité des résultats par ère sur ces 5 tracés.
* **Axe 3 — Fiabilité mécanique *(extension)* :** Évolution du taux d'abandons techniques (`status`) face à la complexification des moteurs et de l'aérodynamique.

---

## 🔄 4. Organisation du Projet avec la Méthode Agile (Approche Pragmatique)

L'équipe utilise les grands principes de la **méthode Agile** pour avancer par étapes courtes et livrer rapidement une première version fonctionnelle (MVP) :

* **Découpage en 2 Sprints de 5 jours :**
  * **Sprint 1 (Semaine 1 — Le MVP) :** Mettre en place le tuyau technique de bout en bout (`01_bronze -> 02_silver -> 03_gold -> Snowflake -> Streamlit`) sur l'Axe 1 pour valider l'architecture dès le Jour 5.
  * **Sprint 2 (Semaine 2 — Enrichissement & Finitions) :** Compléter les analyses, affiner les filtres Streamlit (`onglets/`), corriger les bugs et préparer la démonstration.
* **Suivi partagé (Google Sheets) & Workflow Git :**
  * Branches `main`, `dev`, et branches individuelles `dev-fred`, `dev-xavier`, `dev-loris`.
* **Rituels courts :**
  * **Daily Stand-up (10 min chaque matin) :** Tour de table rapide à trois (*Qu'ai-je fait hier ? Que fais-je aujourd'hui ? Ai-je un blocage ?*).
  * **Revue & Rétrospective (fin du Jour 5) :** Démonstration interne à mi-parcours et ajustement des priorités pour la deuxième semaine.