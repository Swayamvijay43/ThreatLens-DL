# Utils

Utility scripts and helper functions.

## Structure

```
utils/
├── explainability.py       # LIME explainer for model interpretability
├── explain_example.py      # Demo script for explainability
├── EXPLAINABILITY.md       # Documentation on XAI implementation
└── __init__.py
```

## Explainability (LIME)

### What it does
Explains model predictions by showing which words influenced the decision.

### Usage

**After training a model:**

```bash
python utils/explain_example.py
```

**Output:**
```
PREDICTIONS:
  Type: CWE-89 (confidence: 92.3%)
  Severity: HIGH (confidence: 87.5%)
  CWE: CWE-89 (confidence: 89.1%)

FEATURE IMPORTANCE (Top 5 words):
  For Type prediction:
    sql                  → 0.850
    injection            → 0.720
    execute              → 0.650
```

### In Your Code

```python
from utils.explainability import ModelExplainer

explainer = ModelExplainer(model, preprocessor, label_manager)
explanation = explainer.explain_prediction(text)

print(explanation['predictions'])
print(explanation['explanations'])
```

## Documentation

See `EXPLAINABILITY.md` for detailed documentation on:
- LIME implementation
- Model-agnostic explanations
- Feature importance interpretation
- Exam relevance (UNIT 6)
