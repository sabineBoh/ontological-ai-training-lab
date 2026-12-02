# Ontological AI Training Lab

Journée d'introduction aux LLM en ingénierie ontologique. Vous allez utiliser
cinq modules, chacun dans son propre conteneur Docker :

| # | Module | Outil | Ce que vous faites | Durée | Dossier |
| --- | --- | --- | --- | --- | --- |
| 1 | LinkML | schémas, génération OWL / SHACL / JSON Schema, validation | modéliser, générer, valider | ~60 min | `exercises/01-linkml` |
| 2 | OntoGPT | extraction LLM guidée par schéma | extraire, comparer, réconcilier | ~90 min | `exercises/02-ontogpt` |
| 3 | CurateGPT | indexation vectorielle, recherche, RAG | interroger une base documentaire | ~45 min | `exercises/03-curategpt` |
| 4 | DRAGON-AI | complétion assistée par voisins | lire et discuter | ~20 min | `exercises/04-dragon-ai` |
| 5 | OntoLearner | apprentissage d'ontologie, évaluation | découvrir, évaluer avec esprit critique | ~30 min | `exercises/05-ontolearner` |

Le fil rouge est un **audit d'architecture d'entreprise** (société fictive « Vertalis ») :
applications, dépendances, statuts de cycle de vie, criticités, supports, processus métier.
Un échauffement optionnel sur des maladies est fourni dans `exercises/01-linkml/maladies`
et `exercises/02-ontogpt/maladies`.

Les énoncés détaillés sont donnés en séance. Ce dépôt contient les outils, les données
et les commandes de départ. **Les réponses ne sont pas dans le dépôt** : la consigne est
de formuler les vôtres et de les justifier.

## Contenu du dépôt

```
ontological-ai-training-lab/
├─ README.md                        # ce fichier — démarrage élève
├─ Dockerfile                       # LinkML + OntoGPT + Jupyter      → service "outils"
├─ Dockerfile.curategpt             # CurateGPT + DRAGON-AI          → service "curategpt"
├─ Dockerfile.learner               # OntoLearner                    → service "learner"
├─ docker-compose.yml
├─ .gitignore  .dockerignore  .gitattributes
├─ .github/workflows/build-images.yml   # build amd64 + arm64
├─ environments/.env.alone           # aucun secret
├─ work/                            # espace de travail monté dans /work ; output/ ignoré par git
├─ exercises/
│   ├─ 01-linkml/                   # schéma EA, vertalis_audit.txt, mini_corpus.txt, data/, personnes.yaml, maladies/
│   ├─ 02-ontogpt/                  # gabarits imbriqué + aplati, solution/ (résultats de référence), maladies/
│   ├─ 03-curategpt/                # apps_seed.yaml
│   ├─ 04-dragon-ai/
│   ├─ 05-ontolearner/              # term_typing_wine.py
│   └─ 06-evaluation/
├─ datasets/  config/
├─ scripts/                         # utilitaires : dump_cache.py, check_refs.py, check_spans.py
└─ docs/known-failures/             # musée des défaillances (à lire après le module 2)
```

---

## 1. Avant la séance

### Ce qu'il vous faut

- **Docker Desktop** (Windows ou macOS) ou **Docker Engine + plugin Compose** (Linux).
  Vérifiez : `docker --version` et `docker compose version`.
- **Git**.
- **Environ 10 Go libres** sur le disque (trois images mesurées : 3,4 Go + 2,7 Go + 2,1 Go,
  plus les caches de build et Hugging Face). Une connexion Internet est nécessaire au
  premier lancement.
- **Au moins 8 Go de RAM alloués à Docker** (paramètres de Docker Desktop).
- Une **clé API OpenAI personnelle** (budget conseillé : moins de 4 €). Seuls les
  modules 2 et 3 l'utilisent ; le coût total estimé de la journée est de l'ordre de
  quelques centimes.

### Récupérer le dépôt

```bash
git clone <URL-du-dépôt> ontological-ai-training-lab
cd ontological-ai-training-lab
```

Travaillez toujours **depuis la racine du dépôt** : tous les chemins des commandes
s'y réfèrent.

### Construire les images

Construisez chaque image **au moment du module concerné** (10 à 20 minutes la
première fois) :

```bash
docker compose build outils        # modules 1 et 2 (LinkML, OntoGPT)
docker compose build curategpt     # module 3 (CurateGPT, DRAGON-AI)
docker compose build learner       # module 5 (OntoLearner)
```

> Sur un Mac Apple Silicon (arm64), signalez à l'enseignant toute erreur de build,
> en copiant la sortie complète.

---

## 2. La clé API

La clé n'est **jamais écrite dans un fichier** du dépôt : elle passe par la variable
d'environnement de votre terminal. Ne la collez jamais dans un fichier suivi par git.

| Système | Commande |
| --- | --- |
| macOS / Linux | `export OPENAI_API_KEY="sk-..."` |
| Windows PowerShell | `$env:OPENAI_API_KEY = "sk-..."` |

La variable disparaît à la fermeture du terminal : redéfinissez-la dans chaque nouvelle
fenêtre. Pour vérifier qu'un conteneur la voit **sans l'afficher** :

```bash
docker compose run --rm -T outils python -c "import os; print(len(os.environ.get('OPENAI_API_KEY','')))"
```

Un nombre supérieur à 0 signifie qu'elle est transmise.

**Q1.** Pourquoi n'écrit-on jamais la clé dans un fichier du projet ? Citez deux risques
concrets (l'un technique, l'un organisationnel).

---

## 3. Comment travailler

Deux façons de lancer une commande. Dans les deux cas, vous êtes dans `/work`
**à l'intérieur du conteneur**.

**Un shell interactif** (pratique pour enchaîner) :

```bash
docker compose run --rm outils bash
```

**Une commande isolée** (celle des énoncés) :

```bash
docker compose run --rm -T outils <commande>
```

L'option `-T` désactive le pseudo-terminal : indispensable dès que vous redirigez
(`>`, `|`) ou scriptez.

### Où écrire ?

| Dans le conteneur | Sur votre machine | Droits |
| --- | --- | --- |
| `/work/exercises` | `exercises/` | lecture seule |
| `/work/datasets` | `datasets/` | lecture seule |
| `/work/scripts` | `scripts/` | lecture seule |
| `/work/output` | `work/output/` | **écriture** : mettez-y vos sorties |

`exercises/` est en lecture seule : toutes vos sorties vont dans `/work/output/`.
Deux règles de chemin, à ne pas confondre :

- une **redirection** (`> fichier`) est interprétée par **votre shell** : écrivez
  `work/output/mon_fichier.yaml` ;
- une **option d'outil** (`-o`, `-d`) est interprétée **dans le conteneur** :
  écrivez `/work/output/mon_fichier.yaml` (ou `output/...` relatif à `/work`).

### Garder vos résultats

Créez `work/notes.md` et notez-y, module par module : la commande, ce que vous avez
observé, et **votre interprétation**. C'est lui qui servira à la restitution.

---

## 4. Module 1 — LinkML (`exercises/01-linkml/`) — environ 60 minutes

**Aucune clé API nécessaire.**

Fichiers : le schéma `enterprise_architecture.yaml`, des données dans `data/`,
le mini-schéma `personnes.yaml`, les échauffements dans `maladies/`.

Commencez par construire l'image :

```bash
docker compose build outils
```

> Notez le temps de build et la taille de l'image (`docker images ontological-ai-lab:dev`) :
> vous les comparerez avec celles de CurateGPT au module 3.

### 1.1 Valider le schéma

```bash
docker compose run --rm -T outils linkml-validate exercises/01-linkml/enterprise_architecture.yaml
```

Sans option, `linkml-validate` traite son argument comme un **schéma** et le vérifie
contre le métamodèle LinkML : on valide ici le **contrat**, aucune donnée.

**Q2.** Quelles classes, énumérations et champs obligatoires le schéma définit-il ?

### 1.2 Valider des données contre le schéma

La commande précédente répond à « mon schéma est-il bien formé ? » ; celle-ci répond à
« mes données sont-elles conformes à mon schéma ? ». Essayez **les trois fichiers** de
`exercises/01-linkml/data/` (remplacez `<fichier>`) :

```bash
docker compose run --rm -T outils linkml-validate \
  -s exercises/01-linkml/enterprise_architecture.yaml \
  -C Portfolio \
  exercises/01-linkml/data/<fichier>.yaml
```

`-C Portfolio` (`--target-class`) désigne la classe sous laquelle le validateur
interprète vos données : il entre par `Portfolio` et descend dans `Application`,
`ApplicationDependency`, etc.

**Q3.** Quels fichiers sont acceptés, lesquels refusés, et pourquoi ? Pour chaque rejet,
citeze le message et l'élément désigné.

**Q4.** Qu'est-ce qu'une énumération (`ApplicationStatus`, `CriticalityLevel`...)
apporte par rapport à un simple champ texte ? Que se passerait-il avec un champ libre
lors de l'extraction automatique du module 2 ?

**Q5.** Une donnée peut être valide pour le validateur et pourtant incohérente.
Trouvez un exemple dans les données, puis proposez un moyen de le détecter (un script
`scripts/check_refs.py` est fourni ; lisez-le avant de l'utiliser).

#### 1.2bis Même exercice, schéma minimal

```bash
docker compose run --rm -T outils linkml-validate \
  -s exercises/01-linkml/personnes.yaml \
  -C CollectionPersonnes \
  exercises/01-linkml/data/personnes_data.yaml
```

**Q6.** Une donnée de ce fichier viole le contrat. Laquelle, et comment le message
d'erreur la désigne-t-il ? Corrigez, revalidez.

### 1.3 Générer du Python : le schéma comme source unique de vérité

```bash
docker compose run --rm -T outils gen-python exercises/01-linkml/enterprise_architecture.yaml > work/output/ea_schema.py
```

**Q7.** Ouvrez `work/output/ea_schema.py` : retrouvez-y vos classes et vos énumérations.
Que signifie « le schéma comme source unique de vérité » ? Que faudrait-il faire si
vous vouliez changer le type d'un champ ?

**Q8.** Pourquoi la redirection `>` est-elle interprétée par votre shell et pas par le
conteneur ? (Aidez-vous des deux règles de chemin de la section 3.)

### 1.4 Trois projections vers des standards externes

```bash
docker compose run --rm -T outils gen-owl         exercises/01-linkml/enterprise_architecture.yaml
docker compose run --rm -T outils gen-shacl       exercises/01-linkml/enterprise_architecture.yaml
docker compose run --rm -T outils gen-json-schema exercises/01-linkml/enterprise_architecture.yaml
```

**Q9.** Chasse au même concept : retrouvez, dans chacun des trois fichiers générés,
comment la contrainte « `criticality` vaut LOW, MEDIUM, HIGH ou CRITICAL » est exprimée.
Trois langages, une règle : qui peut lire laquelle ?

**Q10.** La classe `Application` et son attribut `criticality` : comment se retrouvent-ils
dans le JSON Schema, dans le SHACL, et dans l'OWL ? Que peut-on faire de l'OWL que le
JSON Schema ne permet pas ?

### 1.5 Le contexte JSON-LD

```bash
docker compose run --rm -T outils gen-jsonld-context exercises/01-linkml/enterprise_architecture.yaml > work/output/ea.context.jsonld
```

**Q11.** Que fait le préfixe `ea:` dans le contexte généré ? À quoi servent les préfixes
dans un écosystème sémantique ?

### 1.6 La documentation

```bash
docker compose run --rm -T outils gen-doc exercises/01-linkml/enterprise_architecture.yaml -d /work/output/ea_docs
```

**Q12.** Ouvrez `work/output/ea_docs/index.md` puis la page d'une classe. La
documentation est-elle synchronisée avec les descriptions du schéma ?

**Q13.** Que se passerait-il si vous lanciez cette commande avec `-d work/output/ea_docs`
au lieu de `-d /work/output/ea_docs` ? Essayez, observez l'arborescence obtenue, puis nettoyez.

### 1.7 Conversion vers RDF

`gen-rdf` transforme des **données** (des instances) en graphe RDF/Turtle, pas le schéma.
Appliqué au schéma seul, il ne produirait que le squelette de métadonnées. Pour obtenir
les applications Vertalis en triplets, fournissez un fichier de données :

```bash
docker compose run --rm -T outils gen-rdf \
  -s exercises/01-linkml/enterprise_architecture.yaml \
  exercises/01-linkml/data/portfolio-OK.yaml
```

**Q14.** Dans les triplets produits, identifiez : un triplet de classe (instance de...),
un triplet d'attribut (ex. criticité), et un triplet de référence entre deux applications.
À quoi correspond chacun des préfixes (`ea:`, `rdf:`, ...) ?

**Variante « maladies »** (`exercises/01-linkml/maladies/`) : même démarche, autre domaine.

---

## 5. Module 2 — OntoGPT (`exercises/02-ontogpt/`) — environ 90 minutes

**Clé API requise. Coût total estimé : ~0,03 €.**

Fichiers de travail :

- gabarit imbriqué : `exercises/02-ontogpt/enterprise_architecture_ontogpt.yaml`
- gabarit aplati : `exercises/02-ontogpt/enterprise_architecture_flat.yaml`
- corpus complet : `exercises/01-linkml/vertalis_audit.txt`
- mini-corpus (smoke test) : `exercises/01-linkml/mini_corpus.txt`

**Mécanisme SPIRES** : un premier appel LLM résume le document champ par champ ;
pour chaque objet d'une liste, un **sous-appel LLM** reçoit le fragment et remplit la
classe ; les valeurs d'énumération sont ancrées (grounding) ; le résultat est validé
puis tracé dans le texte source (spans). En une phrase : **le schéma devient le prompt** —
les descriptions des champs sont les instructions envoyées au LLM.

### 2.0 Voir le prompt sans payer

```bash
docker compose run --rm -T -e OPENAI_API_KEY=sk-test outils ontogpt -v extract \
  -t exercises/02-ontogpt/enterprise_architecture_ontogpt.yaml \
  -i exercises/01-linkml/vertalis_audit.txt \
  -m openai/gpt-6-luna --show-prompt --auto-prefix UNKNOWN \
  -o /work/output/prompt_test.yaml
```

Une fausse clé suffit : l'appel final échoue (normal), mais le prompt s'affiche.
Sans `-v`, `--show-prompt` n'affiche rien.

**Q15.** Repérez dans le prompt vos descriptions de champs. Comment influencent-elles
ce que le modèle est invité à faire ?

### 2.1 Smoke test sur le mini-corpus

```bash
docker compose run --rm -T -e OPENAI_API_KEY=$OPENAI_API_KEY \
  outils ontogpt extract \
  -t exercises/02-ontogpt/enterprise_architecture_ontogpt.yaml \
  -i exercises/01-linkml/mini_corpus.txt \
  -m openai/gpt-6-luna \
  --auto-prefix UNKNOWN \
  -o /work/output/smoke.yaml
```

(Variante PowerShell : `-e OPENAI_API_KEY=$env:OPENAI_API_KEY` et backticks `` ` `` en fin de ligne.)

**Q16.** Avant d'ouvrir le résultat, prédisez : quelles applications seront extraites ?
Quel support pour NovaStay ? Que vaudra `is_critical_flow` pour la dépendance vers DataHub ?

**Q17.** Ouvrez `work/output/smoke.yaml` et confrontez vos prédictions. Quelles sections
reconnaissez-vous (`raw_completion_output`, `extracted_object`, `named_entities`,
`validation`) ?

### 2.2 Premier essai : gpt-4o-mini (tentative 1)

```bash
docker compose run --rm -T -e OPENAI_API_KEY=$OPENAI_API_KEY \
  outils ontogpt extract \
  -t exercises/02-ontogpt/enterprise_architecture_ontogpt.yaml \
  -i exercises/01-linkml/vertalis_audit.txt \
  -m openai/gpt-4o-mini \
  --auto-prefix UNKNOWN \
  -o /work/output/ea_extracted_mini.yaml
```

**Q18.** L'extraction s'arrête-t-elle normalement ? Si non : quelle ligne du traceback
indique le champ en cause, et quelle valeur problématique le modèle a-t-il produite ?

**Q19.** Pourquoi une énumération protège-t-elle l'extraction là où un booléen natif la
fait planter ? (Lien avec la Q4 du module 1.)

### 2.3 Deuxième essai : gpt-4o-mini (tentative 2)

Relancez exactement la même commande, avec la sortie `/work/output/ea_extracted_mini_run2.yaml`.

**Q20.** Même erreur, erreur différente, ou succès ? Si l'erreur change, la pile
d'appels indique-t-elle le texte principal ou un sous-appel ?

### 2.4 Le cache : avant toute comparaison

OntoGPT garde un **cache disque** (`work/.litellm_cache/`) : un prompt identique rejoue
la réponse mémorisée, sans appel API. Videz-le **avant chaque comparaison** :

```bash
# macOS / Linux
rm -rf work/.litellm_cache
```
```powershell
# Windows / PowerShell
Remove-Item -Recurse -Force work/.litellm_cache -ErrorAction SilentlyContinue
```

**Q21.** Quand le cache est-il un avantage ? Quand devient-il un piège ? Votre extraction
précédente s'est-elle exécutée instantanément ? (`scripts/dump_cache.py` liste les
réponses mémorisées — coût nul.)

### 2.5 Extraction avec gpt-6-luna (run 1)

Cache vidé, relancez la commande du 2.2 avec `-m openai/gpt-6-luna` et la sortie
`/work/output/ea_extracted_luna.yaml`.

**Q22.** L'extraction aboutit-elle ? Remplissez la grille de contrôle :

| Contrôle | Attendu | Obtenu ? |
|---|---|---|
| Nombre d'applications | 12 (dont DataHub et FlowBus) | |
| StockFlow | DEPRECATED (obsolète, toujours en prod) | |
| LegacyOrder | RETIRED (retiré en 2025) | |
| Supply360 | PILOT + support MIXED | |
| DataLakehouse | UNDER_DEVELOPMENT, sans criticité | |
| NovaStay → DataHub | DATA + OUI | |
| PaymentBridge → CardShield | SOFTWARE_LICENSE | |
| ReportingHub | MEDIUM, collecte depuis BillingCore/StockFlow | |

**Q23.** Validez cette sortie avec le schéma LinkML du module 1 (commande 1.2).
Qu'obtenez-vous ?

### 2.6 Extraction avec gpt-6-luna (run 2)

Cache vidé **à nouveau**, même commande, sortie `/work/output/ea_extracted_luna_run2.yaml`.

**Q24.** Comparez avec le run 1 : `git diff --no-index work/output/ea_extracted_luna.yaml
work/output/ea_extracted_luna_run2.yaml`. Les différences touchent-elles seulement la
prose, ou aussi la structure (nombre d'applications, dépendances, valeurs d'énumération) ?

**Q25.** Avez-vous détecté une application absente du texte source ? Comment la vérifier
**sans relire tout le corpus** ?

### 2.7 Traçabilité : les spans

Chaque entité de `named_entities` porte des `original_spans` : couples `début:fin` de
positions de caractères dans le corpus (0-based, fin exclusive).

**Q26.** Vérifiez trois spans au hasard (comptez les caractères depuis le début de
`vertalis_audit.txt`). Tombez-vous sur le nom attendu ?

**Q27.** Une entité extraite n'a **aucun span** : laquelle, et qu'est-ce que cela prouve ?
(`scripts/check_spans.py` peut automatiser le contrôle ; lisez-le avant de l'utiliser.)

### 2.8 Variante : le gabarit aplati

Cache vidé, relancez l'extraction Luna avec
`-t exercises/02-ontogpt/enterprise_architecture_flat.yaml`.

**Q28.** Comparez la structure du résultat avec le gabarit imbriqué : qu'est-ce qui a
disparu, qu'est-ce qui est devenu une chaîne à convention (ex. `DataHub, DATA, OUI`) ?

**Q29.** Fiabilité d'extraction ou élégance de modélisation ? Argumentez pour et contre
chaque gabarit ; proposez un cas d'usage pour chacun. Pourquoi le gabarit utilise-t-il
des énumérations plutôt que des booléens ou des dates ?

### 2.9 Synthèse

| Critère | gpt-4o-mini | Luna run 1 | Luna run 2 | Gabarit aplati |
|---|---|---|---|---|
| Extraction achevée (sans crash) | | | | |
| Applications extraites / 12 | | | | |
| Pièges de statut corrects (sur 5) | | | | |
| Entités fantômes ou attributs inventés | | | | |
| Dépendances inversées | | | | |
| Coût estimé | | | | |

**Q30.** Aucun essai ne domine tous les critères. Quelle pratique professionnelle en
découle pour produire une base de connaissances fiable ? Décrivez votre protocole de
réconciliation en 4-5 étapes.

**Variante « maladies »** (`exercises/02-ontogpt/maladies/`) : même démarche, autre domaine.

Après le module : lisez `docs/known-failures/` — trois incidents réels de la préparation,
avec diagnostic et remède.

---

## 6. Module 3 — CurateGPT (`exercises/03-curategpt/`) — environ 45 minutes

**Clé API requise (coût faible).**

Construisez l'image, posez votre clé (section 2), puis :

```bash
docker compose run --rm -T curategpt curategpt index \
  -p /work/curategpt/db -c ea_apps -m all-MiniLM-L6-v2 \
  /work/exercises/03-curategpt/apps_seed.yaml

docker compose run --rm -T curategpt curategpt collections list -p /work/curategpt/db
docker compose run --rm -T curategpt curategpt search -p /work/curategpt/db -c ea_apps "<votre requête>"
docker compose run --rm -T curategpt curategpt ask -p /work/curategpt/db -c ea_apps -m gpt-4o-mini --show-references "<votre question>"
docker compose run --rm -T curategpt curategpt complete -p /work/curategpt/db -c ea_apps -m gpt-4o-mini -t yaml "<un nom d'application>"
```

Le jeu de données `apps_seed.yaml` contient quelques applications du fil rouge,
**un document YAML par objet** (séparés par `---`).

Les messages `posthog ... capture()`, l'avertissement Hugging Face et les `WARNING`
sur le nombre de résultats sont sans conséquence.

**Q31.** Que contient l'index après `collections list` ? Combien d'objets, avec quel
modèle d'embeddings ?

**Q32.** Formulez trois requêtes de nature différente (un nom exact, une description,
une relation entre applications). Comment sont classés les résultats ? Expliquez le
classement.

**Q33.** Posez une question à `ask`. La réponse est-elle exacte au vu des références
affichées ? Repérez un écart entre la réponse et les documents.

**Q34.** Lancez `complete` sur le nom d'une application **absente** de l'index. Ce qui
vient des documents voisins, et ce qui vient du savoir général du modèle : pouvez-vous
faire la différence ? Pouvez-vous vous y fier ?

**Q35.** Où `index`, `search` et `ask` relèvent-ils du RAG ? Où commence l'aide à la
construction d'une ontologie ?

**Q36.** Comparez la taille de l'image `ontological-curategpt:dev` avec celle du
module 1 (`docker images`). Expliquez l'écart : qu'est-ce qui pèse, et pourquoi ?

---

## 7. Module 4 — DRAGON-AI (`exercises/04-dragon-ai/`) — environ 20 minutes

Lecture guidée et discussion en séance : DRAGON-AI (complétion de définitions assistée
par les voisins ontologiques) est la même famille de mécanisme que `complete`, vu au
module 3. Aucune commande, aucune clé.

**Q37.** En quoi la complétion assistée par voisins diffère-t-elle du RAG du module 3 ?
Quels sont les risques et les atouts respectifs pour un curateur ?

---

## 8. Module 5 — OntoLearner (`exercises/05-ontolearner/`) — environ 30 minutes

**Aucune clé API nécessaire.** Démonstration commentée, puis un exercice court.
Construisez l'image : `docker compose build learner`.

```bash
docker compose run --rm -T learner python -c \
  "from ontolearner import Wine; o=Wine(); o.load(); print(o); d=o.extract(); print(d.term_typings[:3])"

docker compose run --rm -T learner sh -c \
  "python exercises/05-ontolearner/term_typing_wine.py 1 3 5 2>/dev/null | tee output/ontolearner_typage_wine.txt"
```

Le premier lancement télécharge les ontologies depuis Hugging Face (volume `hf_cache`).
Pour voir les erreurs éventuelles, retirez `2>/dev/null`.

**Q38.** Quelles sont les trois tâches d'apprentissage d'ontologie ? À quoi ressemble
une donnée de chacune ?

**Q39.** Lisez les résultats du typage : précision, rappel, F1 pour chaque `top_k`, et
pour la base naïve. Que faut-il pour que ces chiffres soient crédibles ?

**Q40.** Comment la taille de l'échantillon de test limite-t-elle ce que vous pouvez
conclure ? Que feriez-vous pour vérifier ces résultats ?

**Q41.** À quoi peut servir un outil de ce type dans un travail d'ingénierie
ontologique réel ?

---

## Notes techniques utiles

| Situation | Explication |
| --- | --- |
| Warnings `Line '...' does not contain a colon; ignoring` | Non fatals : le parseur ignore les lignes non conformes de la réponse LLM. |
| Sortie redirigée avec `>` | Chemin lu par **votre shell** : `work/output/...`. |
| Option `-o` ou `-d` d'un outil | Chemin lu **dans le conteneur** : `/work/output/...`. |
| Option `-T` de `docker compose run` | Désactive le pseudo-terminal — indispensable dès qu'on redirige ou scripte. |
| Fenêtre shell fermée | La clé API est oubliée : redéfinissez-la dans la nouvelle session. |
| Même résultat à chaque relance d'OntoGPT | Cache : supprimez `work/.litellm_cache`. |

## En cas de problème

| Symptôme | Piste |
| --- | --- |
| `docker compose` introuvable | utilisez `docker-compose` ou mettez Docker à jour |
| Fichier d'un exercice introuvable dans le conteneur | travaillez-vous depuis la racine du dépôt ? Les noms de dossiers sont en minuscules |
| `AuthenticationError` ou clé absente | la variable doit être définie **dans le terminal avant** `docker compose run` |
| Même résultat à chaque relance d'OntoGPT | le cache : supprimez `work/.litellm_cache` |
| Windows, Git Bash : chemins déformés | utilisez des chemins relatifs, sans `/` initial |
| Linux : fichiers de `work/` appartiennent à root | `sudo chown -R "$USER" work` après la séance |
| Le build échoue ou le PC rame | fermez les autres applications, vérifiez la mémoire allouée à Docker ; copiez la sortie complète pour l'enseignant |

Quand vous signalez un problème, donnez : votre système, la commande exacte et
**la sortie complète** (pas seulement la dernière ligne).

## Nettoyer l'espace après la séance

```bash
docker compose --profile local-llm down -v --rmi all --remove-orphans
docker builder prune -a -f
docker image prune -f
```

Cela supprime les conteneurs, volumes (index CurateGPT, caches) et images du projet.
Sous Windows, lancez ensuite `wsl --shutdown` pour rendre l'espace au système.
