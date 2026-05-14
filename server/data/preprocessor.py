import re
import pickle
from pathlib import Path
from collections import Counter
from config import Config

class TextPreprocessor:
    """Minimal text cleaning and tokenization"""
    
    def __init__(self, max_vocab_size=None, max_seq_length=None):
        self.max_vocab_size = max_vocab_size or Config.MAX_VOCAB_SIZE
        self.max_seq_length = max_seq_length or Config.MAX_SEQ_LENGTH
        self.vocab = {}
        self.word_to_idx = {}
        self.idx_to_word = {}
        
    def clean_text(self, text):
        """Basic cleaning - lowercase and simple tokenization"""
        text = text.lower()
        text = re.sub(r'[^a-z0-9\s\-\.]', ' ', text)
        text = re.sub(r'\s+', ' ', text).strip()
        return text
    
    def tokenize(self, text):
        """Split into tokens"""
        return text.split()
    
    def build_vocab(self, texts):
        """Build vocabulary from training texts"""
        all_tokens = []
        for text in texts:
            cleaned = self.clean_text(text)
            tokens = self.tokenize(cleaned)
            all_tokens.extend(tokens)
        
        # Count frequencies
        token_counts = Counter(all_tokens)
        
        # Take top N most frequent
        most_common = token_counts.most_common(self.max_vocab_size - 2)
        
        # Build mappings (reserve 0 for padding, 1 for unknown)
        self.word_to_idx = {'<PAD>': 0, '<UNK>': 1}
        for idx, (word, _) in enumerate(most_common, start=2):
            self.word_to_idx[word] = idx
        
        self.idx_to_word = {idx: word for word, idx in self.word_to_idx.items()}
        self.vocab = self.word_to_idx
        
        print(f"Vocabulary built: {len(self.vocab)} tokens")
    
    def encode(self, text):
        """Convert text to sequence of indices"""
        cleaned = self.clean_text(text)
        tokens = self.tokenize(cleaned)
        
        # Convert to indices
        indices = [self.word_to_idx.get(token, 1) for token in tokens]
        
        # Truncate or pad
        if len(indices) > self.max_seq_length:
            indices = indices[:self.max_seq_length]
        else:
            indices = indices + [0] * (self.max_seq_length - len(indices))
        
        return indices
    
    def save(self, path):
        """Save preprocessor state"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self, f)
    
    @staticmethod
    def load(path):
        """Load preprocessor state"""
        with open(path, 'rb') as f:
            return pickle.load(f)
