# Analyse et traces — TP3

## Trace 1 — RAG simple (format attendu)
> À exécuter dans l'interface avec une question précise retrouvée dans le corpus.

| Étape | Type | Observation |
|---|---|---|
| 1 | DECISION | Une preuve documentaire est nécessaire. |
| 2 | TOOL | `search_cases(query, k=5)` |
| 3 | OBSERVATION | Affaires candidates retournées par l'index. |
| 4 | TOOL | `read_case(case_id)` sur la meilleure affaire. |
| 5 | CHECK | Vérification de la présence de passages pertinents. |
| 6 | FINAL | Réponse limitée aux passages cités. |

## Trace 2 — Recherche multi-étapes (format attendu)
> À exécuter avec une question qui demande d'abord de retrouver une décision, puis d'en extraire un point précis.

| Étape | Type | Observation |
|---|---|---|
| 1 | DECISION | Identifier une affaire avant de répondre. |
| 2 | TOOL | `search_cases(query, k=5)` |
| 3 | OBSERVATION | Plusieurs affaires candidates sont classées. |
| 4 | TOOL | `read_case(case_id)` |
| 5 | OBSERVATION | Décision sélectionnée et passages consultés. |
| 6 | CHECK | Les passages retenus contiennent-ils la réponse ? |
| 7 | FINAL | Réponse avec identifiants d'affaire et de passage. |

## Trace 3 — Information insuffisante (format attendu)
> Question de contrôle possible : « Quelle est la météo sur Mars ? »

| Étape | Type | Observation |
|---|---|---|
| 1 | DECISION | Vérifier si le corpus contient une preuve. |
| 2 | TOOL | `search_cases(query, k=5)` |
| 3 | OBSERVATION | Aucun résultat pertinent (score nul ou passages non pertinents). |
| 4 | CHECK | Preuves insuffisantes. |
| 5 | FINAL | Refus de conclure ; arrêt contrôlé. |

**Important :** ces tableaux décrivent le comportement attendu et ne sont pas des journaux de runs réels. Pour le rendu final, lancez l'application et remplacez-les par les traces réellement affichées, avec les identifiants et extraits obtenus.

## Analyse critique
Le système fonctionne comme un prototype d'agent : le retrieval est encapsulé dans un outil, la lecture d'une affaire est une action distincte, et une vérification intervient avant la réponse. La trace permet de comprendre les actions exécutées sans exposer de raisonnement interne détaillé.

Un échec possible est une question formulée avec des synonymes absents des passages : TF-IDF peut classer de mauvais documents ou ne pas retrouver une affaire pertinente. Le score lexical ne garantit pas la pertinence juridique.

Une amélioration serait de combiner BM25 et embeddings, d'ajouter un vérificateur indépendant qui contrôle chaque affirmation de la réponse, et d'enregistrer la latence ainsi que le nombre d'appels au modèle.
