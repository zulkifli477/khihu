"""
Data loader for medical dataset
"""
import pandas as pd
import numpy as np
from typing import Tuple, Dict, Any, List
import yaml
import os
from sklearn.model_selection import train_test_split

from src.preprocessing.tokenizer import MedicalTokenizer
from src.preprocessing.feature_engineering import MedicalFeatureEngineer
from src.utils.helpers import load_yaml_config

class MedicalDataLoader:
    """
    Data loader for medical CDSS dataset
    """
    
    def __init__(self, config_path: str = "config/model_config.yaml"):
        """
        Initialize data loader
        
        Args:
            config_path: Path to model configuration file
        """
        self.config = load_yaml_config(config_path)
        self.tokenizer = MedicalTokenizer(
            vocab_size=self.config['model']['vocab_size'],
            max_length=self.config['model']['max_seq_length']
        )
        self.feature_engineer = MedicalFeatureEngineer()
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
        
    def load_dataset(self, csv_path: str) -> pd.DataFrame:
        """
        Load dataset from CSV file
        
        Args:
            csv_path: Path to CSV file
            
        Returns:
            DataFrame with medical data
        """
        df = pd.read_csv(csv_path)
        return df
    
    def encode_labels(self, df: pd.DataFrame) -> Dict[str, np.ndarray]:
        """
        Encode target labels for multi-task learning
        
        Args:
            df: DataFrame with labels
            
        Returns:
            Dictionary of encoded labels
        """
        labels = {}
        
        # ICD-10 codes mapping
        icd10_codes = [item['code'] for item in self.icd10_config['icd10_codes']]
        icd10_to_idx = {code: idx for idx, code in enumerate(icd10_codes)}
        
        # Primary diagnosis
        labels['diagnosis_primary'] = np.array([
            icd10_to_idx.get(code, 0) for code in df['diagnosis_primary_icd10']
        ])
        
        # Diagnosis banding (3 diagnoses)
        for i in range(1, 4):
            col_name = f'diagnosis_banding_{i}_icd10'
            labels[f'diagnosis_banding_{i}'] = np.array([
                icd10_to_idx.get(code, 0) for code in df[col_name]
            ])
        
        # Severity
        severity_map = {level: idx for idx, level in enumerate(self.icd10_config['severity_levels'])}
        labels['severity'] = np.array([
            severity_map.get(level, 0) for level in df['severity']
        ])
        
        # Risk level
        risk_map = {level: idx for idx, level in enumerate(self.icd10_config['risk_levels'])}
        labels['risk'] = np.array([
            risk_map.get(level, 0) for level in df['risk_level']
        ])
        
        return labels
    
    def prepare_text_data(self, df: pd.DataFrame) -> np.ndarray:
        """
        Prepare text sequences from medical records
        
        Args:
            df: DataFrame with medical data
            
        Returns:
            Array of padded sequences
        """
        # Convert records to text
        texts = []
        for _, row in df.iterrows():
            record = row.to_dict()
            text = self.tokenizer.encode_medical_record(record)
            texts.append(text)
        
        # Build vocabulary if not fitted
        if not self.tokenizer.is_fitted:
            self.tokenizer.build_vocabulary(texts)
        
        # Convert to sequences
        sequences = self.tokenizer.texts_to_sequences(texts)
        
        return sequences
    
    def prepare_tabular_data(self, df: pd.DataFrame) -> np.ndarray:
        """
        Prepare tabular/numerical features
        
        Args:
            df: DataFrame with medical data
            
        Returns:
            Array of numerical features
        """
        features = self.feature_engineer.prepare_features(df)
        return features
    
    def split_data(self, df: pd.DataFrame) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        Split data into train and validation sets
        
        Args:
            df: DataFrame to split
            
        Returns:
            Tuple of (train_df, valid_df)
        """
        train_split = self.config['data']['train_split']
        train_df, valid_df = train_test_split(
            df,
            test_size=1 - train_split,
            random_state=42,
            stratify=df['diagnosis_primary_icd10'] if 'diagnosis_primary_icd10' in df.columns else None
        )
        
        return train_df, valid_df
    
    def prepare_dataset(self, csv_path: str, save_processed: bool = True) -> Dict[str, Any]:
        """
        Prepare complete dataset for training
        
        Args:
            csv_path: Path to CSV file
            save_processed: Whether to save processed data
            
        Returns:
            Dictionary containing prepared data
        """
        # Load data
        df = self.load_dataset(csv_path)
        
        # Split data
        train_df, valid_df = self.split_data(df)
        
        # Prepare text sequences
        train_texts = self.prepare_text_data(train_df)
        valid_texts = self.prepare_text_data(valid_df)
        
        # Prepare tabular features
        train_features = self.prepare_tabular_data(train_df)
        valid_features = self.prepare_tabular_data(valid_df)
        
        # Encode labels
        train_labels = self.encode_labels(train_df)
        valid_labels = self.encode_labels(valid_df)
        
        # Save processed data if requested
        if save_processed:
            os.makedirs("data/processed", exist_ok=True)
            train_df.to_csv("data/processed/train.csv", index=False)
            valid_df.to_csv("data/processed/valid.csv", index=False)
            
            # Save tokenizer
            os.makedirs("models/tokenizer", exist_ok=True)
            self.tokenizer.save("models/tokenizer/tokenizer.pkl")
        
        return {
            'train': {
                'text_sequences': train_texts,
                'tabular_features': train_features,
                'labels': train_labels
            },
            'valid': {
                'text_sequences': valid_texts,
                'tabular_features': valid_features,
                'labels': valid_labels
            },
            'tokenizer': self.tokenizer
        }

