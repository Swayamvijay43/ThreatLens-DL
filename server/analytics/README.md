# Analytics

This folder contains scripts and outputs for training analysis and visualization.

## Structure

```
analytics/
├── scripts/
│   └── generate_plots.py    # Generate training visualizations
│
├── cnn/                      # CNN model analytics (auto-generated)
│   ├── loss.png
│   ├── accuracy.png
│   ├── f1_score.png
│   ├── precision_recall.png
│   ├── confusion_matrix_type.png
│   ├── confusion_matrix_severity.png
│   └── confusion_matrix_cwe.npy
│
├── lstm/                     # LSTM model analytics
├── gru/                      # GRU model analytics
└── ...
```

## Usage

### Generate Training Plots

After training completes, generate visualizations:

```bash
# From server directory
python analytics/scripts/generate_plots.py logs/cnn_20260503_021837.json analytics/cnn
```

**Generates:**
1. `loss.png` - Training and validation loss over epochs
2. `accuracy.png` - Task-wise accuracy (Type, Severity, CWE)
3. `f1_score.png` - Task-wise F1-scores
4. `precision_recall.png` - Precision, Recall, F1 for each task

### Confusion Matrices

Confusion matrices are automatically generated during training and saved to:
- `analytics/{model}/confusion_matrix_type.png`
- `analytics/{model}/confusion_matrix_severity.png`
- `analytics/{model}/confusion_matrix_cwe.npy`

## Plots Explained

### 1. Loss Plot
Shows how training and validation loss decrease over epochs.
- **Good:** Both decrease and converge
- **Overfitting:** Train loss decreases, val loss increases

### 2. Accuracy Plot
Shows classification accuracy for each task.
- **Type:** Vulnerability type classification
- **Severity:** LOW/MEDIUM/HIGH/CRITICAL
- **CWE:** CWE category classification

### 3. F1-Score Plot
Balanced metric considering both precision and recall.
- Better than accuracy for imbalanced datasets
- Macro-averaged across all classes

### 4. Precision-Recall Plot
Three subplots showing precision, recall, and F1 for each task.
- **Precision:** Of predicted positives, how many are correct?
- **Recall:** Of actual positives, how many did we find?
- **F1:** Harmonic mean of precision and recall

## Example Output

After running:
```bash
python analytics/scripts/generate_plots.py logs/cnn_20260503_021837.json analytics/cnn
```

You'll see:
```
✓ Plots saved to analytics/cnn
  - loss.png
  - accuracy.png
  - f1_score.png
  - precision_recall.png
```

## Comparing Models

Generate plots for each model:
```bash
python analytics/scripts/generate_plots.py logs/cnn_*.json analytics/cnn
python analytics/scripts/generate_plots.py logs/lstm_*.json analytics/lstm
python analytics/scripts/generate_plots.py logs/gru_*.json analytics/gru
```

Then compare the plots side-by-side to see which model performs best.
