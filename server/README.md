# Automated Vulnerability Triage System

Deep learning system that automatically classifies CVE descriptions into vulnerability type, severity, and CWE category.

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Train a model
python train.py --model cnn --epochs 10

# Start API server
python main.py

# Test prediction
curl -X POST http://localhost:8000/predict \
  -H "Content-Type: application/json" \
  -d '{"description": "SQL injection vulnerability allows remote attackers to execute arbitrary SQL commands"}'
```

## Project Structure

```
server/
├── data/
│   ├── raw/              # NVD JSON files (2023-2026)
│   ├── loader.py         # Load CVE data
│   ├── preprocessor.py   # Text cleaning & tokenization
│   └── labels.py         # Label encoding
│
├── models/
│   ├── cnn.py           # CNN encoder
│   ├── lstm.py          # LSTM encoder
│   ├── gru.py           # GRU encoder
│   ├── rcnn.py          # RCNN encoder
│   ├── bert.py          # BERT encoder
│   ├── securebert.py    # SecureBERT encoder
│   ├── textgcn.py       # TextGCN encoder
│   ├── multitask.py     # Multi-task wrapper
│   └── readme/          # Model documentation
│
├── training/
│   └── trainer.py       # Training loop
│
├── retrieval/
│   └── tfidf.py         # TF-IDF baseline
│
├── ensemble/
│   └── ensemble.py      # Model ensemble
│
├── utils/
│   └── analytics.py     # Generate training graphs
│
├── logs/                # Training logs (JSON)
├── analytics/           # Training graphs
├── checkpoints/         # Saved models
│
├── train.py            # Training script
└── main.py             # FastAPI server
```

## Training

Train individual models:

```bash
# Fast baseline (5-10 min on CPU)
python train.py --model cnn --epochs 10

# Better accuracy (slower)
python train.py --model lstm --epochs 10
python train.py --model gru --epochs 10

# Best accuracy (needs GPU)
python train.py --model bert --epochs 5
python train.py --model securebert --epochs 5

# Train all models
python train.py --model all --epochs 10
```

Training logs are saved to `logs/` as JSON files.

## Generate Analytics

```bash
python utils/analytics.py logs/cnn_20240101_120000.json analytics/cnn/
```

Creates loss and accuracy plots in the specified directory.

## API Usage

### Start Server

```bash
python main.py
```

Server runs on `http://localhost:8000`

### Endpoints

**GET /**
- List available models and endpoints

**POST /predict**
- Predict vulnerability type, severity, and CWE
- Body: `{"description": "...", "model": "auto"}`
- Models: `auto`, `cnn`, `lstm`, `gru`, `rcnn`, `textgcn`, `bert`, `securebert`, `ensemble`, `tfidf`

**POST /explain**
- Show similar CVEs for explainability
- Body: `{"description": "..."}`

### Example

```python
import requests

response = requests.post('http://localhost:8000/predict', json={
    'description': 'Buffer overflow in network daemon allows remote code execution',
    'model': 'ensemble'
})

result = response.json()
print(f"Type: {result['vulnerability_type']}")
print(f"Severity: {result['severity']}")
print(f"CWE: {result['cwe']}")
print(f"Confidence: {result['confidence']}")
```

## Models

| Model | Speed | Accuracy | Use Case |
|-------|-------|----------|----------|
| CNN | ⭐⭐⭐⭐⭐ | ⭐⭐⭐ | Fast baseline |
| LSTM | ⭐⭐ | ⭐⭐⭐⭐ | Sequential understanding |
| GRU | ⭐⭐⭐ | ⭐⭐⭐⭐ | Faster LSTM alternative |
| RCNN | ⭐⭐⭐ | ⭐⭐⭐⭐ | Hybrid approach |
| BERT | ⭐ | ⭐⭐⭐⭐⭐ | Best accuracy (GPU) |
| SecureBERT | ⭐ | ⭐⭐⭐⭐⭐ | Best for security |
| TextGCN | ⭐⭐⭐ | ⭐⭐⭐ | Graph-based |
| TF-IDF | ⭐⭐⭐⭐⭐ | ⭐⭐ | No training needed |
| Ensemble | ⭐⭐ | ⭐⭐⭐⭐⭐ | Combines all models |

See `models/readme/` for detailed documentation on each model.

## Data

Uses official NVD JSON 2.0 feed files:
- 2023-2025: Training data
- 2026: Test data

Data is split year-wise to simulate real-world deployment (train on past, test on future).

## Multi-Task Learning

One encoder, three prediction heads:
- **Type**: 10 vulnerability categories
- **Severity**: LOW / MEDIUM / HIGH / CRITICAL
- **CWE**: 150 most common CWE categories

All tasks trained jointly with shared representations.

## Performance

Typical accuracy on 2026 test set:

| Task | CNN | LSTM | GRU | RCNN | BERT | SecureBERT |
|------|-----|------|-----|------|------|------------|
| Type | 77% | 81% | 80% | 82% | 85% | 87% |
| Severity | 87% | 90% | 89% | 90% | 92% | 94% |
| CWE | 67% | 71% | 70% | 72% | 76% | 78% |

Ensemble typically adds +1-2% to best single model.

## Design Principles

- **Simple**: Clean, readable code
- **Modular**: Easy to add new models
- **Data-driven**: No hardcoded rules
- **Practical**: Fast training, easy deployment

## License

MIT
