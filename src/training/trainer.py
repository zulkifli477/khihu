"""
Training pipeline for Medical AI model
"""
import tensorflow as tf
from tensorflow import keras
import numpy as np
import os
from typing import Dict, Any

from src.model.transformer_model import MedicalTransformerModel
from src.model.loss import MultiTaskLoss
from src.training.metrics import MedicalMetrics
from src.utils.helpers import load_yaml_config, ensure_dir
from src.utils.logger import setup_logger

class MedicalTrainer:
    """
    Trainer for Medical CDSS model
    """
    
    def __init__(self, config_path: str = "config/model_config.yaml"):
        """
        Initialize trainer
        
        Args:
            config_path: Path to model configuration
        """
        self.config = load_yaml_config(config_path)
        self.logger = setup_logger("MedicalTrainer")
        
        # Initialize model
        self.model = None
        
        # Metrics
        num_classes_dict = {
            'diagnosis_primary': self.config['model']['num_icd10_codes'],
            'diagnosis_banding_1': self.config['model']['num_icd10_codes'],
            'diagnosis_banding_2': self.config['model']['num_icd10_codes'],
            'diagnosis_banding_3': self.config['model']['num_icd10_codes'],
            'severity': self.config['model']['num_severity_levels'],
            'risk': self.config['model']['num_risk_levels']
        }
        self.metrics = MedicalMetrics(num_classes_dict)
        
        # Loss function
        self.loss_fn = MultiTaskLoss()
        
        # Optimizer
        self.optimizer = keras.optimizers.Adam(
            learning_rate=self.config['model']['learning_rate']
        )
    
    def create_model(self, text_seq_shape: tuple, tabular_shape: tuple) -> keras.Model:
        """
        Create and compile model
        
        Args:
            text_seq_shape: Shape of text sequences
            tabular_shape: Shape of tabular features
            
        Returns:
            Compiled Keras model
        """
        # Create model
        model = MedicalTransformerModel(self.config)
        
        # Build model with input shapes
        inputs, outputs = model.build_model(text_seq_shape, tabular_shape)
        
        # Create functional model
        keras_model = keras.Model(inputs=inputs, outputs=outputs)
        
        # Compile model
        keras_model.compile(
            optimizer=self.optimizer,
            loss={
                task_name: keras.losses.SparseCategoricalCrossentropy(from_logits=True)
                for task_name in outputs.keys()
            },
            metrics={
                task_name: [
                    keras.metrics.SparseCategoricalAccuracy(name='accuracy'),
                    keras.metrics.SparseTopKCategoricalAccuracy(k=3, name='top3_accuracy')
                ]
                for task_name in outputs.keys()
            }
        )
        
        self.model = keras_model
        return keras_model
    
    def train(self, train_data: Dict[str, Any], valid_data: Dict[str, Any]) -> keras.callbacks.History:
        """
        Train the model
        
        Args:
            train_data: Training data dictionary
            valid_data: Validation data dictionary
            
        Returns:
            Training history
        """
        if self.model is None:
            text_shape = train_data['text_sequences'].shape
            tabular_shape = train_data['tabular_features'].shape
            self.create_model(text_shape, tabular_shape)
        
        # Prepare data
        train_inputs = {
            'text_sequences': train_data['text_sequences'],
            'tabular_features': train_data['tabular_features']
        }
        train_labels = train_data['labels']
        
        valid_inputs = {
            'text_sequences': valid_data['text_sequences'],
            'tabular_features': valid_data['tabular_features']
        }
        valid_labels = valid_data['labels']
        
        # Callbacks
        checkpoint_dir = self.config['paths']['checkpoint_dir']
        ensure_dir(checkpoint_dir)
        
        callbacks = [
            keras.callbacks.ModelCheckpoint(
                filepath=os.path.join(checkpoint_dir, 'medical_ai_best.h5'),
                monitor='val_loss',
                save_best_only=True,
                save_weights_only=False,
                verbose=1
            ),
            keras.callbacks.EarlyStopping(
                monitor='val_loss',
                patience=10,
                restore_best_weights=True,
                verbose=1
            ),
            keras.callbacks.ReduceLROnPlateau(
                monitor='val_loss',
                factor=0.5,
                patience=5,
                min_lr=1e-6,
                verbose=1
            )
        ]
        
        # Train model
        self.logger.info("Starting training...")
        history = self.model.fit(
            train_inputs,
            train_labels,
            batch_size=self.config['model']['batch_size'],
            epochs=self.config['model']['num_epochs'],
            validation_data=(valid_inputs, valid_labels),
            callbacks=callbacks,
            verbose=1
        )
        
        # Save final model
        final_model_path = os.path.join(checkpoint_dir, 'medical_ai_final.h5')
        self.model.save(final_model_path)
        self.logger.info(f"Model saved to {final_model_path}")
        
        return history
    
    def load_model(self, model_path: str):
        """
        Load trained model
        
        Args:
            model_path: Path to saved model
        """
        self.model = keras.models.load_model(model_path, compile=False)
        self.logger.info(f"Model loaded from {model_path}")

