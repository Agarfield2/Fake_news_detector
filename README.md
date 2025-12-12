# Fake News Detector
Système complet de détection de fausses nouvelles incluant une API REST, une extension navigateur et un moteur IA de vérification automatique.

## 🚀 Fonctionnalités principales

### 🌐 Extension Navigateur (Mozilla Firefox)
- Vérification en un clic de n’importe quel texte sur une page
- Menu contextuel : clic droit → « Vérifier cette information »
- Scores de confiance + preuves trouvées
- Interface moderne et rapide

### 🔌 API REST (FastAPI)
- Endpoint `/api/verify` pour vérifier un texte
- Réponses JSON complètes
- Authentification par clé API
- Documentation Swagger intégrée (`/docs`)
- Support français

### 🧠 IA et Vérification Automatique
- Modèle RoBERTa finetuné pour la détection de rumeurs
- Optimisation NLP des requêtes de recherche
- Recherche Web via Serper.dev
- Mode local possible : Ollama / mais api mistral privilégier
- Extraction automatique d’évidences

---

## 📦 Prérequis

### Backend
- Python 3.9+
- Clé API Serper.dev
- Clé API Mistral (optionnel)
- Ollama (optionnel)

### Extension
- Node.js 16+
- Mozilla Firefox

---

## 🛠 Installation

### 1. Backend (API)

Cloner le dépôt :
```bash
git clone [URL_DU_REPO]
cd Fake_news_detector
```

Créer le fichier de configuration :
```bash
cp .env.example .env
```
(Modifiez `.env` pour mettre vos clés API)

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

## 🖥 Utilisation

### 📡 API — Vérifier un texte
Endpoint : `POST /api/verify`

Exemple de requête :
```json
{
  "text": "Votre texte à vérifier",
  "language": "fr"
}
```

Exemple de réponse :
```json
{
  "claim": "...",
  "verdict": "likely_true | uncertain | false",
  "confidence": 0.87,
  "evidence": []
}
```

### Extension
- Sélectionner du texte → clic droit → « Vérifier cette information »
- Ou cliquer sur l’icône de l’extension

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
- API protégée par clé API
- Données non stockées
- HTTPS recommandé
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
