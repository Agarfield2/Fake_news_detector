# preprocess.py
import re
import pandas as pd

# modalités
MODAL_PATTERNS = [
    r"\bdoit\b", r"\bdevoir\b", r"\bdevrait\b", r"\bfaudrait\b", r"\bil faut\b",
    r"\bpossible\b", r"\bprobable\b", r"\bpeut-être\b", r"\bsemble\b"
]
# marqueur d'incertitude
UNCERTAINTY_PATTERNS = [r"\bpeut-être\b", r"\bon dit\b", r"\bsemble\b", r"\bselon des sources\b", r"\brumeurs?\b"]

def clean_text(text):
    """
    Nettoie un texte
        supprime l'url, l'user et les hashtags
        normalise les espaces
        retourne une chaine vide si l'entrée n'est pas un string
    """
    if not isinstance(text, str):
        return ""
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"@\w+", " ", text)
    text = re.sub(r"#", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def extract_modal_flags(text):
    """
    Détecte la présence de chaque modalité dans le texte et retourne un dictionnaire de features binaires (0/1), une par motif
    """
    t = text.lower()
    return {f"modal_{i}": int(bool(re.search(p, t))) for i,p in enumerate(MODAL_PATTERNS)}

def extract_uncertainty_flag(text):
    """
    Détecte si le texte contient au moins un marqueur d'incertitude
    """
    t = text.lower()
    return int(any(re.search(p, t) for p in UNCERTAINTY_PATTERNS))

def build_features(df):
    """
    Construit les variables explicatives à partir d’un DataFrame
        nettoie le texte
        ajoute les indicateurs de modalités
        ajoute le flag d’incertitude
        calcule la longueur du texte et le nombre de mots
    """
    df = df.copy()
    df["clean_text"] = df["text"].fillna("").apply(clean_text)
    mod_df = df["clean_text"].apply(lambda t: pd.Series(extract_modal_flags(t)))
    df = pd.concat([df, mod_df], axis=1)
    df["uncertainty"] = df["clean_text"].apply(extract_uncertainty_flag)
    df["text_len"] = df["clean_text"].str.len().fillna(0).astype(int)
    df["num_words"] = df["clean_text"].str.split().apply(lambda x: len(x) if isinstance(x, list) else 0)
    return df

if __name__ == "__main__":
    df = pd.read_csv("tweets_analysis.csv")
    df2 = build_features(df)
    df2.to_csv("pheme_tweets_features.csv", index=False)
    print("Saved features.")
