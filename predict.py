from transformers import pipeline
import torch

# 1. Chemin vers le modèle sauvegardé
# (Le nom du dossier est défini par 'output_dir' dans train_bert.py)
MODEL_PATH = "./roberta_rumor_model_final"

# 2. Mapper les labels numériques aux noms de classes
# C'est l'inverse du mappage dans train_bert.py
id2label = {0: "nonrumour", 1: "rumour", 2: "unknown"}

# 3. Charger le pipeline de classification de texte avec notre modèle
# Le pipeline gère la tokenisation, la prédiction et le post-traitement
try:
    classifier = pipeline("text-classification", model=MODEL_PATH)
    print("Modèle chargé avec succès.")
except Exception as e:
    print(f"Erreur lors du chargement du modèle : {e}")
    print("Assurez-vous que le chemin du modèle est correct et que l'entraînement s'est bien terminé.")
    exit()

# 4. Fonction pour tester une phrase
def predict_rumor(text):
    """
    Prédit si un texte donné est une rumeur, une non-rumeur ou inconnu.
    """
    if not text or not isinstance(text, str):
        return "Texte invalide."
        
    # Le pipeline retourne un dictionnaire comme {'label': 'LABEL_0', 'score': 0.99}
    prediction = classifier(text)[0]
    
    # Extraire l'ID du label (ex: 'LABEL_0' -> 0)
    label_id = int(prediction['label'].split('_')[1])
    
    # Convertir l'ID en nom de classe lisible
    label_name = id2label.get(label_id, "Label inconnu")
    score = prediction['score']
    
    return f"Prédiction : **{label_name}** (Confiance : {score:.2%})"

# --- EXEMPLES DE TEST ---
if __name__ == "__main__":
    tweet1 = "BREAKING: The Eiffel Tower has just been sold to a private investor for $10 billion."
    tweet2 = "The weather today is sunny with a high of 25 degrees Celsius."
    
    print("\n--- Test du modèle ---")
    print(f"Texte 1 : \"{tweet1}\"")
    print(predict_rumor(tweet1))
    
    print(f"\nTexte 2 : \"{tweet2}\"")
    print(predict_rumor(tweet2))

    print("\n--- Test interactif ---")
    print("Entrez une phrase à tester (ou tapez 'quit' pour arrêter) :")
    while True:
        user_input = input("> ")
        if user_input.lower() == 'quit':
            break
        print(predict_rumor(user_input))