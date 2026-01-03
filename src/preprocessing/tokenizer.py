"""
Medical Tokenizer for processing medical text data
"""
import json
import pickle
import os
from typing import List, Dict, Any
import numpy as np
from tensorflow.keras.preprocessing.text import Tokenizer
from tensorflow.keras.preprocessing.sequence import pad_sequences

class MedicalTokenizer:
    """
    Custom tokenizer for medical data
    Handles structured medical inputs and converts to sequences
    """
    
    def __init__(self, vocab_size: int = 5000, max_length: int = 512):
        """
        Initialize medical tokenizer
        
        Args:
            vocab_size: Vocabulary size
            max_length: Maximum sequence length
        """
        self.vocab_size = vocab_size
        self.max_length = max_length
        self.tokenizer = Tokenizer(num_words=vocab_size, oov_token="<OOV>")
        self.is_fitted = False
        
    def build_vocabulary(self, texts: List[str]) -> None:
        """
        Build vocabulary from medical texts
        
        Args:
            texts: List of text strings to build vocabulary from
        """
        self.tokenizer.fit_on_texts(texts)
        self.is_fitted = True
        
    def texts_to_sequences(self, texts: List[str]) -> np.ndarray:
        """
        Convert texts to sequences
        
        Args:
            texts: List of text strings
            
        Returns:
            Padded sequences
        """
        if not self.is_fitted:
            raise ValueError("Tokenizer must be fitted before converting texts to sequences")
        
        sequences = self.tokenizer.texts_to_sequences(texts)
        padded = pad_sequences(sequences, maxlen=self.max_length, padding='post', truncating='post')
        return padded
    
    def encode_medical_record(self, record: Dict[str, Any]) -> str:
        """
        Encode medical record to text string
        
        Args:
            record: Dictionary containing medical record data
            
        Returns:
            Encoded text string
        """
        tokens = []
        
        # Demographics
        tokens.append(f"age_{record.get('age', '')}")
        tokens.append(f"gender_{record.get('gender', '')}")
        tokens.append(f"blood_type_{record.get('blood_type', '')}")
        
        # Medical history
        if record.get('medical_history'):
            tokens.append(f"medical_history_{record['medical_history']}")
        if record.get('surgery_history'):
            tokens.append(f"surgery_{record['surgery_history']}")
        if record.get('family_history'):
            tokens.append(f"family_{record['family_history']}")
            
        # Medications and allergies
        if record.get('medications'):
            tokens.append(f"medications_{record['medications']}")
        if record.get('allergies'):
            tokens.append(f"allergies_{record['allergies']}")
            
        # Lifestyle
        tokens.append(f"activity_{record.get('lifestyle_activity', '')}")
        tokens.append(f"diet_{record.get('lifestyle_diet', '')}")
        tokens.append(f"sleep_{record.get('lifestyle_sleep', '')}")
        tokens.append(f"smoking_{record.get('smoking_status', '')}")
        tokens.append(f"alcohol_{record.get('alcohol_status', '')}")
        
        # Vital signs
        if record.get('systolic_bp'):
            tokens.append(f"bp_sys_{int(record['systolic_bp'])}")
        if record.get('diastolic_bp'):
            tokens.append(f"bp_dia_{int(record['diastolic_bp'])}")
        if record.get('heart_rate'):
            tokens.append(f"hr_{int(record['heart_rate'])}")
        if record.get('respiratory_rate'):
            tokens.append(f"rr_{int(record['respiratory_rate'])}")
        if record.get('temperature'):
            tokens.append(f"temp_{record['temperature']:.1f}")
        if record.get('spo2'):
            tokens.append(f"spo2_{int(record['spo2'])}")
            
        # Lab values
        if record.get('hemoglobin'):
            tokens.append(f"hgb_{record['hemoglobin']:.1f}")
        if record.get('hematocrit'):
            tokens.append(f"hct_{record['hematocrit']}")
        if record.get('leukosit'):
            tokens.append(f"wbc_{record['leukosit']}")
        if record.get('trombosit'):
            tokens.append(f"plt_{record['trombosit']}")
        if record.get('glucose'):
            tokens.append(f"glucose_{record['glucose']}")
        if record.get('sgot'):
            tokens.append(f"sgot_{record['sgot']}")
        if record.get('sgpt'):
            tokens.append(f"sgpt_{record['sgpt']}")
        if record.get('ureum'):
            tokens.append(f"ureum_{record['ureum']}")
        if record.get('kreatinin'):
            tokens.append(f"creat_{record['kreatinin']:.2f}")
            
        # Urine
        if record.get('urine_color'):
            tokens.append(f"urine_color_{record['urine_color']}")
        if record.get('urine_protein'):
            tokens.append(f"urine_protein_{record['urine_protein']}")
        if record.get('urine_glucose'):
            tokens.append(f"urine_glu_{record['urine_glucose']}")
            
        # Sputum
        if record.get('sputum_color'):
            tokens.append(f"sputum_{record['sputum_color']}")
        if record.get('afb_result'):
            tokens.append(f"afb_{record['afb_result']}")
        
        return " ".join(tokens)
    
    def save(self, filepath: str) -> None:
        """
        Save tokenizer to file
        
        Args:
            filepath: Path to save tokenizer
        """
        os.makedirs(os.path.dirname(filepath), exist_ok=True)
        with open(filepath, 'wb') as f:
            pickle.dump({
                'tokenizer': self.tokenizer,
                'vocab_size': self.vocab_size,
                'max_length': self.max_length,
                'is_fitted': self.is_fitted
            }, f)
    
    def load(self, filepath: str) -> None:
        """
        Load tokenizer from file
        
        Args:
            filepath: Path to load tokenizer from
        """
        with open(filepath, 'rb') as f:
            data = pickle.load(f)
            self.tokenizer = data['tokenizer']
            self.vocab_size = data['vocab_size']
            self.max_length = data['max_length']
            self.is_fitted = data['is_fitted']

