# Fake News Detector

Outil de vérification d'informations : sélectionnez un texte dans Firefox et obtenez un verdict, une justification et les sources consultées. Il associe un modèle RoBERTa affiné, une recherche web et un LLM.

> **In English:** a fact-checking tool made of a Firefox extension, a Flask API, a fine-tuned RoBERTa classifier, web search and an LLM verdict with sources.

## Fonctionnalités

- **Extension Firefox :** clic droit sur un texte, puis « Vérifier cette affirmation ».
- **Verdict expliqué :** VRAI, FAUX ou INDÉTERMINÉ, avec une justification courte et les liens consultés.
- **Premier avis local :** un modèle RoBERTa affiné estime si le texte ressemble à une rumeur.
- **API REST :** le même service peut être appelé par une autre application.

## Fonctionnement

```mermaid
flowchart LR
    A["Texte sélectionné<br/>dans Firefox"] --> B["API Flask"]
    B --> C["RoBERTa affiné<br/>premier avis"]
    B --> D["Mots-clés"]
    D --> E["Recherche web<br/>Serper"]
    E --> F["Résumé des pages<br/>Mistral"]
    F --> G["Verdict<br/>Mistral"]
    C --> H["Résultat et sources"]
    G --> H
```

1. Les mots importants de l'affirmation sont extraits pour former la requête de recherche.
2. Les 5 premiers résultats sont lus, puis résumés par rapport à l'affirmation.
3. Le LLM rend un verdict fondé uniquement sur ces résumés. Sans preuve trouvée, le verdict est INDÉTERMINÉ.

L'avis de RoBERTa est affiché à titre indicatif et n'influence pas le verdict.

## Technologies

Python, PyTorch, Hugging Face Transformers, Flask, Beautiful Soup, Pandas, API Mistral, API Serper, JavaScript (WebExtension)

## Installation

**Prérequis :** Python 3.9 ou plus récent, Firefox, une clé [Serper](https://serper.dev) et une clé [Mistral](https://console.mistral.ai).

```bash
git clone https://github.com/Agarfield2/Fake_news_detector.git
cd Fake_news_detector
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\activate
pip install -r requirements.txt
```

Créez un fichier `.env` à la racine du projet. Il est ignoré par Git :

```ini
SERPER_API_KEY=votre_cle_serper
MISTRAL_API_KEY=votre_cle_mistral
```

## Utilisation

### 1. Lancer l'API

```bash
python verify-text-extension/verifier_api.py
```

L'API écoute sur `http://localhost:5000`.

### 2. Installer l'extension

Dans Firefox, ouvrez `about:addons`, cliquez sur la roue dentée, puis « Installer un module depuis un fichier ». Choisissez le fichier `.xpi` du dossier `verify-text-extension/`.

### 3. Vérifier un texte

Sélectionnez un texte sur une page, faites un clic droit, puis « Vérifier cette affirmation ». Le résultat s'ouvre dans un nouvel onglet.

Sans l'extension, en ligne de commande :

```bash
python advanced_verifier.py --claim "Le chocolat guérit la grippe."
```

## API

`POST /verify`

```json
{ "text": "Le chocolat guérit la grippe." }
```

Exemple de réponse :

```json
{
  "claim": "Le chocolat guérit la grippe.",
  "initial_prediction": { "label": "LABEL_1", "score": 0.95 },
  "verdict": "FAUX",
  "justification": "Explication du verdict.",
  "sources": [{ "title": "Titre de la page", "url": "https://exemple.com" }]
}
```

`LABEL_0` correspond à une non-rumeur, `LABEL_1` à une rumeur et `LABEL_2` à un cas indéterminé, presque absent des données d'entraînement. `initial_prediction` vaut `null` si le modèle local n'a pas été entraîné.

## Entraîner le modèle RoBERTa

Le modèle affiné n'est pas dans le dépôt. L'outil fonctionne sans lui, mais n'affiche alors pas de premier avis. Pour l'obtenir :

```bash
pip install accelerate
python train_bert.py       # crée roberta_rumor_model_final/
python predict.py          # test interactif
```

L'entraînement part de `roberta-base` et utilise des tweets du jeu de données [PHEME](https://figshare.com/articles/dataset/PHEME_dataset_for_Rumour_Detection_and_Veracity_Classification/6392078), avec 80 % des données pour l'entraînement et 20 % pour l'évaluation.

## Structure du projet

| Fichier | Rôle |
|---|---|
| `advanced_verifier.py` | Vérification complète : recherche, résumés et verdict |
| `verify-text-extension/` | Extension Firefox et API Flask |
| `optimize_query.py` | Extraction des mots-clés |
| `extract_tweets.py`, `preprocess.py` | Préparation des données PHEME |
| `train_bert.py`, `predict.py` | Entraînement et test de RoBERTa |
| `verify_web.py` | Premier prototype, avec des résultats simulés |

## Limites et pistes d'amélioration

- Le verdict dépend des pages trouvées et du LLM : il aide à vérifier, sans remplacer la lecture des sources.
- PHEME contient surtout des tweets en anglais, donc le premier avis est moins fiable en français.
- La fiabilité des sites n'est pas encore pondérée.

## Auteurs

Armand BEHAREL et Laure WARLOP, projet encadré par Florentin Thullier à l'Université du Québec à Chicoutimi (UQAC).

## Licence

[MIT](LICENSE)
