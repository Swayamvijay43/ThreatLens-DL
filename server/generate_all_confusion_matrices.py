"""
Generate confusion matrices for all trained models
Loads checkpoints and creates 3 confusion matrices per model (type, severity, CWE)
"""

import torch
from torch.utils.data import DataLoader, TensorDataset
from pathlib import Path
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.metrics import confusion_matrix
import sys

sys.path.append(str(Path(__file__).parent))

from data.loader import CVELoader
from data.preprocessor import TextPreprocessor
from data.labels import LabelManager
from models.cnn import CNNEncoder
from models.lstm import LSTMEncoder
from models.gru import GRUEncoder
from models.rcnn import RCNNEncoder
from models.textgcn import TextGCNEncoder
from models.multitask import MultiTaskModel

def load_data():
    """Load and prepare test data"""
    print("Loading data...")
    loader = CVELoader('data/raw')
    df = loader.load_years(2023, 2026)
    
    # Load saved preprocessor and labels
    preprocessor = TextPreprocessor.load('checkpoints/preprocessor.pkl')
    label_manager = LabelManager.load('checkpoints/labels.pkl')
    
    # Transform data
    df = label_manager.transform(df)
    
    # Encode texts
    X = [preprocessor.encode(text) for text in df['description']]
    
    # Create dataset
    dataset = TensorDataset(
        torch.tensor(X),
        torch.tensor(df['type_label'].values),
        torch.tensor(df['severity_label'].values),
        torch.tensor(df['cwe_label'].values)
    )
    
    # Use 15% as test set (same as training split)
    test_size = int(0.15 * len(dataset))
    train_size = len(dataset) - test_size
    _, test_dataset = torch.utils.data.random_split(dataset, [train_size, test_size])
    
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)
    
    print(f"Test set: {len(test_dataset)} samples")
    return test_loader, preprocessor, label_manager

def get_predictions(model, test_loader, device):
    """Get predictions from model"""
    model.eval()
    
    type_preds, type_labels = [], []
    severity_preds, severity_labels = [], []
    cwe_preds, cwe_labels = [], []
    
    with torch.no_grad():
        for batch in test_loader:
            x, type_y, severity_y, cwe_y = [b.to(device) for b in batch]
            type_logits, severity_logits, cwe_logits = model(x)
            
            type_pred = torch.argmax(type_logits, dim=1)
            severity_pred = torch.argmax(severity_logits, dim=1)
            cwe_pred = torch.argmax(cwe_logits, dim=1)
            
            type_preds.extend(type_pred.cpu().numpy())
            type_labels.extend(type_y.cpu().numpy())
            severity_preds.extend(severity_pred.cpu().numpy())
            severity_labels.extend(severity_y.cpu().numpy())
            cwe_preds.extend(cwe_pred.cpu().numpy())
            cwe_labels.extend(cwe_y.cpu().numpy())
    
    return {
        'type': (type_labels, type_preds),
        'severity': (severity_labels, severity_preds),
        'cwe': (cwe_labels, cwe_preds)
    }

def plot_confusion_matrix(y_true, y_pred, labels, title, save_path):
    """Plot and save confusion matrix"""
    cm = confusion_matrix(y_true, y_pred)
    
    plt.figure(figsize=(12, 10))
    
    # For severity (small number of classes), show labels
    if len(labels) <= 10:
        sns.heatmap(cm, annot=True, fmt='d', cmap='Blues', 
                   xticklabels=labels, yticklabels=labels)
    else:
        # For type and CWE (many classes), no labels
        sns.heatmap(cm, annot=False, cmap='Blues', fmt='d')
    
    plt.title(title, fontsize=14, fontweight='bold')
    plt.ylabel('True Label', fontsize=12)
    plt.xlabel('Predicted Label', fontsize=12)
    plt.tight_layout()
    plt.savefig(save_path, dpi=150, bbox_inches='tight')
    plt.close()
    
    print(f"  ✓ {save_path.name}")

def generate_matrices_for_model(model_name, test_loader, preprocessor, label_manager, device, output_dir):
    """Generate all 3 confusion matrices for one model"""
    print(f"\n{'='*60}")
    print(f"Processing: {model_name.upper()}")
    print(f"{'='*60}")
    
    checkpoint_path = Path('checkpoints') / f'{model_name}_best.pt'
    
    if not checkpoint_path.exists():
        print(f"  ✗ Checkpoint not found: {checkpoint_path}")
        return
    
    # Load model
    vocab_size = len(preprocessor.vocab)
    num_types = len(label_manager.type_encoder.classes_)
    num_severities = len(label_manager.severity_encoder.classes_)
    num_cwes = len(label_manager.cwe_encoder.classes_)
    
    encoders = {
        'cnn': lambda: CNNEncoder(vocab_size),
        'lstm': lambda: LSTMEncoder(vocab_size),
        'gru': lambda: GRUEncoder(vocab_size),
        'rcnn': lambda: RCNNEncoder(vocab_size),
        'textgcn': lambda: TextGCNEncoder(vocab_size)
    }
    
    encoder = encoders[model_name]()
    model = MultiTaskModel(encoder, num_types, num_severities, num_cwes)
    model.load_state_dict(torch.load(checkpoint_path, map_location=device))
    model.to(device)
    
    print(f"  ✓ Model loaded")
    
    # Get predictions
    print("  → Running inference...")
    predictions = get_predictions(model, test_loader, device)
    
    # Generate confusion matrices
    print("  → Generating confusion matrices...")
    
    # Type
    plot_confusion_matrix(
        predictions['type'][0], 
        predictions['type'][1],
        label_manager.type_encoder.classes_,
        f'{model_name.upper()} - Vulnerability Type',
        output_dir / f'{model_name}_type.png'
    )
    
    # Severity
    plot_confusion_matrix(
        predictions['severity'][0], 
        predictions['severity'][1],
        label_manager.severity_encoder.classes_,
        f'{model_name.upper()} - Severity',
        output_dir / f'{model_name}_severity.png'
    )
    
    # CWE
    plot_confusion_matrix(
        predictions['cwe'][0], 
        predictions['cwe'][1],
        label_manager.cwe_encoder.classes_,
        f'{model_name.upper()} - CWE',
        output_dir / f'{model_name}_cwe.png'
    )
    
    # Also save CWE as numpy array
    cm_cwe = confusion_matrix(predictions['cwe'][0], predictions['cwe'][1])
    np.save(output_dir / f'{model_name}_cwe.npy', cm_cwe)
    print(f"  ✓ {model_name}_cwe.npy")

def main():
    """Generate confusion matrices for all models"""
    print("\n" + "="*60)
    print("CONFUSION MATRIX GENERATOR")
    print("="*60)
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Device: {device}\n")
    
    # Create output directory
    output_dir = Path('analytics/conf')
    output_dir.mkdir(parents=True, exist_ok=True)
    print(f"Output directory: {output_dir}\n")
    
    # Load data once
    test_loader, preprocessor, label_manager = load_data()
    
    # Process each model
    models = ['cnn', 'lstm', 'gru', 'rcnn', 'textgcn']
    
    for model_name in models:
        try:
            generate_matrices_for_model(model_name, test_loader, preprocessor, label_manager, device, output_dir)
        except Exception as e:
            print(f"  ✗ Error processing {model_name}: {e}")
    
    print("\n" + "="*60)
    print("✓ ALL CONFUSION MATRICES GENERATED!")
    print("="*60)
    print(f"\nOutput location: {output_dir}/")
    print("\nGenerated files:")
    for model_name in models:
        print(f"  - {model_name}_type.png")
        print(f"  - {model_name}_severity.png")
        print(f"  - {model_name}_cwe.png")
        print(f"  - {model_name}_cwe.npy")
    print()

if __name__ == '__main__':
    main()
