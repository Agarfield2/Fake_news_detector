# preprocess.py
import re
import pandas as pd

MODAL_PATTERNS = [
    r"\bdoit\b", r"\bdevoir\b", r"\bdevrait\b", r"\bfaudrait\b", r"\bil faut\b",
    r"\bpossible\b", r"\bprobable\b", r"\bpeut-être\b", r"\bsemble\b"
]
UNCERTAINTY_PATTERNS = [r"\bpeut-être\b", r"\bon dit\b", r"\bsemble\b", r"\bselon des sources\b", r"\brumeurs?\b"]

def clean_text(text):
    if not isinstance(text, str):
        return ""
    text = re.sub(r"http\S+", " ", text)
    text = re.sub(r"@\w+", " ", text)
    text = re.sub(r"#", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text

def extract_modal_flags(text):
    t = text.lower()
    return {f"modal_{i}": int(bool(re.search(p, t))) for i,p in enumerate(MODAL_PATTERNS)}

def extract_uncertainty_flag(text):
    t = text.lower()
    return int(any(re.search(p, t) for p in UNCERTAINTY_PATTERNS))

def build_features(df):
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
