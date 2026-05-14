from sklearn.preprocessing import LabelEncoder
import pickle
from pathlib import Path
import pandas as pd
from collections import Counter
from config import Config

class LabelManager:
    """Manage labels for all three tasks - fully data-driven"""
    
    def __init__(self, min_type_samples=None, top_cwe_count=None):
        self.severity_encoder = LabelEncoder()
        self.cwe_encoder = LabelEncoder()
        self.type_encoder = LabelEncoder()
        self.min_type_samples = min_type_samples or Config.MIN_TYPE_SAMPLES
        self.top_cwe_count = top_cwe_count or Config.TOP_CWE_COUNT
        
    def fit(self, df):
        """Fit encoders on training data - purely from data distribution"""
        # Severity from CVSS data
        self.severity_encoder.fit(df['severity'].fillna('UNKNOWN'))
        
        # CWE - keep top N, rest as 'OTHER'
        cwe_counts = df['cwe'].value_counts()
        top_cwes = cwe_counts.head(self.top_cwe_count).index.tolist()
        df['cwe_clean'] = df['cwe'].apply(lambda x: x if x in top_cwes else 'OTHER')
        self.cwe_encoder.fit(df['cwe_clean'])
        
        # Type - cluster CWEs by co-occurrence patterns in the data
        # Group CWEs that appear together or have similar characteristics
        df['vuln_type'] = self._discover_types_from_data(df)
        self.type_encoder.fit(df['vuln_type'])
        
        print(f"Labels: {len(self.severity_encoder.classes_)} severities, "
              f"{len(self.cwe_encoder.classes_)} CWEs, "
              f"{len(self.type_encoder.classes_)} types")
        
        return df
    
    def _discover_types_from_data(self, df):
        """Discover vulnerability types from CWE distribution in data"""
        # Count CWE frequencies
        cwe_counts = df['cwe_clean'].value_counts()
        
        # Top CWEs become their own types, rest grouped as 'Other'
        # This is purely data-driven - most frequent patterns get their own category
        top_cwes = cwe_counts[cwe_counts >= self.min_type_samples].index.tolist()
        
        def assign_type(cwe):
            if pd.isna(cwe) or cwe == 'OTHER':
                return 'Other'
            if cwe in top_cwes:
                return cwe  # Use CWE itself as type for frequent ones
            return 'Other'
        
        return df['cwe_clean'].apply(assign_type)
    
    def transform(self, df):
        """Transform labels to indices"""
        df['severity_label'] = self.severity_encoder.transform(df['severity'].fillna('UNKNOWN'))
        
        # CWE - handle unseen CWEs in test data
        cwe_counts = df['cwe'].value_counts()
        top_cwes = cwe_counts.head(self.top_cwe_count).index.tolist()
        
        def safe_cwe_clean(cwe):
            if pd.isna(cwe):
                return 'OTHER'
            # If CWE not in training encoder, map to OTHER
            if cwe in self.cwe_encoder.classes_:
                return cwe
            return 'OTHER'
        
        df['cwe_clean'] = df['cwe'].apply(safe_cwe_clean)
        df['cwe_label'] = self.cwe_encoder.transform(df['cwe_clean'])
        
        # Type - handle unseen types
        df['vuln_type'] = self._discover_types_from_data(df)
        
        def safe_type_transform(val):
            try:
                return self.type_encoder.transform([val])[0]
            except:
                # If type not seen in training, map to 'Other'
                return self.type_encoder.transform(['Other'])[0]
        
        df['type_label'] = df['vuln_type'].apply(safe_type_transform)
        
        return df
    
    def save(self, path):
        """Save label encoders"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load(path):
        """Load label encoders"""
        with open(path, 'rb') as f:
            return pickle.load(f)
