import json
import matplotlib.pyplot as plt
import sys
from pathlib import Path

# Add parent directories to path
sys.path.append(str(Path(__file__).parent.parent.parent))

def plot_training_logs(log_file, output_dir):
    """
    Read JSON logs and generate training graphs
    """
    with open(log_file, 'r') as f:
        history = json.load(f)
    
    epochs = [entry['epoch'] for entry in history]
    train_loss = [entry['train_loss'] for entry in history]
    val_loss = [entry['val_loss'] for entry in history]
    
    # Accuracy metrics
    acc_type = [entry['accuracy_type'] for entry in history]
    acc_severity = [entry['accuracy_severity'] for entry in history]
    acc_cwe = [entry['accuracy_cwe'] for entry in history]
    
    # F1 scores
    f1_type = [entry['f1_type'] for entry in history]
    f1_severity = [entry['f1_severity'] for entry in history]
    f1_cwe = [entry['f1_cwe'] for entry in history]
    
    # Precision
    precision_type = [entry['precision_type'] for entry in history]
    precision_severity = [entry['precision_severity'] for entry in history]
    precision_cwe = [entry['precision_cwe'] for entry in history]
    
    # Recall
    recall_type = [entry['recall_type'] for entry in history]
    recall_severity = [entry['recall_severity'] for entry in history]
    recall_cwe = [entry['recall_cwe'] for entry in history]
    
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # 1. Loss plot
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, train_loss, label='Train Loss', marker='o', linewidth=2)
    plt.plot(epochs, val_loss, label='Val Loss', marker='s', linewidth=2)
    plt.xlabel('Epoch', fontsize=12)
    plt.ylabel('Loss', fontsize=12)
    plt.title('Training and Validation Loss', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / 'loss.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 2. Accuracy plot
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, acc_type, label='Type Accuracy', marker='o', linewidth=2)
    plt.plot(epochs, acc_severity, label='Severity Accuracy', marker='s', linewidth=2)
    plt.plot(epochs, acc_cwe, label='CWE Accuracy', marker='^', linewidth=2)
    plt.xlabel('Epoch', fontsize=12)
    plt.ylabel('Accuracy', fontsize=12)
    plt.title('Task-wise Accuracy', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / 'accuracy.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 3. F1-Score plot
    plt.figure(figsize=(10, 6))
    plt.plot(epochs, f1_type, label='Type F1', marker='o', linewidth=2)
    plt.plot(epochs, f1_severity, label='Severity F1', marker='s', linewidth=2)
    plt.plot(epochs, f1_cwe, label='CWE F1', marker='^', linewidth=2)
    plt.xlabel('Epoch', fontsize=12)
    plt.ylabel('F1-Score', fontsize=12)
    plt.title('Task-wise F1-Score', fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_dir / 'f1_score.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    # 4. Precision-Recall plot (Type)
    fig, axes = plt.subplots(1, 3, figsize=(15, 5))
    
    # Type
    axes[0].plot(epochs, precision_type, label='Precision', marker='o', linewidth=2)
    axes[0].plot(epochs, recall_type, label='Recall', marker='s', linewidth=2)
    axes[0].plot(epochs, f1_type, label='F1-Score', marker='^', linewidth=2)
    axes[0].set_xlabel('Epoch', fontsize=11)
    axes[0].set_ylabel('Score', fontsize=11)
    axes[0].set_title('Type Classification', fontsize=12, fontweight='bold')
    axes[0].legend(fontsize=10)
    axes[0].grid(True, alpha=0.3)
    
    # Severity
    axes[1].plot(epochs, precision_severity, label='Precision', marker='o', linewidth=2)
    axes[1].plot(epochs, recall_severity, label='Recall', marker='s', linewidth=2)
    axes[1].plot(epochs, f1_severity, label='F1-Score', marker='^', linewidth=2)
    axes[1].set_xlabel('Epoch', fontsize=11)
    axes[1].set_ylabel('Score', fontsize=11)
    axes[1].set_title('Severity Classification', fontsize=12, fontweight='bold')
    axes[1].legend(fontsize=10)
    axes[1].grid(True, alpha=0.3)
    
    # CWE
    axes[2].plot(epochs, precision_cwe, label='Precision', marker='o', linewidth=2)
    axes[2].plot(epochs, recall_cwe, label='Recall', marker='s', linewidth=2)
    axes[2].plot(epochs, f1_cwe, label='F1-Score', marker='^', linewidth=2)
    axes[2].set_xlabel('Epoch', fontsize=11)
    axes[2].set_ylabel('Score', fontsize=11)
    axes[2].set_title('CWE Classification', fontsize=12, fontweight='bold')
    axes[2].legend(fontsize=10)
    axes[2].grid(True, alpha=0.3)
    
    plt.tight_layout()
    plt.savefig(output_dir / 'precision_recall.png', dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"\n✓ Plots saved to {output_dir}")
    print(f"  - loss.png")
    print(f"  - accuracy.png")
    print(f"  - f1_score.png")
    print(f"  - precision_recall.png")

if __name__ == '__main__':
    if len(sys.argv) < 2:
        print("Usage: python generate_plots.py <log_file> [output_dir]")
        print("\nExample:")
        print("  python analytics/scripts/generate_plots.py logs/cnn_20260503_021837.json analytics/cnn")
        sys.exit(1)
    
    log_file = sys.argv[1]
    output_dir = sys.argv[2] if len(sys.argv) > 2 else 'analytics/output'
    
    plot_training_logs(log_file, output_dir)
