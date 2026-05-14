# Explainable AI (XAI) Implementation

## Overview

This project implements **LIME (Local Interpretable Model-agnostic Explanations)** to provide interpretability for vulnerability predictions. This addresses UNIT 6 of the syllabus.

## Why Explainability Matters

**Problem:** Deep learning models are "black boxes"
- Security analysts need to understand WHY a vulnerability was classified
- Regulatory compliance (GDPR) requires explainable decisions
- Trust and transparency in automated triage

**Solution:** LIME provides local explanations
- Shows which words influenced each prediction
- Model-agnostic (works with any model)
- Human-interpretable feature importance

## Implementation

### 1. LIME Explainer

**Location:** `utils/explainability.py`

**How it works:**
1. Takes a CVE description
2. Generates perturbed versions (removes words)
3. Gets model predictions for each version
4. Fits a simple linear model locally
5. Shows which words matter most

**Example:**
```python
from utils.explainability import ModelExplainer

explainer = ModelExplainer(model, preprocessor, label_manager)
explanation = explainer.explain_prediction(text)

# Output:
# "sql" → +0.85 (strongly predicts SQL Injection)
# "injection" → +0.72 (confirms SQL Injection)
# "remote" → +0.45 (increases severity)
```

### 2. Feature Importance

**Three separate explanations:**
- **Type prediction:** Which words indicate vulnerability type?
- **Severity prediction:** Which words suggest HIGH vs LOW severity?
- **CWE prediction:** Which words map to specific CWE categories?

**Interpretation:**
- **Positive score:** Word increases prediction confidence
- **Negative score:** Word decreases prediction confidence
- **Magnitude:** How important the word is

### 3. Usage

**After training, run:**
```bash
python utils/explain_example.py
```

**Output example:**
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
    commands             → 0.580
    database             → 0.520

  For Severity prediction:
    remote               → 0.780
    arbitrary            → 0.690
    execute              → 0.620
    attackers            → 0.550
    allows               → 0.480
```

## Metrics Enhancement

### Precision and Recall

**Added to trainer:**
- **Precision:** Of all predicted positives, how many are correct?
- **Recall:** Of all actual positives, how many did we find?
- **F1-Score:** Harmonic mean of precision and recall

**Why both matter:**
- High precision = Few false alarms
- High recall = Don't miss vulnerabilities
- F1 balances both

**Logged in training:**
```json
{
  "epoch": 10,
  "accuracy_type": 0.72,
  "precision_type": 0.68,
  "recall_type": 0.71,
  "f1_type": 0.69
}
```

### Confusion Matrices

**Generated automatically after training:**
- `analytics/{model}/confusion_matrix_type.png`
- `analytics/{model}/confusion_matrix_severity.png`
- `analytics/{model}/confusion_matrix_cwe.npy`

**What they show:**
- Diagonal = Correct predictions
- Off-diagonal = Misclassifications
- Reveals which classes are confused

**Example interpretation:**
```
         Predicted
         SQL  XSS  Other
Actual
SQL      850   20    30
XSS       15  780    25
Other     35   30   715
```
- SQL often misclassified as "Other" (30 cases)
- XSS rarely confused with SQL (15 cases)

## Comparison: Model-Specific vs Model-Agnostic

### Model-Specific (Not Used)
- Attention weights (LSTM)
- Gradient-based (Integrated Gradients)
- Only works for specific architectures

### Model-Agnostic (LIME - Used)
- Works with ANY model (CNN, LSTM, BERT)
- Consistent explanations across models
- Easier to implement and understand

## Exam Relevance

**UNIT 6 Coverage:**
✅ Introduction to Explainable AI
✅ Model-Agnostic methods (LIME)
✅ Local interpretability
✅ Feature importance

**Bonus points:**
- Implemented for multi-task learning (3 tasks)
- Provides actionable insights for analysts
- Addresses bias and fairness (can detect biased features)

## Limitations and Future Work

**Current limitations:**
1. LIME is local (explains one prediction at a time)
2. Computationally expensive (generates many perturbed samples)
3. Explanations can vary slightly between runs

**Future enhancements:**
1. **SHAP:** Global feature importance across all predictions
2. **Counterfactual explanations:** "If we change X to Y, prediction becomes Z"
3. **Attention visualization:** For LSTM/BERT models

## References

- Ribeiro et al. (2016). "Why Should I Trust You?: Explaining the Predictions of Any Classifier"
- Lundberg & Lee (2017). "A Unified Approach to Interpreting Model Predictions" (SHAP)
- Molnar (2020). "Interpretable Machine Learning"
