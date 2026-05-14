import torch
import numpy as np

class EnsemblePredictor:
    """
    Ensemble multiple models by averaging their softmax outputs
    Simple mean - no fancy weighting
    """
    
    def __init__(self, models):
        """
        models: list of trained MultiTaskModel instances
        """
        self.models = models
        
        for model in self.models:
            model.eval()
    
    def predict(self, *args, **kwargs):
        """
        Average predictions from all models
        """
        all_type_probs = []
        all_severity_probs = []
        all_cwe_probs = []
        
        with torch.no_grad():
            for model in self.models:
                # Get predictions from each model
                preds = model.predict(*args, **kwargs)
                
                all_type_probs.append(preds['type_probs'])
                all_severity_probs.append(preds['severity_probs'])
                all_cwe_probs.append(preds['cwe_probs'])
        
        # Average probabilities
        avg_type_probs = torch.stack(all_type_probs).mean(dim=0)
        avg_severity_probs = torch.stack(all_severity_probs).mean(dim=0)
        avg_cwe_probs = torch.stack(all_cwe_probs).mean(dim=0)
        
        # Get final predictions
        type_pred = torch.argmax(avg_type_probs, dim=1)
        severity_pred = torch.argmax(avg_severity_probs, dim=1)
        cwe_pred = torch.argmax(avg_cwe_probs, dim=1)
        
        return {
            'type': type_pred,
            'severity': severity_pred,
            'cwe': cwe_pred,
            'type_probs': avg_type_probs,
            'severity_probs': avg_severity_probs,
            'cwe_probs': avg_cwe_probs
        }
