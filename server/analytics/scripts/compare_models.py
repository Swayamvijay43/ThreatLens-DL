import json
import matplotlib.pyplot as plt
import numpy as np
from pathlib import Path
import sys

sys.path.append(str(Path(__file__).parent.parent.parent))

def compare_models(log_files, model_names, output_dir='analytics/comparison'):
    """
    Compare multiple models side by side
    
    log_files: list of paths to log JSON files
    model_names: list of model names (e.g., ['CNN', 'LSTM', 'GRU'])
    """
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Load all logs
    all_histories = []
    for log_file in log_files:
        with open(log_file, 'r') as f:
            all_histories.append(json.load(f))
    
    # Get final epoch metrics for each model
    final_metrics = []
    for history in all_histories:
        final_epoch = history[-1]
        final_metrics.append(final_epoch)
    
    # 1. Bar chart: Final Accuracy Comparison
    fig, ax = plt.subplots(figsize=(12, 6))
    
    x = np.arange(len(model_names))
    width = 0.25
    
    type_acc = [m['accuracy_type'] for m in final_metrics]
    severity_acc = [m['accuracy_severity'] for m in final_metrics]
    cwe_acc = [m['accuracy_cwe'] for m in final_metrics]
    
    ax.bar(x - width, type_acc, width, label='Type', alpha=0.8)
    ax.bar(x, severity_acc, width, label='Severity', alpha=0.8)
    ax.bar(x + width, cwe_acc, width, label='CWE', alpha=0.8)
    
    ax.set_xlabel('Model', fontsize=12)
    ax.set_ylabel('Accuracy', fontsize=12)
    ax.set_title('Final Accuracy Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(model_names)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'accuracy_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 2. Bar chart: Final F1-Score Comparison
    fig, ax = plt.subplots(figsize=(12, 6))
    
    type_f1 = [m['f1_type'] for m in final_metrics]
    severity_f1 = [m['f1_severity'] for m in final_metrics]
    cwe_f1 = [m['f1_cwe'] for m in final_metrics]
    
    ax.bar(x - width, type_f1, width, label='Type', alpha=0.8)
    ax.bar(x, severity_f1, width, label='Severity', alpha=0.8)
    ax.bar(x + width, cwe_f1, width, label='CWE', alpha=0.8)
    
    ax.set_xlabel('Model', fontsize=12)
    ax.set_ylabel('F1-Score', fontsize=12)
    ax.set_title('Final F1-Score Comparison', fontsize=14, fontweight='bold')
    ax.set_xticks(x)
    ax.set_xticklabels(model_names)
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'f1_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 3. Line chart: Training Loss Convergence
    fig, ax = plt.subplots(figsize=(12, 6))
    
    for history, name in zip(all_histories, model_names):
        epochs = [e['epoch'] for e in history]
        train_loss = [e['train_loss'] for e in history]
        ax.plot(epochs, train_loss, marker='o', label=name, linewidth=2)
    
    ax.set_xlabel('Epoch', fontsize=12)
    ax.set_ylabel('Training Loss', fontsize=12)
    ax.set_title('Training Loss Convergence', fontsize=14, fontweight='bold')
    ax.legend(fontsize=11)
    ax.grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'loss_convergence.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 4. Summary table
    fig, ax = plt.subplots(figsize=(14, 6))
    ax.axis('tight')
    ax.axis('off')
    
    table_data = [['Model', 'Type Acc', 'Severity Acc', 'CWE Acc', 'Type F1', 'Severity F1', 'CWE F1', 'Avg Acc']]
    
    for name, metrics in zip(model_names, final_metrics):
        row = [
            name,
            f"{metrics['accuracy_type']:.3f}",
            f"{metrics['accuracy_severity']:.3f}",
            f"{metrics['accuracy_cwe']:.3f}",
            f"{metrics['f1_type']:.3f}",
            f"{metrics['f1_severity']:.3f}",
            f"{metrics['f1_cwe']:.3f}",
            f"{metrics['avg_accuracy']:.3f}"
        ]
        table_data.append(row)
    
    table = ax.table(cellText=table_data, cellLoc='center', loc='center',
                    colWidths=[0.12, 0.11, 0.13, 0.11, 0.11, 0.13, 0.11, 0.11])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    table.scale(1, 2)
    
    # Style header row
    for i in range(len(table_data[0])):
        table[(0, i)].set_facecolor('#4CAF50')
        table[(0, i)].set_text_props(weight='bold', color='white')
    
    # Alternate row colors
    for i in range(1, len(table_data)):
        for j in range(len(table_data[0])):
            if i % 2 == 0:
                table[(i, j)].set_facecolor('#f0f0f0')
    
    plt.title('Model Performance Summary', fontsize=14, fontweight='bold', pad=20)
    plt.tight_layout()
    plt.savefig(output_dir / 'summary_table.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 5. Precision-Recall comparison
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    tasks = ['type', 'severity', 'cwe']
    task_names = ['Type', 'Severity', 'CWE']
    
    for idx, (task, task_name) in enumerate(zip(tasks, task_names)):
        precision = [m[f'precision_{task}'] for m in final_metrics]
        recall = [m[f'recall_{task}'] for m in final_metrics]
        f1 = [m[f'f1_{task}'] for m in final_metrics]
        
        x = np.arange(len(model_names))
        width = 0.25
        
        axes[idx].bar(x - width, precision, width, label='Precision', alpha=0.8)
        axes[idx].bar(x, recall, width, label='Recall', alpha=0.8)
        axes[idx].bar(x + width, f1, width, label='F1', alpha=0.8)
        
        axes[idx].set_xlabel('Model', fontsize=11)
        axes[idx].set_ylabel('Score', fontsize=11)
        axes[idx].set_title(f'{task_name} Classification', fontsize=12, fontweight='bold')
        axes[idx].set_xticks(x)
        axes[idx].set_xticklabels(model_names, rotation=15)
        axes[idx].legend(fontsize=10)
        axes[idx].grid(True, alpha=0.3, axis='y')
    
    plt.tight_layout()
    plt.savefig(output_dir / 'precision_recall_comparison.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\n✓ Comparison plots saved to {output_dir}")
    print(f"  - accuracy_comparison.png")
    print(f"  - f1_comparison.png")
    print(f"  - loss_convergence.png")
    print(f"  - summary_table.png")
    print(f"  - precision_recall_comparison.png")
    
    # Print summary to console
    print(f"\n{'='*80}")
    print("MODEL COMPARISON SUMMARY")
    print(f"{'='*80}")
    print(f"{'Model':<10} {'Type Acc':<10} {'Severity Acc':<14} {'CWE Acc':<10} {'Avg Acc':<10}")
    print(f"{'-'*80}")
    for name, metrics in zip(model_names, final_metrics):
        print(f"{name:<10} {metrics['accuracy_type']:<10.3f} {metrics['accuracy_severity']:<14.3f} "
              f"{metrics['accuracy_cwe']:<10.3f} {metrics['avg_accuracy']:<10.3f}")
    print(f"{'='*80}\n")

if __name__ == '__main__':
    if len(sys.argv) < 3:
        print("Usage: python compare_models.py <log_file1> <log_file2> [log_file3] ...")
        print("\nExample:")
        print("  python analytics/scripts/compare_models.py logs/cnn_*.json logs/lstm_*.json logs/gru_*.json")
        print("\nOr specify model names:")
        print("  python analytics/scripts/compare_models.py logs/cnn_*.json logs/lstm_*.json --names CNN LSTM")
        sys.exit(1)
    
    # Parse arguments
    log_files = []
    model_names = []
    
    i = 1
    while i < len(sys.argv):
        if sys.argv[i] == '--names':
            # Remaining args are model names
            model_names = sys.argv[i+1:]
            break
        else:
            log_files.append(sys.argv[i])
            i += 1
    
    # Auto-generate names if not provided
    if not model_names:
        model_names = []
        for log_file in log_files:
            # Extract model name from filename (e.g., cnn_20260503_024838.json -> CNN)
            filename = Path(log_file).stem
            model_name = filename.split('_')[0].upper()
            model_names.append(model_name)
    
    if len(log_files) != len(model_names):
        print(f"Error: Number of log files ({len(log_files)}) doesn't match number of names ({len(model_names)})")
        sys.exit(1)
    
    compare_models(log_files, model_names)
