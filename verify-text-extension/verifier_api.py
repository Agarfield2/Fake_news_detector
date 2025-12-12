import os
import sys
from flask import Flask, request, jsonify
from flask_cors import CORS
import subprocess
import json

app = Flask(__name__)
CORS(app)

# Chemin vers le répertoire parent
PARENT_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT_PATH = os.path.join(PARENT_DIR, "advanced_verifier.py")

@app.route("/verify", methods=["POST"])
def verify_claim():
    try:
        # Force=True pour accepter les JSON envoyés par fetch()
        data = request.get_json(force=True)

        if not data or 'text' not in data:
            return jsonify({"error": "Aucun texte fourni"}), 400
        
        claim = data['text']
        print(f"Reçu la demande de vérification pour : {claim}")

        if not os.path.exists(SCRIPT_PATH):
            return jsonify({
                "error": "Script de vérification introuvable",
                "path": SCRIPT_PATH
            }), 500

        print(f"Exécution de : {[sys.executable, SCRIPT_PATH, '--claim', claim]}")
        result = subprocess.run(
            [sys.executable, SCRIPT_PATH, "--claim", claim],
            capture_output=True,
            text=True,
            encoding='utf-8',
            cwd=PARENT_DIR
        )
        
        print(f"Code de sortie: {result.returncode}")
        print(f"STDOUT: {result.stdout}")
        print(f"STDERR: {result.stderr}")

        if result.returncode != 0:
            return jsonify({
                "error": "Erreur lors de l'exécution du script",
                "details": result.stderr
            }), 500

        try:
            return jsonify(json.loads(result.stdout))
        except:
            return jsonify({"error": "Invalid JSON returned", "raw": result.stdout})
            
    except Exception as e:
        print(f"Erreur inattendue: {str(e)}")
        return jsonify({
            "error": "Erreur interne du serveur",
            "details": str(e)
        }), 500

if __name__ == "__main__":
    app.run(port=5000, debug=False, use_reloader=False)

