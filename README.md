# FakeTweetDetector (PHEME-based) — Quickstart

## Prérequis
- Python 3.9+
- GPU recommandé pour fine-tuning et PyTorch
- Télécharger PHEME et extraire dans `pheme_data/` (JSONs)
- Préparer un corpus de preuves (FR) pour RAG: `docs.json` list with fields id,text,title,source

## Install
```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
# pour torch-geometric: suivre instructions officielles si pb
