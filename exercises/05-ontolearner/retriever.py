"""Exercice 5 : apprenant à base de retriever (OntoLearner 1.6.1).

Reprend le démarrage rapide de la documentation du paquet (non testé ici).
Usage dans le conteneur `learner` :
    python exercises/05-ontolearner/retriever.py            # top_k = 5
    python exercises/05-ontolearner/retriever.py 1 5 10     # compare plusieurs top_k
"""
import sys

from ontolearner import AgrO, AutoRetrieverLearner, evaluation_report, train_test_split

TASK = "non-taxonomic-re"
top_ks = [int(a) for a in sys.argv[1:]] or [5]

ontology = AgrO()
ontology.load()                      # télécharge depuis Hugging Face (cache : /hf_cache)
data = ontology.extract()
train_data, test_data = train_test_split(data, test_size=0.2, random_state=42)

for k in top_ks:
    learner = AutoRetrieverLearner(top_k=k)
    learner.load(model_id="sentence-transformers/all-MiniLM-L6-v2")
    learner.fit(train_data, task=TASK)
    predicts = learner.predict(test_data, task=TASK)
    truth = learner.tasks_ground_truth_former(data=test_data, task=TASK)
    print(f"\n== top_k = {k}")
    print(evaluation_report(y_true=truth, y_pred=predicts, task=TASK))
