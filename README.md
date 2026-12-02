# Ontological AI Training Lab

Journée d'introduction aux LLM en ingénierie ontologique. Vous allez utiliser
quatre outils, chacun dans son propre conteneur Docker :

| Module | Outil | Ce que vous faites | Dossier |
| --- | --- | --- | --- |
| 1 | **LinkML** | modéliser, générer OWL / SHACL / JSON Schema, valider | `exercises/01-linkml` |
| 2 | **OntoGPT** | extraire des données structurées d'un texte avec un LLM, guidé par un schéma | `exercises/02-ontogpt` |
| 3 | **CurateGPT** | indexer, rechercher, interroger (RAG), compléter | `exercises/03-curategpt` |
| 4 | **DRAGON-AI** | lire et discuter | `exercises/04-dragon-ai` |
| 5 | **OntoLearner** | découvrir l'apprentissage d'ontologie, évaluer avec esprit critique | `exercises/05-ontolearner` |

Le fil rouge est un audit d'architecture d'entreprise (société fictive « Vertalis »).
Un échauffement optionnel sur des maladies est fourni dans `exercises/01-linkml/maladies`
et `exercises/02-ontogpt/maladies`.

Les énoncés détaillés sont donnés en séance. Ce dépôt contient les outils, les
données et les commandes de départ. **Les réponses ne sont pas dans le dépôt :**
la consigne est de formuler les vôtres et de les justifier.

## Contenu du dépôt

```
ontological-ai-training-lab/
├─ README.md                  # démarrage élève (Windows, macOS, Linux)
├─ Dockerfile                 # LinkML + OntoGPT + Jupyter
├─ Dockerfile.curategpt       # CurateGPT + DRAGON-AI
├─ Dockerfile.learner         # OntoLearner
├─ docker-compose.yml
├─ .gitignore  .dockerignore  .gitattributes
├─ .github/workflows/build-images.yml   # build amd64 + arm64
├─ environments/.env.alone    # aucun secret
├─ work/                      # espace de travail monté dans /work ; output/ ignoré par git
├─ exercises/
│   ├─ 01-linkml/             # enterprise_architecture.yaml, vertalis_audit.txt, data/, maladies/
│   ├─ 02-ontogpt/            # enterprise_architecture_ontogpt.yaml, maladies/
│   ├─ 03-curategpt/  
│   ├─ 04-dragon-ai/  
│   ├─ 05-ontolearner/  
│   ├─ 06-evaluation/
├─ datasets/  config/
├─ scripts/                   # scripts utilitaires (ex. dump_cache.py)    
└─ docs/                      # documentation, musée des défaillances
```

**Corpus d'étude** : audit fictif du patrimoine applicatif du Groupe Vertalis (applications, dépendances, statuts, criticités, supports, processus métier).

---

## 1. Avant la séance

### Ce qu'il vous faut

- **Docker Desktop** (Windows ou macOS) ou **Docker Engine + plugin Compose** (Linux).
  Vérifiez : `docker --version` et `docker compose version`.
- **Git**.
- De la place sur le disque : prévoyez **environ 10 Go libres** pour les trois
  images et leurs caches (valeur mesurée par l'enseignant : 3,4 Go + 2,7 Go + 2,1 Go
  pour les images, plus les caches). Une connexion Internet est nécessaire au premier lancement.
- Une **clé API OpenAI personnelle** (budget conseillé : moins de 4 €). Seuls les
  modules OntoGPT et CurateGPT (`ask`, `complete`) l'utilisent.
- Au moins **8 Go de RAM** pour Docker. Sous Windows et macOS, réglez-les dans les
  paramètres de Docker Desktop si nécessaire.
  
  

### Récupérer le dépôt

```bash
git clone <URL-du-dépôt> ontological-ai-training-lab
cd ontological-ai-training-lab
```

Travaillez toujours **depuis la racine du dépôt**.

### Construire les images

Ne construisez que ce dont vous avez besoin, au moment où vous en avez besoin. 
Les constructions d'image seront à faire pendant le module concerné.

```bash
docker compose build outils        # modules 1 et 2 (LinkML, OntoGPT)
docker compose build curategpt     # module 3 (CurateGPT)
docker compose build learner       # module 5 (OntoLearner)
```

Chaque build prend 10 à 20 minutes la première fois. Lancez-les **avant** la séance
si possible. Sur un Mac Apple Silicon (arm64), signalez à l'enseignant toute erreur
de build, en copiant la sortie complète.


## 2. La clé API

La clé n'est **jamais écrite dans un fichier** du dépôt : elle passe par la
variable d'environnement de votre terminal. Ne la collez jamais dans un fichier
suivi par git.

| Système | Commande (à lancer dans le terminal que vous utiliserez ensuite) |
| --- | --- |
| macOS / Linux | `export OPENAI_API_KEY="sk-..."` |
| Windows PowerShell | `$env:OPENAI_API_KEY = "sk-..."` |

La variable disparaît quand vous fermez le terminal : redéfinissez-la dans chaque
nouvelle fenêtre. Pour vérifier qu'un conteneur la voit **sans l'afficher** :

```bash
docker compose run --rm -T outils python -c "import os; print(len(os.environ.get('OPENAI_API_KEY','')))"
```

Un nombre supérieur à 0 signifie qu'elle est transmise.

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

L'option `-T` désactive le terminal interactif : indispensable pour rediriger
la sortie ou copier le résultat.

### Où écrire ?

| Dossier dans le conteneur | Sur votre machine | Droits |
| --- | --- | --- |
| `/work/exercises` | `exercises/` | lecture seule |
| `/work/datasets` | `datasets/` | lecture seule |
| `/work/scripts` | `scripts/` | lecture seule |
| `/work/output` | `work/output/` | **écriture** : mettez-y vos sorties |

`exercises/` est en lecture seule : les sorties vont dans `output/`.
Dans les commandes, utilisez des **chemins relatifs** (`output/mon_fichier.yaml`).

### Garder vos résultats

Créez un fichier `work/notes.md` et notez-y, module par module : la commande,
ce que vous avez observé, et **votre interprétation**. C'est lui qui servira à la restitution.

---

## 4. Les modules

Pour chaque module, vous trouverez les commandes de départ et des questions.
Répondez par écrit dans vos notes.

### Exercice 01 — LinkML : modéliser un schéma, le valider, le déployer

**Durée : ~60 min. Aucune clé API nécessaire.**

Fichier de travail : `exercises/01-linkml/enterprise_architecture.yaml`.

Toutes les commandes s'exécutent via le service `outils`. Le répertoire de travail du
conteneur est `/work`, qui correspond au dossier `work/` local.

#### Première construction

```bash
docker compose build outils
```

> **Vérifier** : le build se termine et une assertion embarquée valide la compatibilité
> litellm/ontogpt. Combien de temps prend le build ? Notez la taille de l'image
> (`docker images ontological-ai-lab:dev`) — nous la comparerons plus tard à celle de CurateGPT.
---

Fichiers : le schéma `enterprise_architecture.yaml`, des données dans `data/`,
et les échauffements dans `maladies/`.
#### Poser la clé API (une fois par session shell)

**macOS / bash :**
```bash
export OPENAI_API_KEY="sk-..."
```

**Windows / PowerShell :**
```powershell
$env:OPENAI_API_KEY = "sk-..."
```

> **Vérifier** : `echo $OPENAI_API_KEY` (bash) ou `$env:OPENAI_API_KEY.Substring(0,8)` (PowerShell)
> affiche le début de la clé. Pourquoi n'écrit-on jamais la clé dans un fichier du projet ?

#### 1.1 Valider le schéma

```bash
docker compose run --rm outils linkml-validate exercises/01-linkml/enterprise_architecture.yaml
```

#### 1.2 Valider des données contre le schéma
La commande 1 répond à « mon schéma est-il bien formé ? », la commande 2 à « mes données sont-elles conformes à mon schéma ? ».
Essayez les trois fichiers dans /exercises/01-linkml/data
Commandes de départ (à adapter aux noms de fichiers) :
```bash
docker compose run --rm -T outils linkml-validate -s exercises/01-linkml/enterprise_architecture.yaml -C Portfolio exercises/01-linkml/data/<fichier>.yaml
```
> **Nota Bene** -C Portfolio (= --target-class Portfolio) désigne la classe du schéma à utiliser comme point d'entrée de la validation
> c'est-à-dire la classe sous laquelle le validateur va interpréter les données du fichier.

#### 1.2bis même exercice avec schéma personnes
```bash
docker compose run --rm -T outils linkml-validate \
  -s exercises/01-linkml/personnes.yaml \
  -C CollectionPersonnes \
  exercises/01-linkml/data/personnes_data.yaml
```


**Questions :**

1. Quelles classes, énumérations et champs obligatoires le schéma définit-il ? Comment sont-ils traduits en OWL et en SHACL ?
2  Qu'est-ce qu'une énumération (`ApplicationStatus`, `CriticalityLevel`...) apporte par rapport à un simple champ texte ?
2. Validez les fichiers du dossier `data/`. Quels sont ceux qui sont acceptés, lesquels sont refusés, et pourquoi ?
3. Une donnée peut être valide pour le validateur et pourtant incohérente. Trouvez un exemple dans les données, puis proposez un moyen de la détecter (un script `scripts/check_refs.py` est fourni, lisez-le).

#### 1.3 Générer la classe Python

```bash
docker compose run --rm -T outils gen-python exercises/01-linkml/enterprise_architecture.yaml > work/output/ea_schema.py
```

> **Questions**
> 4. Ouvrez `work/output/ea_schema.py` : retrouvez-y vos classes et vos énumérations.
>    Que signifie « le schéma comme source unique de vérité » ?
> 5. Pourquoi la redirection `>` est-elle interprétée par votre shell et pas par le conteneur ?

#### 1.4 Trois projections "standards externes"

```bash
docker compose run --rm -T outils gen-owl        exercises/01-linkml/enterprise_architecture.yaml
docker compose run --rm -T outils gen-shacl      exercises/01-linkml/enterprise_architecture.yaml
docker compose run --rm -T outils gen-json-schema exercises/01-linkml/enterprise_architecture.yaml
```

#### 1.5 Générer le contexte JSON-LD

```bash
docker compose run --rm -T outils gen-jsonld-context exercises/01-linkml/enterprise_architecture.yaml > work/output/ea.context.jsonld
```

> **Questions**
> 6. Que fait le préfixe `ea:` dans le contexte généré ? À quoi servent les préfixes
>    dans un écosystème sémantique ?


#### 1.6 Générer la documentation

```bash
docker compose run --rm -T outils gen-doc exercises/01-linkml/enterprise_architecture.yaml -d /work/output/ea_docs
```

> **Questions**
> 7. Ouvrez `work/output/ea_docs/index.md` puis la page d'une classe. La documentation
>    est-elle synchronisée avec les descriptions du schéma ?
> 8. Que se passerait-il si vous lanciez cette commande avec `-d work/output/ea_docs`
>    (chemin relatif) au lieu de `-d /work/output/ea_docs` ? Essayez, observez
>    l'arborescence obtenue, puis nettoyez.

### 1.7 Conversion vers RDF
>**Nota Bene** gen-rdf transforme les données (des instances) en graphe RDF/Turtle, pas le schéma. 
> Appliqué à notre schéma seul, il ne produira que la partie métadonnées (le petit squelette RDF généré à partir des en-têtes du schéma — id, name, etc.). 
> Pour générer du RDF utile — les applications Vertalis en triplets — il faut lui fournir un fichier de données
##### Usage complet : schéma + données → instance RDF Turtle
```bash
docker compose run --rm -T outils gen-rdf \
  -s exercises/01-linkml/enterprise_architecture.yaml \
  exercises/01-linkml/data/portfolio-OK.yaml
```


### Module 2 · OntoGPT (`exercises/02-ontogpt`)


**Durée : ~90 min. Clé API requise (coût total estimé : ~0,03 €).**

Fichiers de travail :
- gabarit imbriqué : `exercises/02-ontogpt/enterprise_architecture_ontogpt.yaml`
- gabarit aplati : `exercises/02-ontogpt/enterprise_architecture_flat.yaml`
- corpus complet : `exercises/01-linkml/vertalis_audit.txt`
- mini-corpus (smoke test) : `exercises/01-linkml/mini_corpus.txt`

**Rappel du mécanisme SPIRES** : un premier appel LLM résume le document champ par champ ;
pour chaque objet d'une liste, un sous-appel LLM reçoit le fragment et remplit la classe ;
les valeurs d'énumération sont ancrées (grounded) ; le résultat est validé puis tracé
dans le texte source (spans).

Principe : le **schéma devient le prompt**. Les descriptions des champs sont les
instructions envoyées au LLM.

Commandes de départ :
#### 2.0 Voir le prompt sans payer
```bash
# Voir le prompt sans payer (une fausse clé suffit : l'appel final échoue, c'est normal)
docker compose run --rm -T -e OPENAI_API_KEY=sk-test outils ontogpt -v extract -t exercises/02-ontogpt/enterprise_architecture_ontogpt.yaml -i exercises/01-linkml/vertalis_audit.txt -m openai/gpt-6-luna --show-prompt --auto-prefix UNKNOWN -o output/prompt_test.yaml
```
Notes pratiques :

- Sans l'option `-v`, `--show-prompt` n'affiche rien.
- OntoGPT garde un **cache disque** (`work/.litellm_cache`) : une relance rejoue la même réponse. Supprimez-le avant de comparer deux modèles ou deux gabarits.
- Sous Windows PowerShell, `rm -rf` n'existe pas : utilisez `Remove-Item -Recurse -Force work\.litellm_cache`.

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

(variante PowerShell : `-e OPENAI_API_KEY=$env:OPENAI_API_KEY` et backticks `` ` `` en fin de ligne)

> **Questions**
> 1. Avant d'ouvrir le résultat, faites vos prédictions : quelles applications seront
>    extraites ? Quel support pour NovaStay ? Que vaudra `is_critical_flow` pour la
>    dépendance vers DataHub ?
> 2. Ouvrez `work/output/smoke.yaml` et confrontez vos prédictions. Quelles sections
>    du fichier reconnaissez-vous (raw_completion_output, extracted_object,
>    named_entities, validation) ?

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

> **Questions**
> 3. L'extraction s'arrête-t-elle normalement ? Si une erreur apparaît, quelle ligne
>    du traceback indique le champ en cause, et quelle valeur problématique le modèle
>    a-t-il produite ?
> 4. Pourquoi une énumération protège-t-elle l'extraction là où un booléen natif la
>    fait planter ? (Faites le lien avec l'exercice 01, question 2.)

#### 2.3 Deuxième essai : gpt-4o-mini (tentative 2)

Relancez exactement la même commande (autre nom de sortie : `..._mini_run2.yaml`).

> **Questions**
> 5. Obtenez-vous la même erreur qu'en 2.1, une erreur différente, ou un succès ?
>    Si l'erreur change, regardez la pile d'appels : se produit-elle dans le texte
>    principal ou dans un sous-appel ?
> 6. (Facultatif) Relancez avec la verbosité maximale — `ontogpt -vvv extract ...` —
>    et journalisez la sortie : pouvez-vous retrouver la réponse du modèle qui a
>    déclenché l'erreur ?
> 7. Deux remèdes existent : changer de modèle, ou changer de gabarit. Quels sont,
>    d'après vous, les avantages et inconvénients de chacun ?

#### 2.4 Le cache : avant toute comparaison

OntoGPT met en cache disque (`work/.litellm_cache/`) chaque réponse LLM. Un prompt
identique rejoue la réponse mise en cache, sans appel API.

```bash
# macOS
rm -rf work/.litellm_cache
```
```powershell
# Windows / PowerShell
Remove-Item -Recurse -Force work/.litellm_cache -ErrorAction SilentlyContinue
```

> **Questions**
> 8. Quand le cache est-il un avantage ? Quand devient-il un piège ?
> 9. Votre extraction précédente s'est exécutée instantanément ? Vérifiez la présence
>    du cache (`scripts/dump_cache.py` liste les réponses mémorisées — coût nul).

#### 2.5 Extraction avec gpt-6-luna (run 1)

Cache vidé, relancez la commande du 2.1 avec `-m openai/gpt-6-luna` et la sortie
`/work/output/ea_extracted_luna.yaml`.

> **Questions**
> 10. L'extraction aboutit-elle ? Ouvrez le YAML et remplissez la grille de contrôle :
>
> | Contrôle | Attendu | Obtenu ? |
> |---|---|---|
> | Nombre d'applications | 12 (dont DataHub et FlowBus) | |
> | StockFlow | DEPRECATED (obsolète, toujours en prod) | |
> | LegacyOrder | RETIRED (retiré en 2025) | |
> | Supply360 | PILOT + support MIXED | |
> | DataLakehouse | UNDER_DEVELOPMENT, sans criticité | |
> | NovaStay → DataHub | DATA + OUI | |
> | PaymentBridge → CardShield | SOFTWARE_LICENSE | |
> | ReportingHub | MEDIUM, collecte depuis BillingCore/StockFlow | |

#### 2.6 Extraction avec gpt-6-luna (run 2)

Cache vidé **à nouveau**, même commande, sortie `/work/output/ea_extracted_luna_run2.yaml`.

> **Questions**
> 11. Comparez avec le run 1 (`git diff --no-index work/output/ea_extracted_luna.yaml
>     work/output/ea_extracted_luna_run2.yaml`). Les différences touchent-elles
>     seulement la prose, ou aussi la structure (nombre d'applications, dépendances,
>     valeurs d'énumération) ?
> 12. Avez-vous détecté une application qui n'existe pas dans le texte source ?
>     Comment le vérifier **sans relire tout le corpus** ?

#### 2.7 Traçabilité : les spans

Chaque entité de `named_entities` porte des `original_spans` : couples `début:fin`
de positions de caractères dans le corpus (0-based, fin exclusive).

> **Questions**
> 13. Vérifiez trois spans au hasard : comptez les caractères depuis le début de
>     `vertalis_audit.txt`. Tombez-vous sur le nom attendu ?
> 14. Une entité extraite n'a **aucun span** : laquelle, et qu'est-ce que cela prouve ?

#### 2.8 Variante : le gabarit aplati

Cache vidé, relancez l'extraction Luna avec
`-t exercises/02-ontogpt/enterprise_architecture_flat.yaml`.

> **Questions**
> 15. Comparez la structure du résultat avec celle du gabarit imbriqué : qu'est-ce
>     qui a disparu, qu'est-ce qui est devenu une chaîne de caractères à convention
>     (par exemple `DataHub, DATA, OUI`) ?
> 16. Extraction : fiabilité ou élégance de modélisation ? Argumentez pour et contre
>     chaque gabarit, et proposez un cas d'usage pour chacun.

#### 2.9 Synthèse de comparaison

Remplissez le tableau final avec vos propres mesures :

| Critère | gpt-4o-mini | Luna run 1 | Luna run 2 | Gabarit aplati |
|---|---|---|---|---|
| Extraction achevée (sans crash) | | | | |
| Applications extraites / 12 | | | | |
| Pièges de statut corrects (sur 5) | | | | |
| Entités fantômes ou attributs inventés | | | | |
| Dépendances inversées | | | | |
| Coût estimé | | | | |

> **Question de synthèse**
> 17. Aucun essai ne domine tous les critères. Quelle pratique professionnelle en
>     découle pour produire une base de connaissances fiable à partir d'un corpus ?
>     Décrivez votre protocole de réconciliation en 4-5 étapes.

---

## Notes techniques utiles

| Situation | Explication |
|---|---|
| Warnings `Line '...' does not contain a colon; ignoring` | Non fatals : le parseur ignore les lignes non conformes de la réponse LLM. |
| Sortie redirigée avec `>` | Le chemin est lu par **votre** shell : `work/output/...` est correct. |
| Option `-o` ou `-d` | Le chemin est lu **dans le conteneur** : utilisez `/work/output/...`. |
| Option `-T` de `docker compose run` | Désactive le TTY — indispensable dès qu'on redirige ou scripte. |
| Fenêtre shell fermée | La clé API est oubliée : il faut la redéfinir dans la nouvelle session. |

## Documentation des défaillances

Les trois incidents rencontrés pendant la préparation (crash booléen, champ vide dans
un sous-appel, application fantôme) sont documentés avec diagnostic et remède dans
`docs/known-failures/`. Lisez-les **après** avoir terminé l'exercice 02.

Questions à redispatcher au bon endroit:

1. Repérez dans le prompt vos descriptions de champs. Comment influencent-elles le résultat ?
2. Comparez le texte source et la sortie : combien d'applications attendez-vous ? Combien en trouvez-vous ? Quelles erreurs voyez-vous (valeurs, énumérations, dépendances, éléments inventés) ?
3. Pourquoi le gabarit utilise-t-il des énumérations plutôt que des booléens ou des dates ?
4. Que se passe-t-il si vous relancez l'extraction sans vider le cache ? Qu'est-ce que cela change pour mesurer la variabilité d'un modèle ?
5. Comment vérifier qu'une application extraite est bien dans le texte (les « spans » de la sortie, `scripts/check_spans.py`) ? Lisez le script avant de l'utiliser.
6. Validez la sortie avec le schéma LinkML du module 1. Qu'obtenez-vous ?

**Variante « maladies »** : `exercises/02-ontogpt/maladies` (même démarche, autre domaine).

### Module 3 · CurateGPT (`exercises/03-curategpt`)

Le jeu de données `apps_seed.yaml` contient quelques applications, **un document YAML par objet** (séparés par `---`).

Avant de commencer : `docker compose build curategpt`, puis définissez votre clé API.

```bash
docker compose run --rm -T curategpt curategpt index -p /work/curategpt/db -c ea_apps -m all-MiniLM-L6-v2 /work/exercises/03-curategpt/apps_seed.yaml
docker compose run --rm -T curategpt curategpt collections list -p /work/curategpt/db
docker compose run --rm -T curategpt curategpt search -p /work/curategpt/db -c ea_apps "<votre requête>"
docker compose run --rm -T curategpt curategpt ask -p /work/curategpt/db -c ea_apps -m gpt-4o-mini --show-references "<votre question>"
docker compose run --rm -T curategpt curategpt complete -p /work/curategpt/db -c ea_apps -m gpt-4o-mini -t yaml "<un nom d'application>"
```
Exemple de requête docker compose run --rm -T curategpt curategpt search -p /work/curategpt/db -c ea_apps "application remplacée par Supply360"
Les messages `posthog ... capture()`, l'avertissement Hugging Face et les `WARNING` sur le nombre de résultats sont sans conséquence.

Questions :

1. Que contient l'index après `collections list` ? Combien d'objets, avec quel modèle d'embeddings ?
2. Formulez trois requêtes de recherche de nature différente (un nom exact, une description, une relation entre applications). Comment sont classés les résultats ? Comment l'expliquez-vous ?
3. Posez une question à `ask`. La réponse est-elle exacte au vu des références affichées ? Repérez un écart entre la réponse et les documents.
4. Lancez `complete` sur le nom d'une application absente de l'index. Qu'est-ce qui vient des documents voisins, et qu'est-ce qui vient du savoir général du modèle ? Pouvez-vous vous y fier ?
5. Où `index`, `search` et `ask` relèvent-ils du RAG ? Où commence l'aide à la construction d'une ontologie ?

#### Module 4 · DRAGON-AI (`exercises/04-dragon-ai`)

Lecture et discussion en séance. Aucune commande, aucune clé.

#### Module 5 · OntoLearner (`exercises/05-ontolearner`)

Démonstration commentée, puis un exercice court. Aucune clé API nécessaire.

```bash
docker compose run --rm -T learner python -c "from ontolearner import Wine; o=Wine(); o.load(); print(o); d=o.extract(); print(d.term_typings[:3])"
docker compose run --rm -T learner sh -c "python exercises/05-ontolearner/term_typing_wine.py 1 3 5 2>/dev/null | tee output/ontolearner_typage_wine.txt"
```

Le premier lancement télécharge les ontologies depuis Hugging Face (volume `hf_cache`).
Pour voir les erreurs éventuelles, retirez `2>/dev/null`.

Questions :

1. Quelles sont les trois tâches d'apprentissage d'ontologie ? À quoi ressemble une donnée de chacune ?
2. Lisez les résultats du typage : précision, rappel, F1 pour chaque `top_k`, et pour la base naïve. Que faut-il pour que ces chiffres soient crédibles ?
3. Comment la taille de l'échantillon de test limite-t-elle ce que vous pouvez conclure ? Que feriez-vous pour la vérifier ?
4. À quoi peut servir un outil de ce type dans un travail d'ingénierie ontologique réel ?

---

## 5. En cas de problème

| Symptôme | Piste |
| --- | --- |
| `docker compose` introuvable | utilisez `docker-compose` ou mettez Docker à jour |
| Le fichier d'un exercice est introuvable dans le conteneur | travaillez-vous depuis la racine du dépôt ? Les noms de dossiers sont en minuscules |
| `AuthenticationError` ou clé absente | la variable doit être définie **dans le terminal avant** `docker compose run` |
| Même résultat à chaque relance d'OntoGPT | le cache : supprimez `work/.litellm_cache` |
| Windows, Git Bash : chemins déformés | utilisez des chemins relatifs, sans `/` initial |
| Linux : fichiers de `work/` appartiennent à root | `sudo chown -R "$USER" work` après la séance |
| Le build échoue ou le PC rame | fermez les autres applications, vérifiez la mémoire allouée à Docker ; copiez la sortie complète pour l'enseignant |

Quand vous signalez un problème, donnez : votre système, la commande exacte et
**la sortie complète** (pas seulement la dernière ligne).

## 6. Nettoyer l'espace après la séance

```bash
docker compose --profile local-llm down -v --rmi all --remove-orphans
docker builder prune -a -f
docker image prune -f
```

Cela supprime les conteneurs, volumes (index CurateGPT, caches) et images du projet.
Sous Windows, lancez ensuite `wsl --shutdown` pour rendre l'espace au système.