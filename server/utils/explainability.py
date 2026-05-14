import numpy as np
import torch
from lime.lime_text import LimeTextExplainer

class ModelExplainer:
    """
    Explainable AI for vulnerability predictions
    Uses LIME for local interpretability
    """
    
    def __init__(self, model, preprocessor, label_manager, device='cpu'):
        self.model = model
        self.preprocessor = preprocessor
        self.label_manager = label_manager
        self.device = device
        self.model.eval()
    
    def _predict_proba(self, texts):
        """
        Prediction function for LIME
        Returns probability distributions for all three tasks
        """
        encoded = [self.preprocessor.encode(text) for text in texts]
        x = torch.tensor(encoded).to(self.device)
        
        with torch.no_grad():
            type_logits, severity_logits, cwe_logits = self.model(x)
            
            type_probs = torch.softmax(type_logits, dim=1).cpu().numpy()
            severity_probs = torch.softmax(severity_logits, dim=1).cpu().numpy()
            cwe_probs = torch.softmax(cwe_logits, dim=1).cpu().numpy()
        
        return type_probs, severity_probs, cwe_probs
    
    def explain_type(self, text, num_features=10):
        """
        LIME explanation for vulnerability type prediction
        Shows which words contribute most to the prediction
        """
        type_classes = self.label_manager.type_encoder.classes_
        
        explainer = LimeTextExplainer(class_names=type_classes)
        
        def predict_fn(texts):
            type_probs, _, _ = self._predict_proba(texts)
            return type_probs
        
        explanation = explainer.explain_instance(
            text,
            predict_fn,
            num_features=num_features,
            top_labels=3
        )
        
        return explanation
    
    def explain_severity(self, text, num_features=10):
        """
        LIME explanation for severity prediction
        """
        severity_classes = self.label_manager.severity_encoder.classes_
        
        explainer = LimeTextExplainer(class_names=severity_classes)
        
        def predict_fn(texts):
            _, severity_probs, _ = self._predict_proba(texts)
            return severity_probs
        
        explanation = explainer.explain_instance(
            text,
            predict_fn,
            num_features=num_features,
            top_labels=3
        )
        
        return explanation
    
    def explain_cwe(self, text, num_features=10):
        """
        LIME explanation for CWE prediction
        """
        cwe_classes = self.label_manager.cwe_encoder.classes_
        
        explainer = LimeTextExplainer(class_names=cwe_classes)
        
        def predict_fn(texts):
            _, _, cwe_probs = self._predict_proba(texts)
            return cwe_probs
        
        explanation = explainer.explain_instance(
            text,
            predict_fn,
            num_features=num_features,
            top_labels=3
        )
        
        return explanation
    
    def get_feature_importance(self, text, task='type'):
        """
        Get feature importance scores for a prediction
        
        task: 'type', 'severity', or 'cwe'
        Returns: dict of {word: importance_score}
        """
        if task == 'type':
            explanation = self.explain_type(text)
        elif task == 'severity':
            explanation = self.explain_severity(text)
        elif task == 'cwe':
            explanation = self.explain_cwe(text)
        else:
            raise ValueError(f"Unknown task: {task}")
        
        # Get top predicted class
        top_label = explanation.available_labels()[0]
        
        # Get feature weights
        features = explanation.as_list(label=top_label)
        
        return dict(features)
    
    def explain_prediction(self, text):
        """
        Complete explanation for all three tasks
        Returns human-readable explanation
        """
        # Get predictions
        type_probs, severity_probs, cwe_probs = self._predict_proba([text])
        
        type_idx = np.argmax(type_probs[0])
        severity_idx = np.argmax(severity_probs[0])
        cwe_idx = np.argmax(cwe_probs[0])
        
        type_pred = self.label_manager.type_encoder.inverse_transform([type_idx])[0]
        severity_pred = self.label_manager.severity_encoder.inverse_transform([severity_idx])[0]
        cwe_pred = self.label_manager.cwe_encoder.inverse_transform([cwe_idx])[0]
        
        # Get feature importance
        type_features = self.get_feature_importance(text, 'type')
        severity_features = self.get_feature_importance(text, 'severity')
        cwe_features = self.get_feature_importance(text, 'cwe')
        
        return {
            'predictions': {
                'type': type_pred,
                'severity': severity_pred,
                'cwe': cwe_pred,
                'confidence': {
                    'type': float(type_probs[0][type_idx]),
                    'severity': float(severity_probs[0][severity_idx]),
                    'cwe': float(cwe_probs[0][cwe_idx])
                }
            },
            'explanations': {
                'type': type_features,
                'severity': severity_features,
                'cwe': cwe_features
            }
        }
