# Fake News Detector
Système complet de détection de fausses nouvelles incluant une API REST, une extension navigateur et un modele NLP d'IA de vérification automatique.

## 🚀 Fonctionnalités principales

### 🌐 Extension Navigateur (Mozilla Firefox)
- Vérification en un clic de n’importe quel texte sur une page
- Menu contextuel : clic droit → « Vérifier cette information »
- Scores de confiance + preuves trouvées
- Interface moderne et rapide

### 🔌 API REST (Flask)
- Endpoint `/verify` pour vérifier un texte
- Réponses JSON complètes
- Support français

### 🧠 IA et Vérification Automatique
- Modèle RoBERTa finetuné pour la détection de rumeurs
- Optimisation NLP des requêtes de recherche
- Recherche Web via Serper.dev
- Mode local possible avec Ollama/Mistral (code présent mais nécessite configuration, par defaut utilise l'API de Mistral)
- Extraction automatique d'évidences depuis les sources

---

## 📦 Prérequis

### Backend
- Python 3.9+
- Clé API Serper.dev
- Clé API Mistral (optionnel)
- Ollama (optionnel)

### Extension
- Mozilla Firefox

---

## 🛠 Installation

### 1. Backend (API)

Cloner le dépôt :
```bash
git clone https://github.com/Agarfield2/Fake_news_detector
cd Fake_news_detector
```

Créer l’environnement virtuel :
```bash
python -m venv venv
```

Activer :
- Windows : `./venv/Scripts/activate`
- macOS/Linux : `source venv/bin/activate`

Installer les dépendances :
```bash
pip install -r requirements.txt
```

Lancer le serveur :
```bash
python api_server.py
```
L’API sera disponible sur : `http://localhost:8000`
Documentation Swagger : `http://localhost:8000/docs`

---

### 2. Installation de l’Extension Navigateur

```bash
cd extension
npm install
```

Build production :
```bash
npm run build
```

Mode développement :
```bash
npm run dev
```

Installation dans Chrome :
1. Ouvrir `chrome://extensions/`
2. Activer « Mode développeur »
3. Cliquer « Charger l’extension non empaquetée »
4. Sélectionner le dossier `dist/`

---
### 🔑 3. Configuration des clés API

Certaines fonctionnalités du projet (recherche web, analyse IA avancée…) nécessitent des clés API.  
Il existe deux façons de les configurer : **via PowerShell** ou **via un fichier `.env`**.

---

#### 1. Option PowerShell (Windows)

Dans PowerShell, définis les variables d’environnement avant de lancer l’application :

```powershell
$env:SERPER_API_KEY = "votre_cle_serper_ici"
$env:MISTRAL_API_KEY = "votre_cle_mistral_ici"  # optionnel
```

Puis lance ton script Python ou le serveur :

```powershell
python api_server.py
```

Tu peux vérifier que les clés sont bien visibles :

```powershell
python -c "import os; print('SERPER_API_KEY =', os.getenv('SERPER_API_KEY'))"
python -c "import os; print('MISTRAL_API_KEY =', os.getenv('MISTRAL_API_KEY'))"
```

---

#### 2. Option fichier `.env`

1. Crée un fichier `.env` à la racine du projet.
2. Ajoute tes clés :

```env
SERPER_API_KEY="votre_cle_serper_ici"
MISTRAL_API_KEY="votre_cle_mistral_ici"
```

---

#### ✅ Vérification

Si les clés s’affichent correctement, la configuration est terminée et ton application pourra accéder aux API Serper.dev et Mistral.


---

## 🖥 Utilisation

### 📡 API — Vérifier un texte
Endpoint : `POST /verify`

Exemple de requête :
```json
{
  "text": "Votre texte à vérifier"
}
```

Exemple de réponse :
```json
{
  "claim": "Le texte à vérifier...",
  "initial_prediction": {
    "label": "non-rumour | unclear | rumour",
    "score": 0.95
  },
  "verdict": "VRAI | FAUX | INDÉTERMINÉ",
  "justification": "Explication détaillée du verdict...",
  "sources": [
    {
      "title": "Titre de la source",
      "url": "[https://exemple.com](https://exemple.com)"
    }
  ]
}
```

### Extension
- Sélectionner du texte → clic droit → « Vérifier cette information »

---

## 🏗 Architecture du Projet
```
Fake_news_detector/
├── verify_web.py
├── verify-text-extension/
│   ├── verifier_api.py
│   ├── result.js
│   ├── result.html
│   ├── manifest.json
│   ├── factcheck-extension@example.com.xpi
│   └── background.js
├── optimize_query.py
├── extract_tweets.py
├── roberta_rumor_model_final/
├── bert_rumor_model_final/
└── pheme_tweets_features.csv

```

---

## 🔒 Sécurité
- Données non stockées
- L’extension ne collecte aucune donnée

---

## 🚀 Déploiement

### API :
```bash
python .\verify-text-extension\verifier_api.py
```

### Extension (Mozilla Firefox)
L’extension est déjà packagée et approuvée par Firefox.


#### Installation :
1. Ouvrir Firefox
2. Aller dans `about:addons`
3. Cliquer sur l’icône ⚙️ → « Installer un module complémentaire depuis un fichier… »
4. Sélectionner le fichier suivant :
```
Fake_news_detector/verify-text-extension/factcheck-extension@example.com.xpi
```
5. Valider l’installation


L’extension sera immédiatement disponible dans votre barre d’outils.

## 👥 Crédits
### Développeurs
- Armand BEHAREL
- Laure WARLOP
### Remerciements
- Toutes les bibliothèques listées dans [requirements.txt]
- Modèle RoBERTa pour la détection de fausses informations
- Mozilla Firefox pour la plateforme d'extensions
- Projet [PHEME_veracity](https://figshare.com/articles/dataset/PHEME_dataset_for_Rumour_Detection_and_Veracity_Classification/6392078) pour le jeu de données d'entraînement
- Florentin Thullier (UQAC) pour l'encadrement du projet