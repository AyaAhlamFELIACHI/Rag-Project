# TP3 — Construire un Agentic RAG sur la jurisprudence

## 1. Objectif
Ce projet transforme le retrieval d'un RAG en outils que l'agent appelle à la demande :
- `search_cases(query, k)` : recherche les affaires pertinentes ;
- `read_case(case_id)` : récupère une décision complète ;
- recherche de passages dans l'affaire sélectionnée ;
- vérification de la présence de preuves avant de répondre.

Le corpus utilisé est `antoinejeannot/jurisprudence`, conformément au TP2 et au TP3.

## 2. Prérequis
- Python 3.10 ou supérieur
- Accès Internet au premier lancement pour télécharger le dataset Hugging Face
- (Optionnel) Ollama installé localement avec un modèle, par exemple `llama3.1`

## 3. Installation et lancement
```bash
python -m venv .venv
# Windows :
.venv\Scripts\activate
# macOS/Linux :
source .venv/bin/activate

pip install -r requirements.txt
streamlit run run.py
```

L'application télécharge le dataset, construit un index TF-IDF et affiche une interface de question-réponse avec la trace d'exécution.

## 4. LLM local (optionnel)
Sans Ollama, l'application reste fonctionnelle : elle restitue le passage pertinent et indique qu'aucune interprétation automatique n'a été faite.
Pour activer la génération :
1. Installer Ollama ;
2. exécuter `ollama pull llama3.1` ;
3. copier `.env.example` vers `.env` ;
4. lancer `ollama serve` si le service n'est pas déjà actif.

La génération est contrainte à utiliser les passages fournis. Il faut néanmoins relire les réponses : un LLM peut produire une erreur malgré les consignes.

## 5. Architecture
```text
Question utilisateur
       |
       v
Agent / orchestrateur
       |
       +---- search_cases(query, k) ----> Index TF-IDF du corpus
       |                                      |
       +---- read_case(case_id) <-------------+
       |
       +---- recherche des passages dans l'affaire
       |
       v
Vérificateur : passages présents et non vides ?
       |                         |
      non                       oui
       |                         |
reformulation / arrêt       réponse fondée sur extraits
       |                         |
       +----------> Trace + réponse finale
```

## 6. Les trois scénarios de test du TP3
Les traces exactes dépendent du contenu et de la version du dataset. Les exécutions ci-dessous sont des **scénarios de validation à lancer**, pas des résultats prétendument exécutés sur votre machine.

1. **RAG simple** : poser une question précise dont les termes apparaissent dans une décision. Vérifier que l'agent fait une recherche, lit l'affaire et s'arrête sans boucle inutile.
2. **Recherche multi-étapes** : demander d'identifier une affaire sur un thème, puis un élément précis de sa motivation. Vérifier l'appel successif à `search_cases`, `read_case` et la sélection de passages.
3. **Information insuffisante** : poser une question sans rapport avec le corpus (par exemple « Quelle est la météo sur Mars ? »). Vérifier que l'agent n'invente pas de réponse et termine par un arrêt contrôlé.

Un jeu de tests automatisés avec un petit corpus fictif est fourni dans `tests/`. Il valide la boucle et la gestion d'une question sans preuve, mais ne remplace pas les trois essais manuels sur le dataset réel.

## 7. Comparaison TP2 / TP3
Le RAG statique du TP2 applique généralement une recherche puis transmet les passages au modèle. Il est simple, rapide et prévisible, mais suit un chemin identique pour toutes les questions.
L'Agentic RAG du TP3 choisit ses outils : il peut chercher, lire une affaire particulière, relancer une recherche si les éléments sont insuffisants et conserver une trace opérationnelle. Il apporte une valeur lorsque la question exige plusieurs actions ou une vérification supplémentaire.
Le RAG simple reste préférable pour une question courte et directement répondable : il implique moins d'appels, une latence plus faible, un coût réduit et moins de points de défaillance.

## 8. Limites et améliorations
- L'index TF-IDF est lexical : il peut manquer des formulations juridiques sémantiquement proches.
- Le schéma du dataset peut évoluer ; `app/data.py` normalise plusieurs noms de champs courants, mais doit être adapté si le dataset expose un schéma différent.
- La vérification actuelle contrôle la présence et la pertinence lexicale des passages ; elle ne constitue pas une validation juridique indépendante.
- L'API externe n'est pas activée : elle est facultative dans le sujet. Les sources externes ne sont donc pas mélangées au corpus.
- Amélioration possible : ajouter une recherche dense ou hybride, un vérificateur LLM séparé, puis des métriques de latence et de coût.

## 9. Exécution des tests
```bash
pytest -q
```

## 10. À personnaliser avant le rendu
Le TP3 demande de repartir de votre application TP2. Vous avez fourni le sujet du TP2, mais pas son code. Ce projet est donc une implémentation autonome compatible avec le même dataset, et non une modification vérifiée de votre backend TP2. Si vous avez déjà un index, un backend ou une interface TP2, remplacez le chargement/indexation par vos composants existants.
