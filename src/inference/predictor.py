"""
Inference/prediction pipeline for Medical AI
"""
import tensorflow as tf
import numpy as np
from typing import Dict, Any, List
import yaml

from src.model.transformer_model import MedicalTransformerModel
from src.preprocessing.tokenizer import MedicalTokenizer
from src.preprocessing.feature_engineering import MedicalFeatureEngineer
from src.safety.rule_engine import RuleEngine
from src.safety.medical_safety_layer import MedicalSafetyLayer
from src.reasoning.clinical_reasoning_engine import ClinicalReasoningEngine
from src.utils.helpers import load_yaml_config, ensure_dir
from src.utils.logger import setup_logger

class MedicalPredictor:
    """
    Predictor for Medical CDSS inference
    """
    
    def __init__(self, model_path: str = None, config_path: str = "config/model_config.yaml",
                 enable_reasoning: bool = True):
        """
        Initialize predictor
        
        Args:
            model_path: Path to trained model
            config_path: Path to model configuration
            enable_reasoning: Whether to enable ClinicalReasoningEngine integration
        """
        self.config = load_yaml_config(config_path)
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
        self.logger = setup_logger("MedicalPredictor")
        self.rule_engine = RuleEngine()
        self.safety_layer = MedicalSafetyLayer()  # Post-prediction safety layer
        self.feature_engineer = MedicalFeatureEngineer()
        
        # Initialize Clinical Reasoning Engine (optional integration)
        self.enable_reasoning = enable_reasoning
        if enable_reasoning:
            self.reasoning_engine = ClinicalReasoningEngine()
            self.logger.info("ClinicalReasoningEngine integrated")
        else:
            self.reasoning_engine = None
            self.logger.info("ClinicalReasoningEngine disabled - using rule-based validation only")
        
        # Load tokenizer
        self.tokenizer = MedicalTokenizer(
            vocab_size=self.config['model']['vocab_size'],
            max_length=self.config['model']['max_seq_length']
        )
        tokenizer_path = "models/tokenizer/tokenizer.pkl"
        try:
            self.tokenizer.load(tokenizer_path)
        except FileNotFoundError:
            self.logger.warning(f"Tokenizer not found at {tokenizer_path}. Will need to build vocabulary first.")
        
        # Load model
        self.model = None
        if model_path:
            self.load_model(model_path)
    
    def load_model(self, model_path: str):
        """
        Load trained model
        
        Args:
            model_path: Path to saved model
        """
        self.model = tf.keras.models.load_model(model_path, compile=False)
        self.logger.info(f"Model loaded from {model_path}")
    
    def preprocess_input(self, patient_data: Dict[str, Any]) -> Dict[str, np.ndarray]:
        """
        Preprocess patient data for inference
        
        Args:
            patient_data: Dictionary containing patient data
            
        Returns:
            Preprocessed inputs for model
        """
        # Encode text sequence
        text = self.tokenizer.encode_medical_record(patient_data)
        
        if not self.tokenizer.is_fitted:
            self.tokenizer.build_vocabulary([text])
        
        text_sequence = self.tokenizer.texts_to_sequences([text])
        text_sequence = np.array(text_sequence)
        
        # Prepare tabular features
        import pandas as pd
        df = pd.DataFrame([patient_data])
        tabular_features = self.feature_engineer.prepare_features(df)
        
        return {
            'text_sequences': text_sequence,
            'tabular_features': tabular_features
        }
    
    def decode_predictions(self, predictions: Dict[str, np.ndarray]) -> Dict[str, Any]:
        """
        Decode model predictions to readable format
        
        Args:
            predictions: Raw model predictions
            
        Returns:
            Decoded predictions dictionary
        """
        decoded = {}
        
        # ICD-10 codes mapping
        icd10_codes = [item['code'] for item in self.icd10_config['icd10_codes']]
        icd10_names = {item['code']: item['name'] for item in self.icd10_config['icd10_codes']}
        
        # Primary diagnosis
        primary_logits = predictions['diagnosis_primary'][0]
        primary_idx = np.argmax(primary_logits)
        primary_confidence = float(tf.nn.softmax(primary_logits)[primary_idx])
        decoded['diagnosis_primary'] = {
            'code': icd10_codes[primary_idx] if primary_idx < len(icd10_codes) else 'Unknown',
            'name': icd10_names.get(icd10_codes[primary_idx], 'Unknown') if primary_idx < len(icd10_codes) else 'Unknown',
            'confidence': primary_confidence
        }
        
        # Diagnosis banding
        decoded['diagnosis_banding'] = []
        for i in range(1, 4):
            banding_key = f'diagnosis_banding_{i}'
            if banding_key in predictions:
                banding_logits = predictions[banding_key][0]
                banding_idx = np.argmax(banding_logits)
                banding_confidence = float(tf.nn.softmax(banding_logits)[banding_idx])
                decoded['diagnosis_banding'].append({
                    'code': icd10_codes[banding_idx] if banding_idx < len(icd10_codes) else 'Unknown',
                    'name': icd10_names.get(icd10_codes[banding_idx], 'Unknown') if banding_idx < len(icd10_codes) else 'Unknown',
                    'confidence': banding_confidence
                })
        
        # Severity
        severity_levels = self.icd10_config['severity_levels']
        severity_logits = predictions['severity'][0]
        severity_idx = np.argmax(severity_logits)
        severity_confidence = float(tf.nn.softmax(severity_logits)[severity_idx])
        decoded['severity'] = {
            'level': severity_levels[severity_idx],
            'confidence': severity_confidence
        }
        
        # Risk level
        risk_levels = self.icd10_config['risk_levels']
        risk_logits = predictions['risk'][0]
        risk_idx = np.argmax(risk_logits)
        risk_confidence = float(tf.nn.softmax(risk_logits)[risk_idx])
        decoded['risk'] = {
            'level': risk_levels[risk_idx],
            'confidence': risk_confidence
        }
        
        # Overall confidence score (average)
        all_confidences = [
            decoded['diagnosis_primary']['confidence'],
            decoded['severity']['confidence'],
            decoded['risk']['confidence']
        ]
        decoded['confidence_score'] = np.mean(all_confidences)
        
        return decoded
    
    def predict(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate predictions for patient data
        
        Args:
            patient_data: Dictionary containing patient data
            
        Returns:
            Complete prediction results with safety checks
        """
        if self.model is None:
            raise ValueError("Model not loaded. Please load a trained model first.")
        
        # Step 0: Clinical Reasoning (if enabled)
        reasoning_result = None
        if self.enable_reasoning and self.reasoning_engine:
            try:
                self.logger.info("Running ClinicalReasoningEngine...")
                reasoning_result = self.reasoning_engine.reason(patient_data)
                self.logger.info(f"Clinical reasoning completed - Primary: {reasoning_result.get('diagnosis_utama', {}).get('nama', 'N/A')}")
            except Exception as e:
                self.logger.warning(f"ClinicalReasoningEngine failed: {e}. Continuing with model inference only.")
                reasoning_result = None
        
        # Preprocess
        inputs = self.preprocess_input(patient_data)
        
        # Predict
        raw_predictions = self.model(inputs, training=False)
        
        # Convert to numpy
        predictions_dict = {
            key: value.numpy() if isinstance(value, tf.Tensor) else value
            for key, value in raw_predictions.items()
        }
        
        # Decode predictions
        decoded = self.decode_predictions(predictions_dict)
        
        # Get drug recommendations
        diagnosis_code = decoded['diagnosis_primary']['code']
        severity_level = decoded['severity']['level']
        risk_level = decoded['risk']['level']
        
        drug_recommendations = self.rule_engine.get_drug_recommendations(diagnosis_code, severity_level)
        intervention_recommendations = self.rule_engine.get_intervention_recommendations(severity_level, risk_level)
        
        # Build complete result
        result = {
            'diagnosis_primary': decoded['diagnosis_primary'],
            'diagnosis_banding': decoded['diagnosis_banding'],
            'severity': decoded['severity'],
            'risk': decoded['risk'],
            'confidence_score': decoded['confidence_score'],
            'drug_recommendations': drug_recommendations,
            'intervention_recommendations': intervention_recommendations,
            'interpretasi_klinis': self._generate_clinical_interpretation(decoded, patient_data)
        }
        
        # Integrate reasoning interpretation if available
        if reasoning_result and reasoning_result.get('interpretasi'):
            # Combine model interpretation with reasoning interpretation
            reasoning_interpretation = reasoning_result['interpretasi']
            result['interpretasi_klinis'] = f"{result['interpretasi_klinis']} {reasoning_interpretation}"
        
        # Add reasoning metadata if available
        if reasoning_result:
            result['reasoning_metadata'] = {
                'reasoning_enabled': True,
                'reasoning_confidence': reasoning_result.get('confidence_percent', 0),
                'reasoning_severity': reasoning_result.get('severity'),
                'reasoning_risk': reasoning_result.get('risk_level'),
                'evidence_summary': {
                    'data_completeness': reasoning_result.get('reasoning_metadata', {}).get('evidence_summary', {}).get('data_completeness', 0),
                    'abnormal_values_count': len(reasoning_result.get('reasoning_metadata', {}).get('evidence_summary', {}).get('abnormal_values', [])),
                    'red_flags_count': len(reasoning_result.get('reasoning_metadata', {}).get('evidence_summary', {}).get('red_flags', []))
                }
            }
        else:
            result['reasoning_metadata'] = {
                'reasoning_enabled': False
            }
        
        # Step 1: Add safety checks (rule engine)
        validated_result = self.rule_engine.validate_predictions(result, patient_data)
        
        # Step 2: Apply medical safety layer (FINAL AUTHORITY)
        # This is the post-prediction safety evaluation
        final_result = self.safety_layer.apply_safety_layer(validated_result, patient_data)
        
        return final_result
    
    def _generate_clinical_interpretation(self, decoded: Dict[str, Any], patient_data: Dict[str, Any]) -> str:
        """
        Generate clinical interpretation text
        
        Args:
            decoded: Decoded predictions
            patient_data: Original patient data
            
        Returns:
            Clinical interpretation text
        """
        interpretation_parts = []
        
        # Diagnosis summary
        primary = decoded['diagnosis_primary']
        interpretation_parts.append(
            f"Diagnosis utama: {primary['name']} ({primary['code']}) dengan confidence {primary['confidence']:.1%}."
        )
        
        # Severity and risk
        severity = decoded['severity']['level']
        risk = decoded['risk']['level']
        interpretation_parts.append(
            f"Tingkat keparahan: {severity}. Tingkat risiko: {risk}."
        )
        
        # Vital signs correlation (if available)
        if 'systolic_bp' in patient_data and 'heart_rate' in patient_data:
            interpretation_parts.append(
                f"Tanda vital: Tekanan darah {patient_data['systolic_bp']}/{patient_data.get('diastolic_bp', 'N/A')} mmHg, "
                f"Nadi {patient_data['heart_rate']} bpm."
            )
        
        # Add note if reasoning was used
        if self.enable_reasoning and self.reasoning_engine:
            interpretation_parts.append(
                "(Interpretasi ini telah diperkaya dengan Clinical Reasoning Engine untuk analisis klinis yang lebih komprehensif.)"
            )
        
        return " ".join(interpretation_parts)

