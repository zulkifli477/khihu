"""
Evaluation script for Medical AI CDSS
"""
import sys
import os
import numpy as np

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.preprocessing.data_loader import MedicalDataLoader
from src.inference.predictor import MedicalPredictor
from src.utils.logger import setup_logger

def main():
    """Main evaluation function"""
    logger = setup_logger("Evaluation")
    
    logger.info("=" * 60)
    logger.info("Medical AI CDSS - Evaluation Pipeline")
    logger.info("=" * 60)
    
    # Configuration
    config_path = "config/model_config.yaml"
    model_path = "models/checkpoints/medical_ai_best.h5"
    data_path = "data/processed/valid.csv"
    
    # Load model
    if not os.path.exists(model_path):
        logger.error(f"Model not found at {model_path}. Please train the model first.")
        return
    
    logger.info(f"Loading model from {model_path}...")
    predictor = MedicalPredictor(model_path, config_path)
    
    # Load validation data
    import pandas as pd
    valid_df = pd.read_csv(data_path)
    logger.info(f"Loaded {len(valid_df)} validation samples")
    
    # Evaluate on subset (can be adjusted)
    eval_samples = min(10, len(valid_df))
    logger.info(f"Evaluating on {eval_samples} samples...")
    
    correct_primary = 0
    total = 0
    
    for idx in range(eval_samples):
        row = valid_df.iloc[idx]
        patient_data = row.to_dict()
        
        # Get true diagnosis
        true_diagnosis = patient_data.get('diagnosis_primary_icd10', '')
        
        # Predict
        try:
            result = predictor.predict(patient_data)
            pred_diagnosis = result['diagnosis_primary']['code']
            
            if pred_diagnosis == true_diagnosis:
                correct_primary += 1
            total += 1
            
            logger.info(f"Sample {idx+1}: True={true_diagnosis}, Pred={pred_diagnosis}, "
                       f"Confidence={result['confidence_score']:.2%}")
        
        except Exception as e:
            logger.error(f"Error processing sample {idx+1}: {e}")
    
    accuracy = correct_primary / total if total > 0 else 0
    logger.info("=" * 60)
    logger.info(f"Primary Diagnosis Accuracy: {accuracy:.2%}")
    logger.info("=" * 60)

if __name__ == "__main__":
    main()

