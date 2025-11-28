import os
from transformers import pipeline
import torch

# --- CONFIGURATION ---
# Chargeons notre modèle RoBERTa local pour une analyse initiale (optionnel mais utile)
# Si le modèle n'est pas trouvé, cette partie sera sautée.
LOCAL_MODEL_PATH = "./roberta_rumor_model_final"
try:
    local_classifier = pipeline("text-classification", model=LOCAL_MODEL_PATH)
    print("Modèle de classification local chargé avec succès.")
except Exception:
    local_classifier = None
    print("Avertissement : Le modèle local n'a pas été trouvé. La vérification se basera uniquement sur la recherche web.")

# --- SIMULATION DES OUTILS D'IA (que j'exécuterai pour vous) ---
# Dans un vrai système, ces fonctions appelleraient des API (Google Search, OpenAI, etc.)

def generate_search_query(claim: str) -> str:
    """
    Utilise un LLM pour transformer une affirmation en une requête de recherche neutre.
    Ex: "Une étude prouve que le chocolat guérit la grippe" -> "étude chocolat grippe"
    """
    # Simulation : Je vais créer une requête simple et efficace.
    # On enlève les mots courants et on garde les mots-clés.
    stopwords = ["le", "la", "les", "un", "une", "des", "prouve", "que", "qui"]
    query_words = [word for word in claim.lower().split() if word not in stopwords]
    return " ".join(query_words)

def search_web_for_evidence(query: str, site_filter: str = "") -> list:
    """
    Simule une recherche web et retourne les 3 premiers résultats.
    Le filtre de site permet de cibler des sources fiables (ex: "lemonde.fr")
    """
    # Simulation : Je vais retourner des exemples de résultats de recherche.
    print(f"\n🔎 [IA] Recherche web pour : \"{query}{' site:' + site_filter if site_filter else ''}\"")
    # Dans un cas réel, j'utiliserais mon outil 'search_web'.
    # Pour la démo, je retourne des résultats fictifs pertinents.
    if "chocolat" in query and "grippe" in query:
        return [
            {"title": "Le chocolat, un remède contre la toux ? - Le Monde", "url": "https://www.lemonde.fr/les-decodeurs/article/2017/01/24/le-chocolat-un-remede-contre-la-toux_5068348_4355770.html", "snippet": "Une étude suggère que la théobromine, un composant du cacao, pourrait être efficace contre la toux, mais pas la grippe..."},
            {"title": "Non, le chocolat ne guérit pas la grippe - AFP Factuel", "url": "https://factuel.afp.com/non-le-chocolat-ne-guerit-pas-la-grippe", "snippet": "Des publications virales affirment à tort qu'une étude a prouvé les bienfaits du chocolat contre le virus de la grippe. C'est faux."},
            {"title": "Les bienfaits du chocolat noir sur la santé - Santé Magazine", "url": "https://www.santemagazine.fr/alimentation/aliments-et-sante/les-bienfaits-du-chocolat-noir-sur-la-sante-174313", "snippet": "Riche en antioxydants, le chocolat noir est bon pour le moral et le système cardiovasculaire, mais n'a aucun effet prouvé sur les virus."}
        ]
    return []

def read_and_summarize_url(url: str) -> str:
    """
    Simule la lecture et le résumé du contenu d'une page web.
    """
    # Simulation : Je vais retourner un résumé pertinent basé sur l'URL.
    print(f"📄 [IA] Lecture et résumé de : {url}")
    if "lemonde.fr" in url:
        return "Le journal Le Monde explique qu'un composant du cacao, la théobromine, a montré une certaine efficacité contre la toux dans une étude préliminaire, mais précise bien que cela ne concerne pas le virus de la grippe."
    if "afp.com" in url:
        return "L'AFP Factuel dément formellement l'affirmation. L'agence de presse qualifie cette information de 'fausse nouvelle' et explique qu'aucune étude sérieuse ne soutient cette idée."
    if "santemagazine.fr" in url:
        return "Santé Magazine liste les bienfaits connus du chocolat noir (antioxydants, moral), mais ne mentionne aucun effet sur la grippe ou les virus."
    return "Contenu non disponible pour la simulation."

def judge_claim_with_evidence(claim: str, evidence_summary: str) -> dict:
    """
    Utilise un LLM comme 'juge' pour comparer l'affirmation aux preuves collectées.
    """
    print("⚖️ [IA] Jugement de l'affirmation à la lumière des preuves...")
    # Simulation : Je vais agir comme un LLM juge.
    prompt = f"""
    Tâche : Évalue la véracité de l'affirmation suivante en te basant uniquement sur la synthèse des preuves fournies.
    
    Affirmation : "{claim}"
    
    Synthèse des preuves : "{evidence_summary}"
    
    Verdict (choisir parmi : VRAI, FAUX, TROMPEUR, INSUFFISANT) :
    Justification (courte explication) :
    """
    
    # Logique du LLM simulé
    if "dément formellement" in evidence_summary or "c'est faux" in evidence_summary:
        verdict = "FAUX"
        justification = "Les sources de fact-checking (AFP) démentent directement l'affirmation. D'autres sources précisent qu'il y a une confusion avec un effet mineur sur la toux, et non sur la grippe."
    elif "confusion" in evidence_summary:
        verdict = "TROMPEUR"
        justification = "L'affirmation est une simplification abusive d'une étude portant sur la toux, et non sur la grippe. Les sources fiables corrigent cette information."
    else:
        verdict = "INSUFFISANT"
        justification = "Pas assez de preuves trouvées pour confirmer ou infirmer l'affirmation."
        
    return {"verdict": verdict, "justification": justification}

# --- ORCHESTRATION DU PROCESSUS DE VÉRIFICATION ---
def verify_claim_with_web_search(claim: str):
    """
    Orchestre le processus complet de vérification d'une affirmation.
    """
    print(f"\n\n🚀 Démarrage de la vérification pour : \"{claim}\"")
    
    # 1. (Optionnel) Obtenir un premier avis avec notre modèle local
    if local_classifier:
        initial_prediction = local_classifier(claim)[0]
        print(f"🧐 Avis initial du modèle local : {initial_prediction['label']} (Confiance: {initial_prediction['score']:.2%})")

    # 2. Générer la requête de recherche
    query = generate_search_query(claim)
    
    # 3. Effectuer la recherche web
    search_results = search_web_for_evidence(query)
    if not search_results:
        print("❌ Aucune preuve trouvée sur le web. Impossible de vérifier.")
        return

    # 4. Lire et synthétiser les sources
    evidence_summaries = []
    for result in search_results:
        summary = read_and_summarize_url(result['url'])
        evidence_summaries.append(f"- {result['title']}: {summary}")
    
    full_summary = "\n".join(evidence_summaries)
    print("\n📚 [IA] Synthèse des preuves collectées :\n" + full_summary)
    
    # 5. Juger l'affirmation avec les preuves
    final_verdict = judge_claim_with_evidence(claim, full_summary)
    
    # 6. Afficher le résultat final
    print("\n--- ✅ VERDICT FINAL ---")
    print(f"Affirmation : \"{claim}\"")
    print(f"Verdict : **{final_verdict['verdict']}**")
    print(f"Justification : {final_verdict['justification']}")
    print("----------------------")

# --- EXÉCUTION ---
if __name__ == "__main__":
    test_claim = "Une étude scientifique a prouvé que le chocolat guérit la grippe."
    verify_claim_with_web_search(test_claim)