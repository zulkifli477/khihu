"""
Output heads for multi-task medical AI model
"""
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras import layers

class MultiTaskHeads(keras.Model):
    """
    Multi-task output heads for medical AI predictions
    """
    
    def __init__(self, config: dict):
        """
        Initialize multi-task heads
        
        Args:
            config: Model configuration dictionary
        """
        super().__init__()
        
        model_config = config['model']
        
        # Diagnosis heads
        num_icd10 = model_config['num_icd10_codes']
        self.diagnosis_primary_head = layers.Dense(num_icd10, name='diagnosis_primary')
        
        # Diagnosis banding heads (3 diagnoses)
        self.diagnosis_banding_1_head = layers.Dense(num_icd10, name='diagnosis_banding_1')
        self.diagnosis_banding_2_head = layers.Dense(num_icd10, name='diagnosis_banding_2')
        self.diagnosis_banding_3_head = layers.Dense(num_icd10, name='diagnosis_banding_3')
        
        # Severity head
        num_severity = model_config['num_severity_levels']
        self.severity_head = layers.Dense(num_severity, name='severity')
        
        # Risk level head
        num_risk = model_config['num_risk_levels']
        self.risk_head = layers.Dense(num_risk, name='risk')
        
        # Shared dense layer before heads
        hidden_dim = model_config['embedding_dim']
        self.shared_dense = layers.Dense(hidden_dim, activation='relu')
        self.dropout = layers.Dropout(model_config['dropout_rate'])
    
    def call(self, inputs, training=False):
        """
        Forward pass through output heads
        
        Args:
            inputs: Encoded features from transformer
            training: Whether in training mode
            
        Returns:
            Dictionary of predictions for each task
        """
        # Shared processing
        x = self.shared_dense(inputs)
        x = self.dropout(x, training=training)
        
        # Generate predictions for each task
        predictions = {
            'diagnosis_primary': self.diagnosis_primary_head(x),
            'diagnosis_banding_1': self.diagnosis_banding_1_head(x),
            'diagnosis_banding_2': self.diagnosis_banding_2_head(x),
            'diagnosis_banding_3': self.diagnosis_banding_3_head(x),
            'severity': self.severity_head(x),
            'risk': self.risk_head(x)
        }
        
        return predictions

