import os
import json
import csv
from pathlib import Path

def extract_tweet_data(tweet_path):
    """Extrait les données d'un tweet à partir de son fichier JSON."""
    try:
        with open(tweet_path, 'r', encoding='utf-8') as f:
            tweet = json.load(f)
        
        return {
            'tweet_id': tweet['id_str'],
            'created_at': tweet['created_at'],
            'text': tweet['text'],
            'user_screen_name': tweet['user']['screen_name'],
            'user_name': tweet['user']['name'],
            'retweet_count': tweet['retweet_count'],
            'favorite_count': tweet['favorite_count'],
            'is_rumour': None  # Sera rempli plus tard
        }
    except Exception as e:
        print(f"Erreur lors de la lecture du tweet {tweet_path}: {e}")
        return None


def process_thread(thread_path):
    """Traite un thread de tweets et retourne une liste de tweets avec leurs métadonnées."""
    tweets = []
    
    # Lire l'annotation pour déterminer si c'est une rumeur ou non
    annotation_path = os.path.join(thread_path, 'annotation.json')
    try:
        with open(annotation_path, 'r', encoding='utf-8') as f:
            annotation = json.load(f)
        is_rumour = annotation.get('is_rumour', 'unknown')
    except:
        is_rumour = 'unknown'
    
    # Traiter le tweet source
    source_tweets_dir = os.path.join(thread_path, 'source-tweets')
    if os.path.exists(source_tweets_dir):
        for tweet_file in os.listdir(source_tweets_dir):
            # Ignorer les fichiers commençant par ._ (fichiers macOS)
            if tweet_file.endswith('.json') and not tweet_file.startswith('._'):
                tweet_path = os.path.join(source_tweets_dir, tweet_file)
                try:
                    tweet_data = extract_tweet_data(tweet_path)
                    if tweet_data:
                        tweet_data['is_rumour'] = is_rumour
                        tweets.append(tweet_data)
                except Exception as e:
                    print(f"Erreur lors du traitement du fichier {tweet_path}: {e}")
    
    return tweets


def process_all_threads(root_dir, output_csv):
    """Parcourt récursivement tous les dossiers et extrait les données des tweets."""
    all_tweets = []
    
    # on parcours les dossiers d'événements
    for event_dir in os.listdir(root_dir):
        event_path = os.path.join(root_dir, event_dir)
        if not os.path.isdir(event_path):
            continue
            
        # on parcours les dossiers de rumeurs et non-rumeurs
        for rumour_type in ['rumours', 'non-rumours']:
            rumour_path = os.path.join(event_path, rumour_type)
            if not os.path.exists(rumour_path):
                continue
                
            # Parcourir les threads individuels
            for thread_id in os.listdir(rumour_path):
                thread_path = os.path.join(rumour_path, thread_id)
                if os.path.isdir(thread_path):
                    print(f"Traitement du thread: {thread_path}")
                    all_tweets.extend(process_thread(thread_path))
    
    # on écrit les résultats dans un fichier CSV
    if all_tweets:
        keys = all_tweets[0].keys()
        with open(output_csv, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=keys)
            writer.writeheader()
            writer.writerows(all_tweets)
        print(f"Données sauvegardées dans {output_csv}")
    else:
        print("Aucun tweet trouvé.")

if __name__ == "__main__":
    # Chemin vers le dossier racine contenant les données
    ROOT_DIR = "PHEME_veracity/all-rnr-annotated-threads"
    OUTPUT_CSV = "tweets_analysis.csv"
    
    # Vérifier si le dossier existe
    if not os.path.exists(ROOT_DIR):
        print(f"Erreur: Le dossier {ROOT_DIR} n'existe pas.")
    else:
        process_all_threads(ROOT_DIR, OUTPUT_CSV)