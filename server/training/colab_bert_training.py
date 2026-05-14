"""
Complete Google Colab Training Script for BERT/SecureBERT
Upload this as a .ipynb notebook to Colab with GPU enabled

Instructions:
1. Go to colab.research.google.com
2. Runtime → Change runtime type → GPU (T4)
3. Upload this file or copy-paste cells
4. Upload your 4 NVD JSON files to data/raw/
5. Run all cells
"""

# ============================================================================
# CELL 1: Setup and Install Dependencies
# ============================================================================
!pip install -q torch transformers scikit-learn pandas matplotlib seaborn lime

import torch
print(f"PyTorch version: {torch.__version__}")
print(f"CUDA available: {torch.cuda.is_available()}")
if torch.cuda.is_available():
    print(f"GPU: {torch.cuda.get_device_name(0)}")
else:
    print("WARNING: No GPU detected!")

# ============================================================================
# CELL 2: Create Directory Structure
# ============================================================================
!mkdir -p data/raw
!mkdir -p checkpoints
!mkdir -p logs
!mkdir -p analytics

print("✓ Directories created")

# ============================================================================
# CELL 3: Upload Data Files
# ============================================================================
from google.colab import files
import shutil

print("Upload your 4 NVD JSON files (nvdcve-2.0-2023.json, etc.)")
uploaded = files.upload()

# Move to data/raw
for filename in uploaded.keys():
    shutil.move(filename, f'data/raw/{filename}')
    print(f"✓ Moved {filename} to data/raw/")

# ============================================================================
# CELL 4: Data Loader
# ============================================================================
import json
import pandas as pd
from pathlib import Path

class CVELoader:
    """Load CVE data from NVD JSON files with error handling"""
    
    def __init__(self, data_dir="data/raw"):
        self.data_dir = Path(data_dir)
    
    def load_year(self, year):
        file_path = self.data_dir / f"nvdcve-2.0-{year}.json"
        
        if not file_path.exists():
            raise FileNotFoundError(f"No data file for year {year}")
        
        print(f"Loading {file_path.name}...")
        
        # Try loading with error handling
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
        except json.JSONDecodeError as e:
            print(f"⚠️  JSON decode error in {year}: {e}")
            print(f"Attempting to fix and reload...")
            
            # Try reading line by line and fixing
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()
                
                # Try to fix common issues
                content = content.replace('\n', ' ')  # Remove newlines
                content = content.replace('\\', '\\\\')  # Escape backslashes
                
                data = json.loads(content)
            except:
                print(f"❌ Could not fix {year}. Skipping this file.")
                return pd.DataFrame()
        
        records = []
        vulnerabilities = data.get('vulnerabilities', [])
        
        print(f"Processing {len(vulnerabilities)} vulnerabilities...")
        
        for idx, item in enumerate(vulnerabilities):
            try:
                cve = item.get('cve', {})
                cve_id = cve.get('id', '')
                
                # Extract description
                descriptions = cve.get('descriptions', [])
                desc_text = ''
                for d in descriptions:
                    if d.get('lang') == 'en':
                        desc_text = d.get('value', '')
                        break
                
                if not desc_text:
                    continue
                
                # Extract CVSS metrics
                metrics = cve.get('metrics', {})
                cvss_data = None
                
                # Try different CVSS versions
                for version in ['cvssMetricV31', 'cvssMetricV30', 'cvssMetricV2']:
                    if version in metrics and metrics[version]:
                        cvss_data = metrics[version][0]
                        break
                
                if not cvss_data:
                    continue
                
                cvss_score = cvss_data.get('cvssData', {}).get('baseScore', None)
                cvss_severity = cvss_data.get('cvssData', {}).get('baseSeverity', None)
                
                if cvss_score is None:
                    continue
                
                # Extract CWE
                weaknesses = cve.get('weaknesses', [])
                cwe_id = None
                if weaknesses:
                    cwe_desc = weaknesses[0].get('description', [])
                    if cwe_desc:
                        cwe_id = cwe_desc[0].get('value', '')
                
                records.append({
                    'cve_id': cve_id,
                    'description': desc_text,
                    'cvss_score': cvss_score,
                    'severity': cvss_severity,
                    'cwe': cwe_id,
                    'year': year
                })
                
            except Exception as e:
                # Skip individual CVE if there's an error
                if idx % 1000 == 0:
                    print(f"  Processed {idx}/{len(vulnerabilities)}...")
                continue
        
        print(f"✓ Extracted {len(records)} valid CVEs from {year}")
        return pd.DataFrame(records)
    
    def load_years(self, start_year, end_year):
        dfs = []
        for year in range(start_year, end_year + 1):
            try:
                df = self.load_year(year)
                if not df.empty:
                    dfs.append(df)
                    print(f"✓ Loaded {len(df)} CVEs from {year}\n")
            except FileNotFoundError:
                print(f"⚠️  Skipping {year} - file not found\n")
            except Exception as e:
                print(f"❌ Error loading {year}: {e}\n")
        
        if not dfs:
            raise ValueError("No data loaded from any year")
        
        combined = pd.concat(dfs, ignore_index=True)
        combined = combined.drop_duplicates(subset=['cve_id'])
        
        print(f"\n{'='*60}")
        print(f"Total: {len(combined)} unique CVEs loaded")
        print(f"{'='*60}\n")
        
        return combined

print("✓ CVELoader defined")

# ============================================================================
# CELL 5: Label Manager
# ============================================================================
from sklearn.preprocessing import LabelEncoder
import pickle

class LabelManager:
    """Manage labels - fully data-driven"""
    
    def __init__(self, min_type_samples=100, top_cwe_count=150):
        self.severity_encoder = LabelEncoder()
        self.cwe_encoder = LabelEncoder()
        self.type_encoder = LabelEncoder()
        self.min_type_samples = min_type_samples
        self.top_cwe_count = top_cwe_count
        
    def fit(self, df):
        self.severity_encoder.fit(df['severity'].fillna('UNKNOWN'))
        
        cwe_counts = df['cwe'].value_counts()
        top_cwes = cwe_counts.head(self.top_cwe_count).index.tolist()
        df['cwe_clean'] = df['cwe'].apply(lambda x: x if x in top_cwes else 'OTHER')
        self.cwe_encoder.fit(df['cwe_clean'])
        
        df['vuln_type'] = self._discover_types_from_data(df)
        self.type_encoder.fit(df['vuln_type'])
        
        print(f"Labels: {len(self.severity_encoder.classes_)} severities, "
              f"{len(self.cwe_encoder.classes_)} CWEs, "
              f"{len(self.type_encoder.classes_)} types")
        
        return df
    
    def _discover_types_from_data(self, df):
        cwe_counts = df['cwe_clean'].value_counts()
        top_cwes = cwe_counts[cwe_counts >= self.min_type_samples].index.tolist()
        
        def assign_type(cwe):
            if pd.isna(cwe) or cwe == 'OTHER':
                return 'Other'
            if cwe in top_cwes:
                return cwe
            return 'Other'
        
        return df['cwe_clean'].apply(assign_type)
    
    def transform(self, df):
        df['severity_label'] = self.severity_encoder.transform(df['severity'].fillna('UNKNOWN'))
        
        cwe_counts = df['cwe'].value_counts()
        top_cwes = cwe_counts.head(self.top_cwe_count).index.tolist()
        
        def safe_cwe_clean(cwe):
            if pd.isna(cwe):
                return 'OTHER'
            if cwe in self.cwe_encoder.classes_:
                return cwe
            return 'OTHER'
        
        df['cwe_clean'] = df['cwe'].apply(safe_cwe_clean)
        df['cwe_label'] = self.cwe_encoder.transform(df['cwe_clean'])
        
        df['vuln_type'] = self._discover_types_from_data(df)
        
        def safe_type_transform(val):
            try:
                return self.type_encoder.transform([val])[0]
            except:
                return self.type_encoder.transform(['Other'])[0]
        
        df['type_label'] = df['vuln_type'].apply(safe_type_transform)
        
        return df
    
    def save(self, path):
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self, f)

print("✓ LabelManager defined")

# ============================================================================
# CELL 6: BERT Dataset
# ============================================================================
from torch.utils.data import Dataset

class BERTDataset(Dataset):
    """Dataset for BERT models with tokenization"""
    
    def __init__(self, texts, type_labels, severity_labels, cwe_labels, tokenizer, max_length=128):
        self.texts = texts
        self.type_labels = type_labels
        self.severity_labels = severity_labels
        self.cwe_labels = cwe_labels
        self.tokenizer = tokenizer
        self.max_length = max_length
    
    def __len__(self):
        return len(self.texts)
    
    def __getitem__(self, idx):
        text = str(self.texts[idx])
        
        encoded = self.tokenizer.encode_plus(
            text,
            add_special_tokens=True,
            max_length=self.max_length,
            padding='max_length',
            truncation=True,
            return_attention_mask=True,
            return_tensors='pt'
        )
        
        return (
            encoded['input_ids'].squeeze(0),
            encoded['attention_mask'].squeeze(0),
            torch.tensor(self.type_labels[idx], dtype=torch.long),
            torch.tensor(self.severity_labels[idx], dtype=torch.long),
            torch.tensor(self.cwe_labels[idx], dtype=torch.long)
        )

print("✓ BERTDataset defined")

# ============================================================================
# CELL 7: Model Definitions
# ============================================================================
import torch.nn as nn
from transformers import BertModel, BertTokenizer, AutoModel, AutoTokenizer

class BERTEncoder(nn.Module):
    """BERT encoder"""
    
    def __init__(self, dropout=0.3):
        super().__init__()
        self.bert = BertModel.from_pretrained('bert-base-uncased')
        self.dropout = nn.Dropout(dropout)
        self.output_dim = 768
    
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled = outputs.pooler_output
        return self.dropout(pooled)

class SecureBERTEncoder(nn.Module):
    """SecureBERT encoder"""
    
    def __init__(self, dropout=0.3):
        super().__init__()
        self.bert = AutoModel.from_pretrained('ehsanaghaei/SecureBERT')
        self.dropout = nn.Dropout(dropout)
        self.output_dim = 768
    
    def forward(self, input_ids, attention_mask):
        outputs = self.bert(input_ids=input_ids, attention_mask=attention_mask)
        pooled = outputs.pooler_output
        return self.dropout(pooled)

class MultiTaskModel(nn.Module):
    """Multi-task wrapper"""
    
    def __init__(self, encoder, num_types, num_severities, num_cwes, dropout=0.3):
        super().__init__()
        
        self.encoder = encoder
        hidden_dim = encoder.output_dim
        
        self.type_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, num_types)
        )
        
        self.severity_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, num_severities)
        )
        
        self.cwe_head = nn.Sequential(
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            nn.Linear(hidden_dim // 2, num_cwes)
        )
    
    def forward(self, *args, **kwargs):
        encoded = self.encoder(*args, **kwargs)
        
        type_logits = self.type_head(encoded)
        severity_logits = self.severity_head(encoded)
        cwe_logits = self.cwe_head(encoded)
        
        return type_logits, severity_logits, cwe_logits

print("✓ Models defined")

# ============================================================================
# CELL 8: Trainer with JSON Logging
# ============================================================================
from sklearn.metrics import f1_score, precision_score, recall_score
from datetime import datetime
import numpy as np

class Trainer:
    """Training loop with JSON logging"""
    
    def __init__(self, model, device='cpu', lr=0.001):
        self.model = model.to(device)
        self.device = device
        self.optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        self.criterion = nn.CrossEntropyLoss()
        self.history = []
    
    def train_epoch(self, train_loader):
        self.model.train()
        total_loss = 0
        
        for batch in train_loader:
            x, mask, type_y, severity_y, cwe_y = [b.to(self.device) for b in batch]
            type_logits, severity_logits, cwe_logits = self.model(x, mask)
            
            loss_type = self.criterion(type_logits, type_y)
            loss_severity = self.criterion(severity_logits, severity_y)
            loss_cwe = self.criterion(cwe_logits, cwe_y)
            
            loss = loss_type + loss_severity + loss_cwe
            
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        return total_loss / len(train_loader)
    
    def evaluate(self, val_loader):
        self.model.eval()
        total_loss = 0
        
        type_preds, type_labels = [], []
        severity_preds, severity_labels = [], []
        cwe_preds, cwe_labels = [], []
        
        with torch.no_grad():
            for batch in val_loader:
                x, mask, type_y, severity_y, cwe_y = [b.to(self.device) for b in batch]
                type_logits, severity_logits, cwe_logits = self.model(x, mask)
                
                loss_type = self.criterion(type_logits, type_y)
                loss_severity = self.criterion(severity_logits, severity_y)
                loss_cwe = self.criterion(cwe_logits, cwe_y)
                loss = loss_type + loss_severity + loss_cwe
                
                total_loss += loss.item()
                
                type_pred = torch.argmax(type_logits, dim=1)
                severity_pred = torch.argmax(severity_logits, dim=1)
                cwe_pred = torch.argmax(cwe_logits, dim=1)
                
                type_preds.extend(type_pred.cpu().numpy())
                type_labels.extend(type_y.cpu().numpy())
                severity_preds.extend(severity_pred.cpu().numpy())
                severity_labels.extend(severity_y.cpu().numpy())
                cwe_preds.extend(cwe_pred.cpu().numpy())
                cwe_labels.extend(cwe_y.cpu().numpy())
        
        type_acc = np.mean(np.array(type_preds) == np.array(type_labels))
        severity_acc = np.mean(np.array(severity_preds) == np.array(severity_labels))
        cwe_acc = np.mean(np.array(cwe_preds) == np.array(cwe_labels))
        
        type_f1 = f1_score(type_labels, type_preds, average='macro', zero_division=0)
        severity_f1 = f1_score(severity_labels, severity_preds, average='macro', zero_division=0)
        cwe_f1 = f1_score(cwe_labels, cwe_preds, average='macro', zero_division=0)
        
        type_precision = precision_score(type_labels, type_preds, average='macro', zero_division=0)
        severity_precision = precision_score(severity_labels, severity_preds, average='macro', zero_division=0)
        cwe_precision = precision_score(cwe_labels, cwe_preds, average='macro', zero_division=0)
        
        type_recall = recall_score(type_labels, type_preds, average='macro', zero_division=0)
        severity_recall = recall_score(severity_labels, severity_preds, average='macro', zero_division=0)
        cwe_recall = recall_score(cwe_labels, cwe_preds, average='macro', zero_division=0)
        
        return {
            'loss': total_loss / len(val_loader),
            'accuracy_type': type_acc,
            'accuracy_severity': severity_acc,
            'accuracy_cwe': cwe_acc,
            'f1_type': type_f1,
            'f1_severity': severity_f1,
            'f1_cwe': cwe_f1,
            'precision_type': type_precision,
            'precision_severity': severity_precision,
            'precision_cwe': cwe_precision,
            'recall_type': type_recall,
            'recall_severity': severity_recall,
            'recall_cwe': cwe_recall
        }
    
    def fit(self, train_loader, val_loader, epochs=3, model_name='model'):
        Path('logs').mkdir(exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = Path('logs') / f'{model_name}_{timestamp}.json'
        
        best_val_acc = 0
        
        for epoch in range(epochs):
            train_loss = self.train_epoch(train_loader)
            val_metrics = self.evaluate(val_loader)
            
            avg_acc = (val_metrics['accuracy_type'] + 
                      val_metrics['accuracy_severity'] + 
                      val_metrics['accuracy_cwe']) / 3
            
            log_entry = {
                'epoch': epoch + 1,
                'train_loss': round(train_loss, 4),
                'val_loss': round(val_metrics['loss'], 4),
                'accuracy_type': round(val_metrics['accuracy_type'], 4),
                'accuracy_severity': round(val_metrics['accuracy_severity'], 4),
                'accuracy_cwe': round(val_metrics['accuracy_cwe'], 4),
                'f1_type': round(val_metrics['f1_type'], 4),
                'f1_severity': round(val_metrics['f1_severity'], 4),
                'f1_cwe': round(val_metrics['f1_cwe'], 4),
                'precision_type': round(val_metrics['precision_type'], 4),
                'precision_severity': round(val_metrics['precision_severity'], 4),
                'precision_cwe': round(val_metrics['precision_cwe'], 4),
                'recall_type': round(val_metrics['recall_type'], 4),
                'recall_severity': round(val_metrics['recall_severity'], 4),
                'recall_cwe': round(val_metrics['recall_cwe'], 4),
                'avg_accuracy': round(avg_acc, 4)
            }
            
            self.history.append(log_entry)
            
            with open(log_file, 'w') as f:
                json.dump(self.history, f, indent=2)
            
            print(f"Epoch {epoch+1}/{epochs} - "
                  f"Train Loss: {train_loss:.4f}, Val Loss: {val_metrics['loss']:.4f}, "
                  f"Acc: Type={val_metrics['accuracy_type']:.3f}, "
                  f"Severity={val_metrics['accuracy_severity']:.3f}, "
                  f"CWE={val_metrics['accuracy_cwe']:.3f}, "
                  f"F1: Type={val_metrics['f1_type']:.3f}, "
                  f"Severity={val_metrics['f1_severity']:.3f}, "
                  f"CWE={val_metrics['f1_cwe']:.3f}")
            
            if avg_acc > best_val_acc:
                best_val_acc = avg_acc
                Path('checkpoints').mkdir(exist_ok=True)
                torch.save(self.model.state_dict(), f'checkpoints/{model_name}_best.pt')
        
        print(f"Training complete. Logs saved to {log_file}")
        return self.history

print("✓ Trainer defined")

# ============================================================================
# CELL 9: Main Training Function
# ============================================================================
from torch.utils.data import DataLoader

def train_bert_model(model_type='bert', epochs=3):
    """
    Train BERT or SecureBERT
    model_type: 'bert' or 'securebert'
    """
    print(f"\n{'='*60}")
    print(f"Training {model_type.upper()}")
    print(f"{'='*60}\n")
    
    device = 'cuda' if torch.cuda.is_available() else 'cpu'
    print(f"Using device: {device}\n")
    
    if device == 'cpu':
        print("⚠️  WARNING: No GPU detected. Training will be very slow!")
        print("Enable GPU: Runtime → Change runtime type → GPU")
        return
    
    # Load data
    loader = CVELoader('data/raw')
    train_df = loader.load_years(2023, 2025)
    test_df = loader.load_year(2026)
    
    # Build labels
    label_manager = LabelManager()
    train_df = label_manager.fit(train_df)
    train_df = label_manager.transform(train_df)
    test_df = label_manager.transform(test_df)
    
    # Save label manager
    label_manager.save('checkpoints/labels.pkl')
    
    # Tokenizer
    if model_type == 'bert':
        tokenizer = BertTokenizer.from_pretrained('bert-base-uncased')
    else:
        tokenizer = AutoTokenizer.from_pretrained('ehsanaghaei/SecureBERT')
    
    print(f"\nCreating datasets...")
    
    # Create datasets
    train_dataset = BERTDataset(
        train_df['description'].tolist(),
        train_df['type_label'].values,
        train_df['severity_label'].values,
        train_df['cwe_label'].values,
        tokenizer,
        max_length=128
    )
    
    test_dataset = BERTDataset(
        test_df['description'].tolist(),
        test_df['type_label'].values,
        test_df['severity_label'].values,
        test_df['cwe_label'].values,
        tokenizer,
        max_length=128
    )
    
    # Split train into train/val
    train_size = int(0.85 * len(train_dataset))
    val_size = len(train_dataset) - train_size
    train_dataset, val_dataset = torch.utils.data.random_split(train_dataset, [train_size, val_size])
    
    # DataLoaders
    train_loader = DataLoader(train_dataset, batch_size=16, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=16)
    test_loader = DataLoader(test_dataset, batch_size=16)
    
    print(f"Train: {len(train_dataset)}, Val: {len(val_dataset)}, Test: {len(test_dataset)}\n")
    
    # Create model
    num_types = len(label_manager.type_encoder.classes_)
    num_severities = len(label_manager.severity_encoder.classes_)
    num_cwes = len(label_manager.cwe_encoder.classes_)
    
    print(f"Classes: {num_types} types, {num_severities} severities, {num_cwes} CWEs\n")
    
    if model_type == 'bert':
        encoder = BERTEncoder()
    else:
        encoder = SecureBERTEncoder()
    
    model = MultiTaskModel(encoder, num_types, num_severities, num_cwes)
    
    # Train
    trainer = Trainer(model, device=device, lr=2e-5)
    trainer.fit(train_loader, val_loader, epochs=epochs, model_name=model_type)
    
    # Evaluate on test set
    print("\nEvaluating on test set...")
    test_metrics = trainer.evaluate(test_loader)
    print(f"\nTest Results:")
    print(f"  Accuracy - Type: {test_metrics['accuracy_type']:.3f}, "
          f"Severity: {test_metrics['accuracy_severity']:.3f}, "
          f"CWE: {test_metrics['accuracy_cwe']:.3f}")
    print(f"  F1-Score - Type: {test_metrics['f1_type']:.3f}, "
          f"Severity: {test_metrics['f1_severity']:.3f}, "
          f"CWE: {test_metrics['f1_cwe']:.3f}")
    print(f"  Precision - Type: {test_metrics['precision_type']:.3f}, "
          f"Severity: {test_metrics['precision_severity']:.3f}, "
          f"CWE: {test_metrics['precision_cwe']:.3f}")
    print(f"  Recall - Type: {test_metrics['recall_type']:.3f}, "
          f"Severity: {test_metrics['recall_severity']:.3f}, "
          f"CWE: {test_metrics['recall_cwe']:.3f}")
    
    # Download files
    print("\n📥 Downloading checkpoint and logs...")
    files.download(f'checkpoints/{model_type}_best.pt')
    
    # Find and download log file
    import glob
    log_files = glob.glob(f'logs/{model_type}_*.json')
    if log_files:
        files.download(log_files[-1])
    
    print(f"\n✓ {model_type.upper()} training complete!")

print("✓ Training function defined")

# ============================================================================
# CELL 10: Run Training
# ============================================================================
# Train BERT
train_bert_model('bert', epochs=3)

# Uncomment to train SecureBERT
# train_bert_model('securebert', epochs=3)
