from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from data.loader import CVELoader
from data.preprocessor import TextPreprocessor
from data.labels import LabelManager
from retrieval.tfidf import TFIDFRetrieval
from pathlib import Path
import torch
import time
from models.cnn import CNNEncoder
from models.lstm import LSTMEncoder
from models.gru import GRUEncoder
from models.rcnn import RCNNEncoder
from models.textgcn import TextGCNEncoder
from models.bert import BERTEncoder, BERTTokenizerWrapper
from models.securebert import SecureBERTEncoder, SecureBERTTokenizerWrapper
from models.multitask import MultiTaskModel
from ensemble.ensemble import EnsemblePredictor

SERVER_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = SERVER_DIR.parent
CHECKPOINT_DIRS = [
    PROJECT_ROOT / 'model files',
    SERVER_DIR / 'checkpoints',
    Path('checkpoints'),
]


def find_checkpoint_dir():
    """Return the first folder that contains trained checkpoint artifacts."""
    for checkpoint_dir in CHECKPOINT_DIRS:
        if (checkpoint_dir / 'preprocessor.pkl').exists() and (checkpoint_dir / 'labels.pkl').exists():
            return checkpoint_dir
        if any(checkpoint_dir.glob('*_best.pt')):
            return checkpoint_dir
    return CHECKPOINT_DIRS[0]

app = FastAPI(title="CVE Vulnerability Triage API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Define PredictRequest before usage
class PredictRequest(BaseModel):
    description: str
    model: str = 'auto'  # auto, cnn, lstm, gru, rcnn, textgcn, bert, securebert, ensemble, tfidf

# Global state
models = {}
bert_tokenizers = {}  # Store BERT tokenizers separately
preprocessor = None
label_manager = None
tfidf_retrieval = None
device = 'cuda' if torch.cuda.is_available() else 'cpu'
df_global = None

@app.on_event("startup")
async def load_models():
    """Load all available models on startup"""
    global models, preprocessor, label_manager, tfidf_retrieval, df_global

    print("Loading data and models...")

    # Load data
    loader = CVELoader('data/raw')
    df = loader.load_years(2023, 2026)
    df_global = df.copy()

    # Load saved preprocessor and labels if they exist (from training)
    checkpoint_dir = find_checkpoint_dir()
    print(f"Using checkpoint directory: {checkpoint_dir}")
    preprocessor_path = checkpoint_dir / 'preprocessor.pkl'
    labels_path = checkpoint_dir / 'labels.pkl'

    if preprocessor_path.exists() and labels_path.exists():
        print(f"Loading saved preprocessor and labels from {checkpoint_dir}...")
        import pickle
        with open(preprocessor_path, 'rb') as f:
            preprocessor = pickle.load(f)
        with open(labels_path, 'rb') as f:
            label_manager = pickle.load(f)
        print(f"Loaded: vocab_size={len(preprocessor.vocab)}, "
              f"types={len(label_manager.type_encoder.classes_)}, "
              f"cwes={len(label_manager.cwe_encoder.classes_)}")
    else:
        print("Building new preprocessor and labels...")
        # Initialize preprocessor and labels
        preprocessor = TextPreprocessor()
        preprocessor.build_vocab(df['description'].tolist())

        label_manager = LabelManager()
        df = label_manager.fit(df)

    # Transform labels for the current dataset
    df = label_manager.transform(df)
    df_global = df.copy()

    # Build TF-IDF retrieval
    tfidf_retrieval = TFIDFRetrieval()

    # Prepare metadata for each CVE
    cve_metadata = []
    for _, row in df.iterrows():
        cve_metadata.append({
            'cve_id': row.get('cve_id', ''),
            'cvss_score': row.get('cvss_score', 0.0),
            'year': row.get('year', '')
        })

    tfidf_retrieval.fit(
        df['description'].tolist(),
        {
            'type': df['vuln_type'].tolist(),
            'severity': df['severity'].tolist(),
            'cwe': df['cwe'].tolist()
        },
        cve_metadata=cve_metadata
    )

    # Load trained models from checkpoints
    if checkpoint_dir.exists():
        vocab_size = len(preprocessor.vocab)
        num_types = len(label_manager.type_encoder.classes_)
        num_severities = len(label_manager.severity_encoder.classes_)
        num_cwes = len(label_manager.cwe_encoder.classes_)

        print(f"Model dimensions: vocab={vocab_size}, types={num_types}, sev={num_severities}, cwe={num_cwes}")

        # Try loading each model
        model_configs = {
            'cnn': lambda: CNNEncoder(vocab_size),
            'lstm': lambda: LSTMEncoder(vocab_size),
            'gru': lambda: GRUEncoder(vocab_size),
            'rcnn': lambda: RCNNEncoder(vocab_size),
            'textgcn': lambda: TextGCNEncoder(vocab_size),
            'bert': lambda: BERTEncoder(),
            'securebert': lambda: SecureBERTEncoder()
        }

        for name, encoder_fn in model_configs.items():
            checkpoint_path = checkpoint_dir / f'{name}_best.pt'
            if checkpoint_path.exists():
                try:
                    encoder = encoder_fn()
                    model = MultiTaskModel(encoder, num_types, num_severities, num_cwes)
                    checkpoint = torch.load(checkpoint_path, map_location=device)
                    # Handle both dict and direct state_dict
                    if isinstance(checkpoint, dict) and 'model_state_dict' in checkpoint:
                        model.load_state_dict(checkpoint['model_state_dict'])
                    else:
                        model.load_state_dict(checkpoint)
                    model.to(device)
                    model.eval()
                    models[name] = model

                    # Store tokenizer for BERT models
                    if name == 'bert':
                        bert_tokenizers[name] = BERTTokenizerWrapper()
                    elif name == 'securebert':
                        bert_tokenizers[name] = SecureBERTTokenizerWrapper()

                    print(f"✓ Loaded {name} model")
                except Exception as e:
                    print(f"✗ Failed to load {name}: {e}")

    print(f"\nReady! Loaded {len(models)} models: {list(models.keys())}")
    print(f"TF-IDF retrieval: {'✓' if tfidf_retrieval else '✗'}")

@app.get("/")
async def root():
    return {
        "message": "CVE Vulnerability Triage API",
        "available_models": list(models.keys()) + ['tfidf', 'ensemble', 'auto'],
        "endpoints": ["/analyze", "/models", "/stats", "/health"]
    }

@app.get("/health")
async def health():
    """Health check endpoint"""
    return {
        "status": "ok",
        "models_loaded": len(models),
        "available_models": list(models.keys())
    }

@app.post("/analyze")
async def analyze(request: PredictRequest):
    """Predict vulnerability type, severity, and CWE from description"""
    try:
        description = request.description
        model_choice = request.model
        timestamp = int(time.time() * 1000)

        # Get similar CVEs
        similar = tfidf_retrieval.retrieve(description, k=5) if tfidf_retrieval else []

        # TF-IDF retrieval mode
        if model_choice == 'tfidf' or not models:
            result = tfidf_retrieval.predict(description, k=5)
            return {
                "input": description,
                "timestamp": timestamp,
                "summary": {
                    "severity": result['severity'],
                    "cwe": result['cwe'],
                    "confidence": 0.0,
                    "source": "retrieval",
                    "model": "tfidf"
                },
                "retrieval_scores": {
                    "severity": {},
                    "cwe": {}
                },
                "similar_cves": similar
            }

        # Auto mode - use first available model
        if model_choice == 'auto':
            model_choice = list(models.keys())[0] if models else 'tfidf'

        # Ensemble mode
        if model_choice == 'ensemble':
            if len(models) < 2:
                raise HTTPException(400, "Need at least 2 models for ensemble")

            # Separate BERT and non-BERT models
            bert_models = {k: v for k, v in models.items() if k in bert_tokenizers}
            non_bert_models = {k: v for k, v in models.items() if k not in bert_tokenizers}

            # Use whichever group has more models, or non-BERT if tied
            if len(non_bert_models) >= len(bert_models) and len(non_bert_models) >= 2:
                # Use non-BERT ensemble
                x = torch.tensor([preprocessor.encode(description)]).to(device)

                all_severity_probs = []
                all_cwe_probs = []

                with torch.no_grad():
                    for model in non_bert_models.values():
                        preds = model.predict(x)
                        all_severity_probs.append(preds['severity_probs'])
                        all_cwe_probs.append(preds['cwe_probs'])

                avg_severity_probs = torch.stack(all_severity_probs).mean(dim=0)
                avg_cwe_probs = torch.stack(all_cwe_probs).mean(dim=0)

                severity_idx = torch.argmax(avg_severity_probs, dim=1).item()
                cwe_idx = torch.argmax(avg_cwe_probs, dim=1).item()
                ensemble_members = list(non_bert_models.keys())

            elif len(bert_models) >= 2:
                # Use BERT ensemble
                first_bert = next(iter(bert_models.keys()))
                input_ids, attention_mask = bert_tokenizers[first_bert].encode(description)
                input_ids = input_ids.unsqueeze(0).to(device)
                attention_mask = attention_mask.unsqueeze(0).to(device)

                all_severity_probs = []
                all_cwe_probs = []

                with torch.no_grad():
                    for model in bert_models.values():
                        preds = model.predict(input_ids, attention_mask)
                        all_severity_probs.append(preds['severity_probs'])
                        all_cwe_probs.append(preds['cwe_probs'])

                avg_severity_probs = torch.stack(all_severity_probs).mean(dim=0)
                avg_cwe_probs = torch.stack(all_cwe_probs).mean(dim=0)

                severity_idx = torch.argmax(avg_severity_probs, dim=1).item()
                cwe_idx = torch.argmax(avg_cwe_probs, dim=1).item()
                ensemble_members = list(bert_models.keys())
            else:
                raise HTTPException(400, "Need at least 2 compatible models for ensemble")

            severity = label_manager.severity_encoder.inverse_transform([severity_idx])[0]
            cwe = label_manager.cwe_encoder.inverse_transform([cwe_idx])[0]

            sev_probs = avg_severity_probs[0].tolist()
            cwe_probs = avg_cwe_probs[0].tolist()

            return {
                "input": description,
                "timestamp": timestamp,
                "summary": {
                    "severity": severity,
                    "cwe": cwe,
                    "confidence": float(avg_severity_probs[0, severity_idx]),
                    "source": "ensemble",
                    "model": "ensemble",
                    "ensemble_members": ensemble_members
                },
                "retrieval_scores": {
                    "severity": {label_manager.severity_encoder.classes_[i]: sev_probs[i] for i in range(len(sev_probs))},
                    "cwe": {label_manager.cwe_encoder.classes_[i]: cwe_probs[i] for i in range(len(cwe_probs))}
                },
                "similar_cves": similar
            }

        # Single model prediction
        if model_choice not in models:
            raise HTTPException(400, f"Model '{model_choice}' not available")

        model = models[model_choice]

        # Use appropriate encoding for BERT vs non-BERT models
        if model_choice in bert_tokenizers:
            input_ids, attention_mask = bert_tokenizers[model_choice].encode(description)
            input_ids = input_ids.unsqueeze(0).to(device)
            attention_mask = attention_mask.unsqueeze(0).to(device)
            preds = model.predict(input_ids, attention_mask)
        else:
            x = torch.tensor([preprocessor.encode(description)]).to(device)
            preds = model.predict(x)

        severity_idx = preds['severity'].item()
        cwe_idx = preds['cwe'].item()

        severity = label_manager.severity_encoder.inverse_transform([severity_idx])[0]
        cwe = label_manager.cwe_encoder.inverse_transform([cwe_idx])[0]

        sev_probs = preds['severity_probs'][0].tolist()
        cwe_probs = preds['cwe_probs'][0].tolist()

        return {
            "input": description,
            "timestamp": timestamp,
            "summary": {
                "severity": severity,
                "cwe": cwe,
                "confidence": float(preds['severity_probs'][0, severity_idx]),
                "source": "hybrid",
                "model": model_choice
            },
            "retrieval_scores": {
                "severity": {label_manager.severity_encoder.classes_[i]: sev_probs[i] for i in range(len(sev_probs))},
                "cwe": {label_manager.cwe_encoder.classes_[i]: cwe_probs[i] for i in range(len(cwe_probs))}
            },
            "similar_cves": similar
        }
    except HTTPException:
        raise
    except Exception as e:
        import traceback
        print(f"Error in /analyze: {e}")
        print(traceback.format_exc())
        raise HTTPException(500, f"Internal server error: {str(e)}")

@app.get("/models")
async def get_models():
    """Return available models"""
    options = ['auto']
    if models:
        options.extend(list(models.keys()))
        if len(models) >= 2:
            options.append('ensemble')
    return {
        "options": options,
        "default": "auto"
    }

@app.get("/stats")
async def get_stats():
    """Return dataset statistics"""
    if df_global is None:
        raise HTTPException(503, "Dataset not loaded")

    df = df_global.copy()

    # Severity distribution
    sev_dist = df['severity'].value_counts().to_dict()

    # Vuln type distribution
    vt_dist = df['vuln_type'].value_counts().to_dict() if 'vuln_type' in df.columns else {}

    # Top CWEs
    cwe_counts = df['cwe'].value_counts() if 'cwe' in df.columns else pd.Series()
    top_cwes = [{"id": k, "count": int(v)} for k, v in cwe_counts.items()]

    # Yearly counts - use 'year' column from loader
    yearly = {}
    if 'year' in df.columns:
        yearly = df['year'].value_counts().to_dict()
        yearly = {str(k): int(v) for k, v in yearly.items()}

    # CVSS histogram
    cvss_hist = []
    if 'cvss_score' in df.columns:
        for i in range(0, 11):
            count = int(len(df[(df['cvss_score'] >= i) & (df['cvss_score'] < i+1)]))
            cvss_hist.append({"bin": f"{i}-{i+1}", "count": count})

    # Recent CVEs - sort by year and cve_id
    recent_cves = []
    if 'year' in df.columns:
        recent = df.sort_values(['year', 'cve_id'], ascending=[False, False]).head(10)
    else:
        recent = df.head(10)

    for _, row in recent.iterrows():
        recent_cves.append({
            "cve_id": str(row.get('cve_id', '')),
            "vuln_type": str(row.get('vuln_type', 'Unknown')),
            "cvss_severity": str(row.get('severity', 'UNKNOWN')),
            "primary_cwe": str(row.get('cwe', 'Unknown')),
            "published": str(row.get('year', ''))
        })

    return {
        "total_cves": int(len(df)),
        "severity_distribution": {k: int(v) for k, v in sev_dist.items()},
        "vuln_type_distribution": {k: int(v) for k, v in vt_dist.items()},
        "top_cwes": top_cwes,
        "yearly_counts": {k: int(v) for k, v in yearly.items()},
        "cvss_score_histogram": cvss_hist,
        "recent_cves": recent_cves,
        "model": {
            "loaded": len(models) > 0,
            "type": list(models.keys()) if models else []
        }
    }

if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app, host='0.0.0.0', port=8000)
