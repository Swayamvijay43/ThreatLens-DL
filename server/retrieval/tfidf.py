from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import pickle
from pathlib import Path
from config import Config

class TFIDFRetrieval:
    """
    TF-IDF based retrieval system
    Find similar CVEs and use majority voting for prediction
    """
    
    def __init__(self, max_features=None, ngram_range=None):
        max_features = max_features or Config.TFIDF_MAX_FEATURES
        ngram_range = ngram_range or Config.TFIDF_NGRAM_RANGE
        
        self.vectorizer = TfidfVectorizer(
            max_features=max_features,
            lowercase=True,
            stop_words='english',
            ngram_range=ngram_range
        )
        self.corpus = None
        self.labels = None
        self.vectors = None
        self.cve_metadata = None  # Store full CVE details
    
    def fit(self, texts, labels, cve_metadata=None):
        """
        Build TF-IDF index
        
        texts: list of CVE descriptions
        labels: dict with 'type', 'severity', 'cwe' arrays
        cve_metadata: list of dicts with full CVE details (cve_id, cvss_score, etc.)
        """
        self.corpus = texts
        self.labels = labels
        self.cve_metadata = cve_metadata or []
        
        # Fit and transform corpus
        self.vectors = self.vectorizer.fit_transform(texts)
        
        print(f"TF-IDF index built: {len(texts)} documents, {self.vectors.shape[1]} features")
    
    def retrieve(self, query, k=None):
        """
        Find top-K most similar CVEs
        
        query: text description
        k: number of results to return
        """
        k = k or Config.TFIDF_TOP_K
        if self.vectors is None:
            raise ValueError("Must call fit() first")
        
        # Transform query
        query_vec = self.vectorizer.transform([query])
        
        # Compute similarities
        similarities = cosine_similarity(query_vec, self.vectors).flatten()
        
        # Get top-K indices
        top_k_idx = np.argsort(similarities)[-k:][::-1]
        
        results = []
        for idx in top_k_idx:
            # Get metadata if available
            if self.cve_metadata and idx < len(self.cve_metadata):
                meta = self.cve_metadata[idx]
                results.append({
                    'cve_id': meta.get('cve_id', f'CVE-{idx}'),
                    'similarity': float(similarities[idx]),
                    'description': self.corpus[idx],
                    'vuln_type': self.labels['type'][idx],
                    'cvss_severity': self.labels['severity'][idx],
                    'cvss_score': meta.get('cvss_score', 0.0),
                    'primary_cwe': self.labels['cwe'][idx]
                })
            else:
                # Fallback if no metadata
                results.append({
                    'cve_id': f'CVE-{idx}',
                    'similarity': float(similarities[idx]),
                    'description': self.corpus[idx],
                    'vuln_type': self.labels['type'][idx],
                    'cvss_severity': self.labels['severity'][idx],
                    'cvss_score': 0.0,
                    'primary_cwe': self.labels['cwe'][idx]
                })
        
        return results
    
    def predict(self, query, k=None):
        """
        Predict labels using majority voting from top-K similar CVEs
        """
        k = k or Config.TFIDF_TOP_K
        results = self.retrieve(query, k)
        
        # Majority vote for each task
        types = [r['vuln_type'] for r in results]
        severities = [r['cvss_severity'] for r in results]
        cwes = [r['primary_cwe'] for r in results]
        
        # Most common label
        type_pred = max(set(types), key=types.count)
        severity_pred = max(set(severities), key=severities.count)
        cwe_pred = max(set(cwes), key=cwes.count)
        
        return {
            'type': type_pred,
            'severity': severity_pred,
            'cwe': cwe_pred,
            'similar_cves': results
        }
    
    def save(self, path):
        """Save retrieval system"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load(path):
        """Load retrieval system"""
        with open(path, 'rb') as f:
            return pickle.load(f)
