import json
import os
from pathlib import Path
import pandas as pd

class CVELoader:
    """Load CVE data from NVD JSON files"""
    
    def __init__(self, data_dir="data/raw"):
        self.data_dir = Path(data_dir)
    
    def load_year(self, year):
        """Load CVEs from a single year"""
        file_path = self.data_dir / f"nvdcve-2.0-{year}.json"
        
        if not file_path.exists():
            raise FileNotFoundError(f"No data file for year {year}")
        
        with open(file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        records = []
        for item in data.get('vulnerabilities', []):
            cve = item.get('cve', {})
            cve_id = cve.get('id', '')
            
            # Extract description
            descriptions = cve.get('descriptions', [])
            desc_text = next((d['value'] for d in descriptions if d.get('lang') == 'en'), '')
            
            # Extract CVSS metrics
            metrics = cve.get('metrics', {})
            cvss_data = (metrics.get('cvssMetricV31') or 
                        metrics.get('cvssMetricV30') or 
                        metrics.get('cvssMetricV2') or [{}])[0]
            
            cvss_score = cvss_data.get('cvssData', {}).get('baseScore', None)
            cvss_severity = cvss_data.get('cvssData', {}).get('baseSeverity', None)
            
            # Extract CWE
            weaknesses = cve.get('weaknesses', [])
            cwe_id = None
            if weaknesses:
                cwe_desc = weaknesses[0].get('description', [])
                if cwe_desc:
                    cwe_id = cwe_desc[0].get('value', '')
            
            if desc_text and cvss_score is not None:
                records.append({
                    'cve_id': cve_id,
                    'description': desc_text,
                    'cvss_score': cvss_score,
                    'severity': cvss_severity,
                    'cwe': cwe_id,
                    'year': year
                })
        
        return pd.DataFrame(records)
    
    def load_years(self, start_year, end_year):
        """Load multiple years and combine"""
        dfs = []
        for year in range(start_year, end_year + 1):
            try:
                df = self.load_year(year)
                dfs.append(df)
                print(f"Loaded {len(df)} CVEs from {year}")
            except FileNotFoundError:
                print(f"Skipping {year} - file not found")

        if not dfs:
            print("Warning: No data loaded for the specified years.")
            return pd.DataFrame()  # Return an empty DataFrame instead of raising an error

        combined = pd.concat(dfs, ignore_index=True)
        combined = combined.drop_duplicates(subset=['cve_id'])
        return combined
