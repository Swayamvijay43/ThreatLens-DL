import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path

# Load all model logs
logs_dir = Path("c:/JJ/Sem-6/PEC-AIML/Project/server/logs")

models = {
    'CNN': 'cnn_20260503_024830.json',
    'LSTM': 'lstm_20260503_024901.json',
    'GRU': 'gru_20260503_024838.json',
    'RCNN': 'rcnn_20260503_030532.json',
    'TextGCN': 'textgcn_20260503_030433.json',
    'BERT': 'bert_20260508_004636.json',
    'SecureBERT': 'securebert_20260508_234835.json'
}

data = {}
for name, filename in models.items():
    with open(logs_dir / filename, 'r') as f:
        data[name] = json.load(f)

# Set style
plt.style.use('seaborn-v0_8-darkgrid')
colors = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2']

# Create output directory
output_dir = Path("c:/JJ/Sem-6/PEC-AIML/Project/server/graphs")
output_dir.mkdir(parents=True, exist_ok=True)

# ============================================================================
# FIGURE 1: Training and Validation Loss Comparison (All Models)
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))
for idx, (name, log) in enumerate(data.items()):
    epochs = [entry['epoch'] for entry in log]
    train_loss = [entry['train_loss'] for entry in log]
    val_loss = [entry['val_loss'] for entry in log]
    
    ax.plot(epochs, train_loss, '--', color=colors[idx], alpha=0.6, linewidth=1.5)
    ax.plot(epochs, val_loss, '-', color=colors[idx], label=name, linewidth=2)

ax.set_xlabel('Epoch', fontsize=12, fontweight='bold')
ax.set_ylabel('Loss', fontsize=12, fontweight='bold')
ax.set_title('Training and Validation Loss Comparison Across All Models', fontsize=14, fontweight='bold')
ax.legend(loc='upper right', fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / 'fig1_loss_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# ============================================================================
# FIGURE 2: Average Accuracy Progression (All Models)
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))
for idx, (name, log) in enumerate(data.items()):
    epochs = [entry['epoch'] for entry in log]
    avg_acc = [entry['avg_accuracy'] * 100 for entry in log]
    ax.plot(epochs, avg_acc, '-o', color=colors[idx], label=name, linewidth=2, markersize=5)

ax.set_xlabel('Epoch', fontsize=12, fontweight='bold')
ax.set_ylabel('Average Accuracy (%)', fontsize=12, fontweight='bold')
ax.set_title('Average Accuracy Progression Across All Models', fontsize=14, fontweight='bold')
ax.legend(loc='lower right', fontsize=10)
ax.grid(True, alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / 'fig2_accuracy_progression.png', dpi=300, bbox_inches='tight')
plt.close()

# ============================================================================
# FIGURE 3: Task-Specific Accuracy Comparison (Final Epoch)
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))
model_names = list(data.keys())
severity_acc = [data[name][-1]['accuracy_severity'] * 100 for name in model_names]
cwe_acc = [data[name][-1]['accuracy_cwe'] * 100 for name in model_names]

x = np.arange(len(model_names))
width = 0.35

bars1 = ax.bar(x - width/2, severity_acc, width, label='Severity', color='#ff7f0e', alpha=0.8)
bars2 = ax.bar(x + width/2, cwe_acc, width, label='CWE', color='#2ca02c', alpha=0.8)

ax.set_xlabel('Model', fontsize=12, fontweight='bold')
ax.set_ylabel('Accuracy (%)', fontsize=12, fontweight='bold')
ax.set_title('Task-Specific Accuracy Comparison (Final Epoch)', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(model_names, rotation=15, ha='right')
ax.legend(fontsize=10)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / 'fig3_task_accuracy_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# ============================================================================
# FIGURE 4: F1-Score Comparison (Final Epoch)
# ============================================================================
fig, ax = plt.subplots(figsize=(12, 6))
severity_f1 = [data[name][-1]['f1_severity'] for name in model_names]
cwe_f1 = [data[name][-1]['f1_cwe'] for name in model_names]

x = np.arange(len(model_names))
width = 0.35

bars1 = ax.bar(x - width/2, severity_f1, width, label='Severity', color='#8c564b', alpha=0.8)
bars2 = ax.bar(x + width/2, cwe_f1, width, label='CWE', color='#e377c2', alpha=0.8)

ax.set_xlabel('Model', fontsize=12, fontweight='bold')
ax.set_ylabel('Macro F1-Score', fontsize=12, fontweight='bold')
ax.set_title('Task-Specific F1-Score Comparison (Final Epoch)', fontsize=14, fontweight='bold')
ax.set_xticks(x)
ax.set_xticklabels(model_names, rotation=15, ha='right')
ax.legend(fontsize=10)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / 'fig4_f1_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# ============================================================================
# FIGURE 5: Precision-Recall Comparison (Final Epoch)
# ============================================================================
fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))

# Precision
severity_prec = [data[name][-1]['precision_severity'] for name in model_names]
cwe_prec = [data[name][-1]['precision_cwe'] for name in model_names]

x = np.arange(len(model_names))
width = 0.35

ax1.bar(x - width/2, severity_prec, width, label='Severity', color='#ff7f0e', alpha=0.8)
ax1.bar(x + width/2, cwe_prec, width, label='CWE', color='#2ca02c', alpha=0.8)
ax1.set_xlabel('Model', fontsize=12, fontweight='bold')
ax1.set_ylabel('Precision', fontsize=12, fontweight='bold')
ax1.set_title('Precision Comparison', fontsize=13, fontweight='bold')
ax1.set_xticks(x)
ax1.set_xticklabels(model_names, rotation=15, ha='right')
ax1.legend(fontsize=9)
ax1.grid(True, axis='y', alpha=0.3)

# Recall
severity_rec = [data[name][-1]['recall_severity'] for name in model_names]
cwe_rec = [data[name][-1]['recall_cwe'] for name in model_names]

ax2.bar(x - width/2, severity_rec, width, label='Severity', color='#ff7f0e', alpha=0.8)
ax2.bar(x + width/2, cwe_rec, width, label='CWE', color='#2ca02c', alpha=0.8)
ax2.set_xlabel('Model', fontsize=12, fontweight='bold')
ax2.set_ylabel('Recall', fontsize=12, fontweight='bold')
ax2.set_title('Recall Comparison', fontsize=13, fontweight='bold')
ax2.set_xticks(x)
ax2.set_xticklabels(model_names, rotation=15, ha='right')
ax2.legend(fontsize=9)
ax2.grid(True, axis='y', alpha=0.3)

plt.tight_layout()
plt.savefig(output_dir / 'fig5_precision_recall_comparison.png', dpi=300, bbox_inches='tight')
plt.close()

# ============================================================================
# FIGURE 6: Overall Performance Heatmap
# ============================================================================
fig, ax = plt.subplots(figsize=(8, 8))

metrics = ['Accuracy\nSeverity', 'Accuracy\nCWE', 
           'F1\nSeverity', 'F1\nCWE']

heatmap_data = []
for name in model_names:
    final = data[name][-1]
    row = [
        final['accuracy_severity'] * 100,
        final['accuracy_cwe'] * 100,
        final['f1_severity'] * 100,
        final['f1_cwe'] * 100
    ]
    heatmap_data.append(row)

heatmap_data = np.array(heatmap_data)
im = ax.imshow(heatmap_data, cmap='YlGnBu', aspect='auto', vmin=0, vmax=100)

ax.set_xticks(np.arange(len(metrics)))
ax.set_yticks(np.arange(len(model_names)))
ax.set_xticklabels(metrics, fontsize=10)
ax.set_yticklabels(model_names, fontsize=10)

# Add text annotations
for i in range(len(model_names)):
    for j in range(len(metrics)):
        text = ax.text(j, i, f'{heatmap_data[i, j]:.1f}',
                      ha="center", va="center", color="black", fontsize=9)

ax.set_title('Overall Performance Heatmap (Final Epoch)', fontsize=14, fontweight='bold', pad=20)
cbar = plt.colorbar(im, ax=ax)
cbar.set_label('Score (%)', rotation=270, labelpad=20, fontsize=11)
plt.tight_layout()
plt.savefig(output_dir / 'fig6_performance_heatmap.png', dpi=300, bbox_inches='tight')
plt.close()

# ============================================================================
# FIGURE 7: Best Model Performance Summary
# ============================================================================
fig, ax = plt.subplots(figsize=(8, 6))

best_model = 'SecureBERT'
best_data = data[best_model][-1]

categories = ['Severity\nAccuracy', 'CWE\nAccuracy',
              'Severity\nF1', 'CWE\nF1']
values = [
    best_data['accuracy_severity'] * 100,
    best_data['accuracy_cwe'] * 100,
    best_data['f1_severity'] * 100,
    best_data['f1_cwe'] * 100
]

bars = ax.bar(categories, values, color=['#1f77b4', '#1f77b4', 
                                          '#ff7f0e', '#ff7f0e'], alpha=0.8)

for bar, val in zip(bars, values):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{val:.1f}%', ha='center', va='bottom', fontsize=10, fontweight='bold')

ax.set_ylabel('Score (%)', fontsize=12, fontweight='bold')
ax.set_title(f'Best Model Performance: {best_model}', fontsize=14, fontweight='bold')
ax.set_ylim(0, 100)
ax.grid(True, axis='y', alpha=0.3)
plt.tight_layout()
plt.savefig(output_dir / 'fig7_best_model_summary.png', dpi=300, bbox_inches='tight')
plt.close()

print(f"All figures saved to {output_dir}")
print("\nGenerated figures:")
print("1. fig1_loss_comparison.png - Training/Validation loss for all models")
print("2. fig2_accuracy_progression.png - Accuracy progression over epochs")
print("3. fig3_task_accuracy_comparison.png - Task-specific accuracy comparison")
print("4. fig4_f1_comparison.png - F1-score comparison")
print("5. fig5_precision_recall_comparison.png - Precision and Recall comparison")
print("6. fig6_performance_heatmap.png - Overall performance heatmap")
print("7. fig7_best_model_summary.png - Best model (SecureBERT) summary")
