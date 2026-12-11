# Rapport de synthèse — Data to Survive

## Objectif et périmètre

Le projet étudie l’évolution des performances en Formule 1 et cherche à déterminer comment les grandes réglementations influencent les vitesses et les chronos en course. La comparaison porte sur cinq circuits — Monza, Monaco, Spa-Francorchamps, Silverstone et Suzuka — et cinq ères réglementaires de 1997 à 2025. Les saisons 1996 et 2026 restent consultables séparément.

---

## Données et méthode

Les données sont nettoyées et rapprochées avec des notebooks Python ; les neuf CSV Gold alimentent le modèle Snowflake. Les Grands Prix et les saisons sont reliés par année. La saison 2026 reste consultable, sans rattachement à une réglementation.

L’application Streamlit propose des filtres dynamiques : tous les circuits et tout l’historique sont disponibles. Pour le benchmark, les tours non validés sont écartés, ainsi que les deux premiers et le dernier tour de chaque course.

Sur les cinq circuits ciblés, le benchmark présenté porte sur **113 629 tours filtrés**. Les volumes diffèrent selon les ères, de **13 252 à 34 195 tours**. L’application permet aussi d’explorer tous les circuits et l’historique disponible.

---

## Principaux résultats

| Réglementation | Meilleure vitesse (km/h) | Vitesse médiane (km/h) | Meilleur chrono (s) | Chrono médian (s) | Écart type chrono (s) | IQR chrono (s) |
|---|---:|---:|---:|---:|---:|---:|
| V10 (1997–2005) | 257.32 | 209.70 | 74.545 | 88.810 | 18.357 | 18.368 |
| V8 (2006–2013) | 252.60 | 214.23 | 75.143 | 94.088 | 43.066 | 18.055 |
| V6 Hybride (2014–2016) | 244.37 | 209.36 | 77.939 | 98.672 | 60.753 | 24.712 |
| Aéro large (2017–2021) | 255.01 | 223.83 | 72.909 | 91.555 | 81.907 | 13.467 |
| Effet de sol (2022–2025) | 257.46 | 219.96 | 73.745 | 93.513 | 44.222 | 22.213 |

- **V10 :** meilleurs chronos moyens et médians, avec une dispersion faible.
- **V6 hybride :** vitesses et chronos les plus lents, et écarts importants sur un échantillon plus restreint.
- **Aéro large :** vitesse médiane la plus élevée (**223,83 km/h**) et IQR le plus faible (**13,467 s**), malgré l'écart-type le plus élevé (**81,907 s**).
- **Effet de sol :** vitesse maximale observée la plus élevée (**257,46 km/h**), mais davantage de variabilité.

Les ruptures réglementaires influencent donc les performances, sans progression continue : chaque ère présente un compromis différent entre vitesse, chronos et régularité.

---

## Limites

Les volumes inégaux entre ères limitent la comparaison directe. Les résultats peuvent également dépendre du circuit, de son évolution, de la météo, du trafic et des neutralisations de course. L’analyse est descriptive et ne permet pas d’attribuer tous les écarts à la seule réglementation.

---

## Évolutions depuis la présentation

L’application comprend cinq vues d’analyse, un onglet Admin réservé au rôle `admin` pour consulter les utilisateurs et les tentatives de connexion, et des thèmes clair et sombre. Les comptes et le journal (`SUCCESS`/`FAILED`) sont stockés dans Snowflake ; les mots de passe sont hachés en bcrypt.
