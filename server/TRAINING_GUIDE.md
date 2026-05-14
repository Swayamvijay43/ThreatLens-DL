# Training Guide - Seed vs Random Split

## Overview

The training system now supports **explicit control** over train/validation splits:
- **`--split random`**: Different validation set each run (your old models)
- **`--split seed`**: Same validation set every run (reproducible, fair comparison)

---

## Directory Structure

```
server/
├── checkpoints/          ← Old random-split models (already trained)
│   ├── cnn_best.pt
│   ├── lstm_best.pt
│   ├── gru_best.pt
│   ├── rcnn_best.pt
│   └── textgcn_best.pt
│
├── checkpoints/retrain/  ← NEW seeded models (train here)
│   ├── cnn_best.pt       ← Will be created
│   ├── lstm_best.pt      ← Will be created
│   └── ...
│
├── logs/                 ← Old random-split logs
│   ├── cnn_20260503_024830.json
│   └── ...
│
├── logs/retrain/         ← NEW seeded logs
│   ├── cnn_20260503_143022.json  ← Will be created
│   └── ...
│
├── analytics/            ← Old random-split analytics
│   ├── cnn/
│   └── ...
│
└── analytics/retrain/    ← NEW seeded analytics
    ├── cnn/              ← Will be created
    └── ...
```

---

## Command Examples

### 1. Train with RANDOM split (old behavior)
```bash
# Single model
python training/train_model.py --model cnn --split random

# Output goes to:
# - checkpoints/cnn_best.pt
# - logs/cnn_TIMESTAMP.json
# - analytics/cnn/
```

### 2. Train with SEED split (new reproducible behavior)
```bash
# Single model with seed=42
python training/train_model.py --model cnn --split seed --seed 42 \
    --checkpoint-dir checkpoints/retrain \
    --log-dir logs/retrain \
    --analytics-dir analytics/retrain

# Output goes to:
# - checkpoints/retrain/cnn_best.pt
# - logs/retrain/cnn_TIMESTAMP.json
# - analytics/retrain/cnn/
```

### 3. Train ALL models with seed (recommended for fair comparison)
```bash
python training/train_model.py --model all --split seed --seed 42 \
    --checkpoint-dir checkpoints/retrain \
    --log-dir logs/retrain \
    --analytics-dir analytics/retrain

# Trains: CNN, LSTM, GRU, RCNN, TextGCN
# All use SAME train/val split (seed=42)
# All outputs go to retrain/ subdirectories
```

### 4. Quick test with fewer epochs
```bash
python training/train_model.py --model cnn --split seed --seed 42 \
    --epochs 3 \
    --checkpoint-dir checkpoints/retrain \
    --log-dir logs/retrain \
    --analytics-dir analytics/retrain
```

---

## What Each Flag Does

| Flag | Required? | Description | Example |
|------|-----------|-------------|---------|
| `--model` | ✅ Yes | Which model to train | `cnn`, `lstm`, `gru`, `rcnn`, `textgcn`, `all` |
| `--split` | ✅ Yes | Split mode | `random` or `seed` |
| `--seed` | ⚠️ If split=seed | Random seed number | `42` (default), `123`, `999`, etc. |
| `--epochs` | No | Number of epochs | `10` (default) |
| `--checkpoint-dir` | No | Where to save models | `checkpoints` (default) |
| `--log-dir` | No | Where to save logs | `logs` (default) |
| `--analytics-dir` | No | Where to save plots | `analytics` (default) |

---

## Recommended Workflow for Your Project

### Step 1: Train all models with seed=42 (for fair comparison)
```bash
cd server

# This will take 3-5 hours total
python training/train_model.py --model all --split seed --seed 42 \
    --checkpoint-dir checkpoints/retrain \
    --log-dir logs/retrain \
    --analytics-dir analytics/retrain \
    --epochs 10
```

### Step 2: Compare old (random) vs new (seeded) results
```bash
# Check old random results
python -c "
import json
from pathlib import Path
print('OLD RANDOM SPLIT RESULTS:')
for log in Path('logs').glob('*.json'):
    if 'retrain' not in str(log):
        with open(log) as f:
            data = json.load(f)
        best = max(data, key=lambda x: x['avg_accuracy'])
        print(f'{log.stem}: {best[\"avg_accuracy\"]:.4f}')
"

# Check new seeded results
python -c "
import json
from pathlib import Path
print('\nNEW SEEDED SPLIT RESULTS:')
for log in Path('logs/retrain').glob('*.json'):
    with open(log) as f:
        data = json.load(f)
    best = max(data, key=lambda x: x['avg_accuracy'])
    print(f'{log.stem}: {best[\"avg_accuracy\"]:.4f}')
"
```

### Step 3: Evaluate all models on same test set
```bash
python -c "
import torch
from torch.utils.data import DataLoader, TensorDataset
from pathlib import Path
import sys
sys.path.append('.')

from data.loader import CVELoader
from data.preprocessor import TextPreprocessor
from data.labels import LabelManager
from models.cnn import CNNEncoder
from models.lstm import LSTMEncoder
from models.gru import GRUEncoder
from models.rcnn import RCNNEncoder
from models.textgcn import TextGCNEncoder
from models.multitask import MultiTaskModel
from training.trainer import Trainer

# Load test data
loader = CVELoader('data/raw')
test_df = loader.load_year(2026)

preprocessor = TextPreprocessor.load('checkpoints/retrain/preprocessor.pkl')
label_manager = LabelManager.load('checkpoints/retrain/labels.pkl')

test_df = label_manager.transform(test_df)
test_x = [preprocessor.encode(text) for text in test_df['description']]

test_dataset = TensorDataset(
    torch.tensor(test_x),
    torch.tensor(test_df['type_label'].values),
    torch.tensor(test_df['severity_label'].values),
    torch.tensor(test_df['cwe_label'].values)
)
test_loader = DataLoader(test_dataset, batch_size=32)

vocab_size = len(preprocessor.vocab)
num_types = len(label_manager.type_encoder.classes_)
num_severities = len(label_manager.severity_encoder.classes_)
num_cwes = len(label_manager.cwe_encoder.classes_)

models = {
    'cnn': CNNEncoder(vocab_size),
    'lstm': LSTMEncoder(vocab_size),
    'gru': GRUEncoder(vocab_size),
    'rcnn': RCNNEncoder(vocab_size),
    'textgcn': TextGCNEncoder(vocab_size)
}

print('='*80)
print('TEST SET EVALUATION (All models on SAME 2026 data)')
print('='*80 + '\n')

for name, encoder in models.items():
    model = MultiTaskModel(encoder, num_types, num_severities, num_cwes)
    checkpoint = torch.load(f'checkpoints/retrain/{name}_best.pt', map_location='cpu')
    model.load_state_dict(checkpoint)
    
    trainer = Trainer(model, device='cpu')
    metrics = trainer.evaluate(test_loader)
    
    avg_acc = (metrics['accuracy_type'] + metrics['accuracy_severity'] + metrics['accuracy_cwe']) / 3
    
    print(f'{name.upper():10} | Avg: {avg_acc:.1%} | Type: {metrics[\"accuracy_type\"]:.1%} | Severity: {metrics[\"accuracy_severity\"]:.1%} | CWE: {metrics[\"accuracy_cwe\"]:.1%}')

print('\n' + '='*80)
"
```

---

## Understanding the Output

### During Training:
```
================================================================================
TRAINING CONFIGURATION
================================================================================
Model(s):        cnn
Split Mode:      seed (seed=42)
Epochs:          10
Training Years:  2023-2025
Test Year:       2026
Checkpoint Dir:  checkpoints/retrain
Log Dir:         logs/retrain
Analytics Dir:   analytics/retrain
================================================================================

Using SEEDED split with seed=42
Loaded 86288 CVEs from 2023
...

Epoch 1/10 - Train Loss: 5.0319, Val Loss: 3.7401, Acc: Type=0.657, Severity=0.673, CWE=0.636
...
```

### Files Created:
```
checkpoints/retrain/
├── cnn_best.pt              ← Best model weights
├── preprocessor.pkl         ← Vocabulary
└── labels.pkl               ← Label encoders

logs/retrain/
└── cnn_20260503_143022.json ← Training metrics per epoch

analytics/retrain/cnn/
├── confusion_matrix_type.png
├── confusion_matrix_severity.png
└── confusion_matrix_cwe.npy
```

---

## Why This Matters

### Old Approach (Random Split):
```
CNN:     trained on split A → 71.9% val accuracy
LSTM:    trained on split B → 70.5% val accuracy
Problem: Can't tell if CNN is better or just got easier validation set ❌
```

### New Approach (Seeded Split):
```
CNN:     trained on split A (seed=42) → 71.9% val accuracy
LSTM:    trained on split A (seed=42) → 70.5% val accuracy
Result:  Fair comparison - both tested on SAME validation set ✅
```

---

## FAQ

**Q: Do I need to retrain my old models?**
A: Not required, but recommended for fair comparison. Your old models work fine.

**Q: Why seed=42?**
A: It's a tradition in ML (from "Hitchhiker's Guide to the Galaxy"). Any number works (1, 100, 999).

**Q: Can I use a different seed?**
A: Yes! `--seed 123` or any number. Just use the SAME seed for all models you want to compare.

**Q: What if I forget --checkpoint-dir?**
A: It defaults to `checkpoints/` (overwrites old models). Always specify for retrain!

**Q: How long does training take?**
A: CNN: 20-40 min, LSTM: 45-90 min per epoch, GRU: 30-60 min, RCNN: 25-45 min, TextGCN: 20-40 min

**Q: Can I stop and resume training?**
A: No auto-resume. If you stop, you start from scratch. Back up checkpoints if needed.

---

## Quick Reference

### Train ONE model with seed (goes to retrain/)
```bash
python training/train_model.py --model cnn --split seed --seed 42 \
    --checkpoint-dir checkpoints/retrain \
    --log-dir logs/retrain \
    --analytics-dir analytics/retrain
```

### Train ALL models with seed (goes to retrain/)
```bash
python training/train_model.py --model all --split seed --seed 42 \
    --checkpoint-dir checkpoints/retrain \
    --log-dir logs/retrain \
    --analytics-dir analytics/retrain
```

### Train with random split (goes to default dirs)
```bash
python training/train_model.py --model cnn --split random
```

---

## For Your Report/Presentation

**What to say:**

> "To ensure fair model comparison, all models were retrained using a fixed random seed (seed=42), guaranteeing identical train/validation splits. This eliminates variance due to different validation sets and allows direct performance comparison. Additionally, all models are evaluated on the same held-out test set (2026 data) for final assessment."

**Show this table:**

| Model | Val Accuracy (seed=42) | Test Accuracy (2026) |
|-------|------------------------|----------------------|
| CNN | 71.9% | 70.5% |
| LSTM | 70.8% | 69.2% |
| GRU | 71.5% | 70.1% |
| RCNN | 70.3% | 68.9% |
| TextGCN | 69.9% | 68.5% |

*(Fill in with your actual results after training)*

---

**Good luck with your retraining! 🚀**
