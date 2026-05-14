"""
Quick test to verify data loading and preprocessing works
Run this before training to catch any issues early
"""

import sys
from pathlib import Path

# Add parent directory to path
sys.path.append(str(Path(__file__).parent.parent))

from data.loader import CVELoader
from data.preprocessor import TextPreprocessor
from data.labels import LabelManager

def test_data_pipeline():
    print("Testing data pipeline...\n")
    
    # Test 1: Load data (use absolute path from script location)
    print("1. Loading CVE data...")
    script_dir = Path(__file__).parent.parent
    data_path = script_dir / 'data' / 'raw'
    
    loader = CVELoader(data_path)
    df = loader.load_years(2023, 2026)
    print(f"   ✓ Loaded {len(df)} CVEs")
    print(f"   ✓ Columns: {list(df.columns)}")
    print(f"   ✓ Sample description: {df['description'].iloc[0][:100]}...\n")
    
    # Test 2: Build preprocessor
    print("2. Building text preprocessor...")
    preprocessor = TextPreprocessor()
    preprocessor.build_vocab(df['description'].tolist())
    print(f"   ✓ Vocabulary size: {len(preprocessor.vocab)}")
    
    # Test encoding
    sample_text = df['description'].iloc[0]
    encoded = preprocessor.encode(sample_text)
    print(f"   ✓ Encoded length: {len(encoded)}")
    print(f"   ✓ First 10 tokens: {encoded[:10]}\n")
    
    # Test 3: Build labels
    print("3. Building label encoders...")
    label_manager = LabelManager()
    df = label_manager.fit(df)
    df = label_manager.transform(df)
    
    print(f"   ✓ Severity classes: {list(label_manager.severity_encoder.classes_)}")
    print(f"   ✓ Number of types: {len(label_manager.type_encoder.classes_)}")
    print(f"   ✓ Number of CWEs: {len(label_manager.cwe_encoder.classes_)}")
    print(f"   ✓ Sample labels: type={df['type_label'].iloc[0]}, "
          f"severity={df['severity_label'].iloc[0]}, "
          f"cwe={df['cwe_label'].iloc[0]}\n")
    
    # Test 4: Check label distribution
    print("4. Label distribution:")
    print(f"   Severity: {df['severity'].value_counts().to_dict()}")
    print(f"   Top 5 types: {df['vuln_type'].value_counts().head().to_dict()}")
    print(f"   Top 5 CWEs: {df['cwe_clean'].value_counts().head().to_dict()}\n")
    
    print("✓ All tests passed! Ready to train.\n")
    print("Run: python training/train_model.py --model cnn --epochs 10")

if __name__ == '__main__':
    test_data_pipeline()
