import re

def load_stopwords():
    """Charge les stopwords depuis les fichiers texte"""
    stopwords = set()
    
    # Charger les stopwords anglais
    with open('stop_words_english.txt', 'r', encoding='utf-8') as f:
        stopwords.update(line.strip() for line in f if line.strip())
    
    # Charger les stopwords français
    with open('stop_words_french.txt', 'r', encoding='utf-8') as f:
        stopwords.update(line.strip() for line in f if line.strip())
    
    # Ajouter les apostrophes et tirets
    stopwords.update(["'", "-", "’", "l'", "d'", "qu'", "n'", "s'", "j'", "c'", "m'", "t'"])
    
    return stopwords

# Charger les stopwords une seule fois au démarrage
STOPWORDS = load_stopwords()

def optimize_query(text: str) -> dict:
    # --- 1. Nettoyage ---
    clean = text.lower()
    clean = re.sub(r"[^a-z0-9àâéèêëîïôöùûüç'\s-]", " ", clean)
    clean = re.sub(r"\s+", " ", clean).strip()

    # --- 2. Extraction mots importants ---
    words = [
        w for w in clean.split()
        if len(w) > 3 and w not in STOPWORDS
    ]

    # Si trop de mots → garder les 8 plus longs (meilleur signal pour les moteurs)
    main_words = sorted(words, key=len, reverse=True)[:8]

    # --- 3. Extraction d'expressions (mots consécutifs importants) ---
    bigrams = []
    tokens = clean.split()
    for i in range(len(tokens)-1):
        if tokens[i] not in STOPWORDS and tokens[i+1] not in STOPWORDS:
            bigrams.append(tokens[i] + " " + tokens[i+1])

    # garder les 3 plus longues
    key_phrases = sorted(bigrams, key=len, reverse=True)[:3]

    # --- 4. Requêtes optimisées ---
    keywords_query = " ".join(main_words)
    quoted_query = " ".join([f'"{w}"' for w in key_phrases + main_words])
    minimal_query = " ".join(main_words[:4])  # version courte (souvent très efficace)

    return {
        "keywords_query": keywords_query,
        "quoted_query": quoted_query,
        "minimal_query": minimal_query,
        "phrases_detected": key_phrases,
        "words_detected": main_words
    }


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1:
        text = " ".join(sys.argv[1:])
        result = optimize_query(text)
        print("Résultat de l'optimisation de la requête :")
        #print(f"Texte original: {text}")
        #print(f"Mots-clés extraits: {result['words_detected']}")
        #print(f"Phrases détectées: {result['phrases_detected']}")
        print(f"Requête optimisée: {result['keywords_query']}")
        #print(f"Requête entre guillemets: {result['quoted_query']}")
        #print(f"Requête minimale: {result['minimal_query']}")
    else:
        print("Veuillez fournir une requête à optimiser.")
        print("Exemple: python optimize_query.py 'votre texte à analyser ici'")


    