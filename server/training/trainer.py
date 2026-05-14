import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
import json
from pathlib import Path
from datetime import datetime
from sklearn.metrics import f1_score, precision_score, recall_score, confusion_matrix
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

class Trainer:
    """
    Training loop for multi-task models
    Logs metrics to JSON files
    """
    
    def __init__(self, model, device='cpu', lr=0.001):
        self.model = model.to(device)
        self.device = device
        self.optimizer = torch.optim.Adam(model.parameters(), lr=lr)
        self.criterion = nn.CrossEntropyLoss()
        
        self.history = []
    
    def train_epoch(self, train_loader):
        """Single training epoch"""
        self.model.train()
        total_loss = 0
        
        for batch in train_loader:
            if len(batch) == 4:  # Regular models
                x, type_y, severity_y, cwe_y = [b.to(self.device) for b in batch]
                type_logits, severity_logits, cwe_logits = self.model(x)
            else:  # BERT models (need attention mask)
                x, mask, type_y, severity_y, cwe_y = [b.to(self.device) for b in batch]
                type_logits, severity_logits, cwe_logits = self.model(x, mask)
            
            # Compute loss for each task
            loss_type = self.criterion(type_logits, type_y)
            loss_severity = self.criterion(severity_logits, severity_y)
            loss_cwe = self.criterion(cwe_logits, cwe_y)
            
            # Combined loss
            loss = loss_type + loss_severity + loss_cwe
            
            self.optimizer.zero_grad()
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        return total_loss / len(train_loader)
    
    def evaluate(self, val_loader):
        """Evaluate on validation set with accuracy and F1-score"""
        self.model.eval()
        total_loss = 0
        
        type_preds, type_labels = [], []
        severity_preds, severity_labels = [], []
        cwe_preds, cwe_labels = [], []
        
        with torch.no_grad():
            for batch in val_loader:
                if len(batch) == 4:
                    x, type_y, severity_y, cwe_y = [b.to(self.device) for b in batch]
                    type_logits, severity_logits, cwe_logits = self.model(x)
                else:
                    x, mask, type_y, severity_y, cwe_y = [b.to(self.device) for b in batch]
                    type_logits, severity_logits, cwe_logits = self.model(x, mask)
                
                loss_type = self.criterion(type_logits, type_y)
                loss_severity = self.criterion(severity_logits, severity_y)
                loss_cwe = self.criterion(cwe_logits, cwe_y)
                loss = loss_type + loss_severity + loss_cwe
                
                total_loss += loss.item()
                
                # Collect predictions and labels
                type_pred = torch.argmax(type_logits, dim=1)
                severity_pred = torch.argmax(severity_logits, dim=1)
                cwe_pred = torch.argmax(cwe_logits, dim=1)
                
                type_preds.extend(type_pred.cpu().numpy())
                type_labels.extend(type_y.cpu().numpy())
                severity_preds.extend(severity_pred.cpu().numpy())
                severity_labels.extend(severity_y.cpu().numpy())
                cwe_preds.extend(cwe_pred.cpu().numpy())
                cwe_labels.extend(cwe_y.cpu().numpy())
        
        # Calculate accuracy
        type_acc = np.mean(np.array(type_preds) == np.array(type_labels))
        severity_acc = np.mean(np.array(severity_preds) == np.array(severity_labels))
        cwe_acc = np.mean(np.array(cwe_preds) == np.array(cwe_labels))
        
        # Calculate F1-score (macro average)
        type_f1 = f1_score(type_labels, type_preds, average='macro', zero_division=0)
        severity_f1 = f1_score(severity_labels, severity_preds, average='macro', zero_division=0)
        cwe_f1 = f1_score(cwe_labels, cwe_preds, average='macro', zero_division=0)
        
        # Calculate Precision and Recall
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
            'recall_cwe': cwe_recall,
            'predictions': {
                'type': type_preds,
                'severity': severity_preds,
                'cwe': cwe_preds
            },
            'labels': {
                'type': type_labels,
                'severity': severity_labels,
                'cwe': cwe_labels
            }
        }
    
    def fit(self, train_loader, val_loader, epochs=10, model_name='model', log_dir='logs', checkpoint_dir='checkpoints'):
        """
        Train the model and log metrics
        
        Args:
            train_loader: Training data loader
            val_loader: Validation data loader
            epochs: Number of epochs
            model_name: Name for saving files
            log_dir: Directory to save logs
            checkpoint_dir: Directory to save checkpoints
        """
        Path(log_dir).mkdir(parents=True, exist_ok=True)
        Path(checkpoint_dir).mkdir(parents=True, exist_ok=True)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        log_file = Path(log_dir) / f'{model_name}_{timestamp}.json'
        
        best_val_acc = 0
        
        for epoch in range(epochs):
            train_loss = self.train_epoch(train_loader)
            val_metrics = self.evaluate(val_loader)
            
            # Average accuracy across tasks
            avg_acc = (val_metrics['accuracy_type'] + 
                      val_metrics['accuracy_severity'] + 
                      val_metrics['accuracy_cwe']) / 3
            
            # Log metrics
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
            
            # Save log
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
            
            # Save best model
            if avg_acc > best_val_acc:
                best_val_acc = avg_acc
                checkpoint_path = Path(checkpoint_dir) / f'{model_name}_best.pt'
                torch.save(self.model.state_dict(), checkpoint_path)
        
        print(f"Training complete. Logs saved to {log_file}")
        return self.history
    
    def plot_confusion_matrices(self, val_loader, label_manager, save_dir='analytics'):
        """Generate confusion matrices for all three tasks"""
        val_metrics = self.evaluate(val_loader)
        
        save_dir = Path(save_dir)
        save_dir.mkdir(parents=True, exist_ok=True)
        
        # Type confusion matrix
        cm_type = confusion_matrix(val_metrics['labels']['type'], val_metrics['predictions']['type'])
        plt.figure(figsize=(12, 10))
        sns.heatmap(cm_type, annot=False, cmap='Blues', fmt='d')
        plt.title('Vulnerability Type - Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig(save_dir / 'confusion_matrix_type.png', dpi=150)
        plt.close()
        
        # Severity confusion matrix
        cm_severity = confusion_matrix(val_metrics['labels']['severity'], val_metrics['predictions']['severity'])
        severity_labels = label_manager.severity_encoder.classes_
        plt.figure(figsize=(8, 6))
        sns.heatmap(cm_severity, annot=True, cmap='Blues', fmt='d',
                   xticklabels=severity_labels, yticklabels=severity_labels)
        plt.title('Severity - Confusion Matrix')
        plt.ylabel('True Label')
        plt.xlabel('Predicted Label')
        plt.tight_layout()
        plt.savefig(save_dir / 'confusion_matrix_severity.png', dpi=150)
        plt.close()
        
        # CWE confusion matrix (too large, just save data)
        cm_cwe = confusion_matrix(val_metrics['labels']['cwe'], val_metrics['predictions']['cwe'])
        np.save(save_dir / 'confusion_matrix_cwe.npy', cm_cwe)
        
        print(f"Confusion matrices saved to {save_dir}")
