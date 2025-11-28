import os
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess

app = Flask(__name__)
CORS(app)

# Chemin vers le répertoire parent
PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(PARENT_DIR, "advanced_verifier.py")

@app.route("/verify", methods=["POST"])
def verify_claim():
    try:
        data = request.get_json()
        if not data or 'claim' not in data:
            return jsonify({"error": "Aucun texte fourni"}), 400
        
        claim = data['claim']
        print(f"Reçu la demande de vérification pour : {claim}")

        # Vérifier que le fichier existe
        if not os.path.exists(SCRIPT_PATH):
            return jsonify({
                "error": "Script de vérification introuvable",
                "path": SCRIPT_PATH
            }), 500

        # Exécuter le script
        try:
            print(f"Exécution de : {[sys.executable, SCRIPT_PATH, '--claim', claim]}")
            result = subprocess.run(
                [sys.executable, SCRIPT_PATH, "--claim", claim],
                capture_output=True,
                text=True,
                encoding='utf-8',
                cwd=PARENT_DIR  # Exécuter depuis le répertoire parent
            )
            
            print(f"Code de sortie: {result.returncode}")
            print(f"Sortie standard: {result.stdout}")
            print(f"Erreur standard: {result.stderr}")
            
            if result.returncode != 0:
                return jsonify({
                    "error": "Erreur lors de l'exécution du script",
                    "details": result.stderr
                }), 500
                
            return jsonify({
                "result": result.stdout
            })
            
        except Exception as e:
            print(f"Exception lors de l'exécution du script: {str(e)}")
            return jsonify({
                "error": "Erreur lors de l'exécution du script",
                "details": str(e)
            }), 500
            
    except Exception as e:
        print(f"Erreur inattendue: {str(e)}")
        return jsonify({
            "error": "Erreur interne du serveur",
            "details": str(e)
        }), 500

if __name__ == "__main__":
    app.run(port=5000, debug=True)