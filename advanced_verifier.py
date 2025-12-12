import os
import requests
import argparse
from transformers import pipeline
from bs4 import BeautifulSoup # Pour extraire le texte du HTML
import sys
import io
import locale
import json
from dotenv import load_dotenv
from optimize_query import optimize_query


def log(*args, **kwargs):
    """Affiche les messages de debug sur stderr pour ne pas polluer la sortie JSON."""
    print(*args, file=sys.stderr, **kwargs)


# Forcer l'encodage UTF-8 pour la sortie standard
if sys.stdout.encoding != 'utf-8':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
if sys.stderr.encoding != 'utf-8':
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

# SERPER_API_KEY = "89911644dbb15e44c012173059a6d048c1c20f02"
# MISTRAL_API_KEY = "KaruWUC7c82TfIzdH3tXzoJj3kFYzggZ"

LOCAL_MODEL_PATH = "./roberta_rumor_model_final"
try:
    local_classifier = pipeline("text-classification", model=LOCAL_MODEL_PATH)
    log("Modèle de classification local chargé avec succès.")
except Exception:
    local_classifier = None
    log("Avertissement : Le modèle local n'a pas été trouvé.")

# --- MODULES DU SYSTÈME ---


def search_web_for_evidence(query: str, site_filter: str = "") -> list:
    """
    Effectue une VRAIE recherche web en utilisant l'API de Serper.dev (alternative à Google).
    Retourne une liste de dictionnaires contenant le titre, le lien et le snippet.
    """
    log(f'\n🔎 [WEB] Recherche de preuves pour : "{query}"')
    
    # Debug: Check if API key is set
    if not SERPER_API_KEY or SERPER_API_KEY == "YOUR_API_KEY_HERE":
        log("❌ ERREUR : Aucune clé API Serper.dev n'a été fournie.")
        log("   Veuillez configurer votre clé API avec l'argument --serper-api-key")
        return []
    
    url = "https://google.serper.dev/search"
    payload = {
        "q": query + (f" site:{site_filter}" if site_filter else ""),
        "num": 5,  # Demandons 5 résultats pour avoir plus de contexte
        "gl": "us",  # Pays : États-Unis
        "hl": "en"   # Langue : Anglais
    }
    
    headers = {
        'X-API-KEY': SERPER_API_KEY,
        'Content-Type': 'application/json'
    }

    try:
        log(f"   Envoi de la requête à l'API Serper.dev...")
        response = requests.post(url, json=payload, headers=headers, timeout=10)
        
        # Debug: Print the status code and response for troubleshooting
        log(f"   Statut de la réponse : {response.status_code}")
        
        if response.status_code == 403:
            log("❌ ERREUR 403 - Accès refusé. Vérifiez que :")
            log("   1. Votre clé API Serper.dev est correcte")
            log("   2. Votre compte est actif et dispose de crédits")
            log(f"   3. La clé utilisée commence par : {SERPER_API_KEY[:8]}...")
            return []
            
        response.raise_for_status()  # Lève une exception pour les autres erreurs HTTP
        
        results = response.json().get("organic", [])
        log(f"   {len(results)} résultats trouvés")
        
        # Formater les résultats pour ne garder que l'essentiel
        formatted_results = []
        for i, r in enumerate(results[:5], 1):  # Limiter à 5 résultats
            formatted_results.append({
                "title": r.get("title", "Sans titre"),
                "url": r.get("link", ""),
                "snippet": r.get("snippet", "Aucun extrait disponible.")
            })
            log(f"   {i}. {r.get('title', 'Sans titre')}")
            
        return formatted_results
        
    except requests.exceptions.RequestException as e:
        log(f"❌ Erreur lors de la recherche web : {e}")
        if hasattr(e, 'response') and e.response is not None:
            log(f"   Détails de l'erreur : {e.response.text}")
        return []
    except Exception as e:
        log(f"❌ Une erreur inattendue s'est produite : {str(e)}")
        return []

def call_mistral_api(prompt: str, model: str = "open-mixtral-8x7b") -> str:
    """
    Fonction générique pour appeler l'API de Mistral.
    """
    if not MISTRAL_API_KEY:
        return "Erreur : Clé API Mistral non configurée."

    url = "https://api.mistral.ai/v1/chat/completions"
    headers = {
        'Authorization': f'Bearer {MISTRAL_API_KEY}',
        'Content-Type': 'application/json'
    }
    data = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}]
    }

    try:
        response = requests.post(url, json=data, headers=headers)
        response.raise_for_status()
        return response.json()['choices'][0]['message']['content']
    except requests.exceptions.RequestException as e:
        return f"Erreur lors de l'appel à l'API Mistral : {e}"

def call_ollama_api(prompt: str, model: str = "gpt-oss:20b") -> str:
    """
    Fonction pour appeler l'API Ollama en local.
    """
    url = "http://localhost:11434/api/generate"
    headers = {
        'Content-Type': 'application/json'
    }
    data = {
        "model": model,
        "prompt": prompt,
        "stream": False
    }
    
    try:
        response = requests.post(url, headers=headers, json=data)
        response.raise_for_status()
        return response.json()['response']
    except requests.exceptions.RequestException as e:
        return f"Erreur lors de l'appel à l'API Ollama : {e}"


def read_and_summarize_url(url: str, claim: str) -> str:
    """
    Télécharge, lit et envoie le contenu d'une URL à Mistral pour un résumé ciblé.
    """
    log(f"📄 [WEB] Lecture de : {url}")
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.content, 'html.parser')
        for script_or_style in soup(["script", "style"]):
            script_or_style.decompose()
        text = soup.get_text(separator=' ', strip=True)

        log(f"  -> 🧠 [IA] Envoi du texte à Mistral pour résumé...")
        prompt = f"""Résume le texte suivant en 2-3 phrases. Concentre-toi UNIQUEMENT sur les informations qui confirment ou infirment l'affirmation : '{claim}'. Si le texte n'est pas pertinent, dis-le.

Texte :\n{text[:4000]}..."""
        summary = call_mistral_api(prompt, model="mistral-small-latest") # Utilisons un modèle rapide pour la synthèse
        return summary

    except requests.exceptions.RequestException as e:
        return f"Erreur lors de la lecture de l'URL : {e}"

def judge_claim_with_evidence(claim: str, evidence_summary: str) -> dict:
    """
    Demande à Mistral de jouer le rôle de juge final et CORRIGE les réponses en ```json.
    """
    log("\n⚖️ [IA] Demande du verdict final à Mistral...")

    prompt = f"""Tu es un fact-checker expert. Évalue la véracité de l'affirmation suivante en te basant uniquement sur la synthèse des preuves fournies. Ton verdict DOIT être l'un des suivants : VRAI, FAUX, TROMPEUR, INDÉTERMINÉ.

Affirmation : "{claim}"

Synthèse des preuves :
{evidence_summary}

Réponds STRICTEMENT au format JSON suivant, SANS balises markdown, SANS ```json :
{{
"verdict": "<VOTRE VERDICT ICI>",
"justification": "<Ton explication courte et neutre ici>"
}}
"""

    response_text = call_mistral_api(prompt)

    try:
        # ✅ Nettoyage automatique des balises markdown ```json
        cleaned = response_text.strip()

        if "```" in cleaned:
            cleaned = cleaned.replace("```json", "").replace("```", "").strip()

        parsed = json.loads(cleaned)

        # ✅ Sécurité sur la valeur du verdict
        verdict_clean = parsed.get("verdict", "").upper().strip()

        if verdict_clean not in ["VRAI", "FAUX", "TROMPEUR", "INDÉTERMINÉ"]:
            return {
                "verdict": "INDÉTERMINÉ",
                "justification": "Le modèle a renvoyé un verdict non reconnu."
            }

        return {
            "verdict": verdict_clean,
            "justification": parsed.get("justification", "")
        }

    except Exception as e:
        log("❌ ERREUR PARSING JSON :", e)
        log("🔎 TEXTE BRUT DU MODÈLE :", response_text)

        return {
            "verdict": "ERREUR DU MODÈLE",
            "justification": response_text
        }


import json

def verify_claim_with_web_search(claim: str):
    log(f"\n\n🚀 Démarrage de la vérification pour : \"{claim}\"")

    # 1) Prédiction initiale ----------------------------------------
    initial_prediction = None
    if local_classifier:
        pred = local_classifier(claim)[0]
        initial_prediction = {
            "label": pred["label"],
            "score": float(pred["score"])
        }
        log(f"🧐 Avis initial du modèle local : {pred['label']} ({pred['score']:.2%})")

    # 2) Recherche web ---------------------------------------------
    optimized = optimize_query(claim)
    query = optimized["keywords_query"]
    search_results = search_web_for_evidence(query)

    if not search_results:
        return json.dumps({
            "claim": claim,
            "initial_prediction": initial_prediction,
            "verdict": "INDÉTERMINÉ",
            "justification": "Aucune preuve trouvée.",
            "sources": []
        }, ensure_ascii=False)

    evidence_summaries = []
    for r in search_results:
        summary = read_and_summarize_url(r['url'], claim)
        evidence_summaries.append({
            "title": r["title"],
            "url": r["url"],
            "summary": summary
        })

    # 3) Verdict final ---------------------------------------------
    text_summary = "\n".join([f"{s['title']} : {s['summary']}" for s in evidence_summaries])
    final = judge_claim_with_evidence(claim, text_summary)

    # 4) SORTIE JSON STRUCTURÉE ------------------------------------
    output = {
        "claim": claim,
        "initial_prediction": initial_prediction,
        "verdict": final["verdict"],
        "justification": final["justification"],
        "sources": [
            {"title": s["title"], "url": s["url"]}
            for s in evidence_summaries
        ]
    }

    return json.dumps(output, ensure_ascii=False)


# --- EXECUTION ---
if __name__ == "__main__":

    load_dotenv()

    SERPER_API_KEY = os.getenv("SERPER_API_KEY")
    MISTRAL_API_KEY = os.getenv("MISTRAL_API_KEY")

    # SERPER_API_KEY = "6560e6960a9769f6b2d6f4b4ebc566f469953f3d"
    # MISTRAL_API_KEY = "KaruWUC7c82TfIzdH3tXzoJj3kFYzggZ"
    
    # Only override if command line arguments are provided
    parser = argparse.ArgumentParser(description="Vérificateur d'affirmations avec recherche web.")
    parser.add_argument("--claim", 
                       type=str, 
                       default="Une étude scientifique a prouvé que le chocolat guérit la grippe.", 
                       help="L'affirmation à vérifier.")
    parser.add_argument("--serper-api-key", 
                       type=str, 
                       default=SERPER_API_KEY, 
                       help="Votre clé API Serper.dev (optionnel, utilise la clé par défaut si non fournie)")
    parser.add_argument("--mistral-api-key", 
                       type=str, 
                       default=MISTRAL_API_KEY, 
                       help="Votre clé API Mistral (optionnel, utilise la clé par défaut si non fournie)")
    
    args = parser.parse_args()
    
    # Update API keys only if new ones are provided
    if args.serper_api_key:
        SERPER_API_KEY = args.serper_api_key
    if args.mistral_api_key:
        MISTRAL_API_KEY = args.mistral_api_key

    # Print which API keys are being used (first 8 chars for security)
    log(f"🔑 Using Serper API key: {SERPER_API_KEY[:8]}...")
    log(f"🔑 Using Mistral API key: {MISTRAL_API_KEY[:8]}...\n")
    
    # Run the verification
    # verify_claim_with_web_search(args.claim)
    result_json = verify_claim_with_web_search(args.claim)
    print(result_json)