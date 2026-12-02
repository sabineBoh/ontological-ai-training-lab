"""Exercice 5 : typage de termes sur Wine, comparé à une base naïve.

Tâche `term-typing` : pour un terme (ex. « ChateauDeMeursaultMeursault »),
retrouver sa classe (ex. « Meursault »). Le retriever indexe les NOMS de classes
vues à l'apprentissage et renvoie les `top_k` plus proches du terme de test.
Wine : 161 exemples, soit environ 32 en test : un chiffre un peu plus parlant
que les 2 relations du test non taxonomique, mais encore petit.

Usage dans le conteneur `learner` :
    python exercises/05-ontolearner/term_typing_wine.py          # top_k = 1 3 5
    python exercises/05-ontolearner/term_typing_wine.py 1 2      # autres valeurs

Écrit d'après le code d'OntoLearner 1.6.1 (relu, mais NON exécuté par l'auteur).
"""
import sys
from collections import Counter

from ontolearner import AutoRetrieverLearner, Wine, evaluation_report, train_test_split

TASK = "term-typing"
top_ks = [int(a) for a in sys.argv[1:]] or [1, 3, 5]

ontology = Wine()
ontology.load()
train_data, test_data = train_test_split(ontology.extract(), test_size=0.2, random_state=42)
print(f"apprentissage : {len(train_data.term_typings)} termes ; test : {len(test_data.term_typings)} termes")

truth = None
for k in top_ks:
    learner = AutoRetrieverLearner(top_k=k)
    learner.load(model_id="sentence-transformers/all-MiniLM-L6-v2")
    learner.fit(train_data, task=TASK)
    predicts = learner.predict(test_data, task=TASK)
    truth = truth or learner.tasks_ground_truth_former(data=test_data, task=TASK)
    print(f"\n== retriever, top_k = {k}")
    print(evaluation_report(y_true=truth, y_pred=predicts, task=TASK))

# Base naïve : prédire pour chaque terme la classe la plus fréquente à l'apprentissage.
most_common = Counter(t for tt in train_data.term_typings for t in tt.types).most_common(1)[0][0]
naive = [{"term": tt["term"], "types": [most_common]} for tt in truth]
print(f"\n== base naïve : toujours « {most_common} »")
print(evaluation_report(y_true=truth, y_pred=naive, task=TASK))
