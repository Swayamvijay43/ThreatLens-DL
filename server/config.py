"""
Configuration for the vulnerability triage system
All hyperparameters in one place - no hardcoded values in code
"""

class Config:
    # Data preprocessing
    MAX_VOCAB_SIZE = 50000
    MAX_SEQ_LENGTH = 256
    
    # Label management
    MIN_TYPE_SAMPLES = 100
    TOP_CWE_COUNT = 150
    
    # Training
    BATCH_SIZE = 32
    LEARNING_RATE = 0.001
    EPOCHS = 10
    TRAIN_VAL_SPLIT = 0.85  # 85% train, 15% val
    
    # Model architectures
    EMBED_DIM = 128
    HIDDEN_DIM = 256
    NUM_FILTERS = 128
    FILTER_SIZES = [2, 3, 4]
    NUM_LAYERS = 2
    DROPOUT = 0.3
    
    # TF-IDF
    TFIDF_MAX_FEATURES = 10000
    TFIDF_NGRAM_RANGE = (1, 2)
    TFIDF_TOP_K = 5
