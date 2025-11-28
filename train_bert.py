import pandas as pd
from datasets import Dataset
import evaluate
from transformers import RobertaTokenizerFast, RobertaForSequenceClassification, TrainingArguments, Trainer
import numpy as np

# Charger le CSV
df = pd.read_csv("pheme_tweets_features.csv")

# --- Pour le développement : utiliser un échantillon des données ---
# Mettre à 1.0 pour utiliser l'ensemble des données pour l'entraînement final
FRACTION_TO_USE = 1.0
if FRACTION_TO_USE < 1.0:
    print(f"Utilisation de {FRACTION_TO_USE*100}% des données pour l'entraînement.")
    df = df.sample(frac=FRACTION_TO_USE, random_state=42)
# ----------------------------------------------------------------

# Map labels en entiers
label_mapping = {"nonrumour": 0, "rumour": 1, "unknown": 2}
df["labels"] = df["is_rumour"].map(label_mapping)

# Supprimer les lignes où le mappage a échoué (NaN)
df.dropna(subset=["labels"], inplace=True)
df["labels"] = df["labels"].astype(int)

# Créer le dataset HF
dataset = Dataset.from_pandas(df[["clean_text", "labels"]].rename(columns={"clean_text": "text"}))

tokenizer = RobertaTokenizerFast.from_pretrained("roberta-base")

def tokenize(batch):
    batch_texts = [str(t) if t is not None else "" for t in batch["text"]]
    return tokenizer(batch_texts, padding="max_length", truncation=True, max_length=128)

dataset = dataset.map(tokenize, batched=True)
dataset = dataset.remove_columns(["text"])

# Split train/test
train_test = dataset.train_test_split(test_size=0.2, seed=42)
train_ds = train_test["train"]
test_ds = train_test["test"]

# Charger le modèle
model = RobertaForSequenceClassification.from_pretrained("roberta-base", num_labels=3)

# Fonction pour calculer les métriques
metric = evaluate.load("accuracy")

def compute_metrics(eval_pred):
    logits, labels = eval_pred
    predictions = np.argmax(logits, axis=-1)
    return metric.compute(predictions=predictions, references=labels)

# Arguments d'entraînement
training_args = TrainingArguments(
    output_dir="./roberta_rumor_model",
    per_device_train_batch_size=16,
    per_device_eval_batch_size=16,
    num_train_epochs=3,
    learning_rate=2e-5,
    weight_decay=0.01,
    logging_dir='./logs',
    logging_steps=10,
    do_eval=True,
    eval_steps=500,
    save_steps=500,
)

# Trainer
trainer = Trainer(
    model=model,
    args=training_args,
    train_dataset=train_ds,
    eval_dataset=test_ds,
    compute_metrics=compute_metrics,
)

# Entraînement
trainer.train()
trainer.save_model("./roberta_rumor_model_final")
tokenizer.save_pretrained("./roberta_rumor_model_final")
