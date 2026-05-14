"""
Example: Using LIME explainability for vulnerability predictions
Run after training a model
"""

import sys
from pathlib import Path
sys.path.append(str(Path(__file__).parent.parent))

import torch
from data.preprocessor import TextPreprocessor
from data.labels import LabelManager
from models.cnn import CNNEncoder
from models.multitask import MultiTaskModel
from utils.explainability import ModelExplainer

def explain_example():
    """Demonstrate LIME explanations on a sample CVE"""
    
    # Load trained model
    print("Loading model...")
    preprocessor = TextPreprocessor.load('checkpoints/preprocessor.pkl')
    label_manager = LabelManager.load('checkpoints/labels.pkl')
    
    vocab_size = len(preprocessor.vocab)
    num_types = len(label_manager.type_encoder.classes_)
    num_severities = len(label_manager.severity_encoder.classes_)
    num_cwes = len(label_manager.cwe_encoder.classes_)
    
    encoder = CNNEncoder(vocab_size)
    model = MultiTaskModel(encoder, num_types, num_severities, num_cwes)
    model.load_state_dict(torch.load('checkpoints/cnn_best.pt', map_location='cpu'))
    model.eval()
    
    # Create explainer
    explainer = ModelExplainer(model, preprocessor, label_manager)
    
    # Example CVE description
    text = """
    SQL injection vulnerability in the login form allows remote attackers 
    to execute arbitrary SQL commands via the username parameter
    """
    
    print("\n" + "="*60)
    print("EXPLAINABLE AI DEMONSTRATION")
    print("="*60)
    print(f"\nInput: {text.strip()}\n")
    
    # Get complete explanation
    explanation = explainer.explain_prediction(text)
    
    # Display predictions
    print("PREDICTIONS:")
    print(f"  Type: {explanation['predictions']['type']} "
          f"(confidence: {explanation['predictions']['confidence']['type']:.2%})")
    print(f"  Severity: {explanation['predictions']['severity']} "
          f"(confidence: {explanation['predictions']['confidence']['severity']:.2%})")
    print(f"  CWE: {explanation['predictions']['cwe']} "
          f"(confidence: {explanation['predictions']['confidence']['cwe']:.2%})")
    
    # Display feature importance
    print("\nFEATURE IMPORTANCE (Top 5 words):")
    
    print("\n  For Type prediction:")
    type_features = sorted(explanation['explanations']['type'].items(), 
                          key=lambda x: abs(x[1]), reverse=True)[:5]
    for word, score in type_features:
        direction = "→" if score > 0 else "←"
        print(f"    {word:20s} {direction} {abs(score):.3f}")
    
    print("\n  For Severity prediction:")
    severity_features = sorted(explanation['explanations']['severity'].items(), 
                               key=lambda x: abs(x[1]), reverse=True)[:5]
    for word, score in severity_features:
        direction = "→" if score > 0 else "←"
        print(f"    {word:20s} {direction} {abs(score):.3f}")
    
    print("\n  For CWE prediction:")
    cwe_features = sorted(explanation['explanations']['cwe'].items(), 
                         key=lambda x: abs(x[1]), reverse=True)[:5]
    for word, score in cwe_features:
        direction = "→" if score > 0 else "←"
        print(f"    {word:20s} {direction} {abs(score):.3f}")
    
    print("\n" + "="*60)
    print("INTERPRETATION:")
    print("  → = Word increases prediction confidence")
    print("  ← = Word decreases prediction confidence")
    print("  Higher score = More important for prediction")
    print("="*60 + "\n")

if __name__ == '__main__':
    explain_example()
