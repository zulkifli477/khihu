"""
Training script for Medical AI CDSS
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.preprocessing.data_loader import MedicalDataLoader
from src.training.trainer import MedicalTrainer
from src.utils.logger import setup_logger

def main():
    """Main training function"""
    logger = setup_logger("Training")
    
    logger.info("=" * 60)
    logger.info("Medical AI CDSS - Training Pipeline")
    logger.info("=" * 60)
    
    # Configuration
    config_path = "config/model_config.yaml"
    # Use extended dataset with all 25 diseases
    data_path = "data/raw/medical_dummy_dataset_extended.csv"
    # Fallback to original if extended doesn't exist
    if not os.path.exists(data_path):
        data_path = "data/raw/medical_dummy_dataset.csv"
    
    # Load data
    logger.info("Loading and preprocessing data...")
    data_loader = MedicalDataLoader(config_path)
    dataset = data_loader.prepare_dataset(data_path, save_processed=True)
    
    logger.info(f"Training samples: {len(dataset['train']['text_sequences'])}")
    logger.info(f"Validation samples: {len(dataset['valid']['text_sequences'])}")
    
    # Initialize trainer
    logger.info("Initializing trainer...")
    trainer = MedicalTrainer(config_path)
    
    # Create model
    text_shape = dataset['train']['text_sequences'].shape
    tabular_shape = dataset['train']['tabular_features'].shape
    logger.info(f"Text sequences shape: {text_shape}")
    logger.info(f"Tabular features shape: {tabular_shape}")
    
    model = trainer.create_model(text_shape, tabular_shape)
    logger.info("Model created successfully")
    model.summary()
    
    # Train model
    logger.info("Starting training...")
    history = trainer.train(dataset['train'], dataset['valid'])
    
    logger.info("Training completed!")
    logger.info("=" * 60)

if __name__ == "__main__":
    main()

