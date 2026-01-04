"""
Lab-Triggered Inference Mode
Non-interactive, deterministic inference triggered by lab results
"""
from typing import Dict, Any, Optional, List
from datetime import datetime

from src.lab_interface.interface_manager import LabInterfaceManager
from src.lab_normalization.normalizer import LabDataNormalizer
from src.lab_normalization.reference_range_engine import ReferenceRangeEngine
from src.inference.predictor import MedicalPredictor
from src.utils.logger import setup_logger

class LabTriggeredInferenceMode:
    """
    Lab-triggered inference mode
    Automatically processes lab results and triggers AI inference
    """
    
    def __init__(self, model_path: Optional[str] = None):
        """
        Initialize lab-triggered inference mode
        
        Args:
            model_path: Path to trained model (optional)
        """
        self.logger = setup_logger("LabTriggeredMode")
        self.interface_manager = LabInterfaceManager()
        self.normalizer = LabDataNormalizer()
        self.reference_engine = ReferenceRangeEngine()
        self.predictor = None
        
        if model_path:
            self.predictor = MedicalPredictor(model_path)
    
    def process_lab_data(self, raw_lab_data: Any,
                        protocol: Optional[str] = None,
                        patient_demographics: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Process lab data and trigger inference
        
        Args:
            raw_lab_data: Raw data from lab device
            protocol: Protocol name (optional, will auto-detect)
            patient_demographics: Patient demographics (age, gender, etc.)
            
        Returns:
            Complete inference result with lab data traceability
        """
        # Step 1: Parse lab data
        try:
            parsed_lab = self.interface_manager.parse(raw_lab_data, protocol)
        except Exception as e:
            self.logger.error(f"Failed to parse lab data: {e}")
            return {
                'error': 'LAB_DATA_PARSE_ERROR',
                'message': str(e),
                'inference_cancelled': True
            }
        
        # Step 2: Normalize lab data
        try:
            normalized_lab = self.normalizer.normalize(parsed_lab)
        except Exception as e:
            self.logger.error(f"Failed to normalize lab data: {e}")
            return {
                'error': 'LAB_DATA_NORMALIZATION_ERROR',
                'message': str(e),
                'inference_cancelled': True
            }
        
        # Step 3: Validate normalized data
        is_valid, errors = self.normalizer.validate_normalized_data(normalized_lab)
        if not is_valid:
            self.logger.error(f"Invalid normalized lab data: {', '.join(errors)}")
            return {
                'error': 'LAB_DATA_VALIDATION_ERROR',
                'message': ', '.join(errors),
                'inference_cancelled': True
            }
        
        # Step 4: Convert lab results to patient data format
        patient_data = self._convert_lab_to_patient_data(
            normalized_lab, patient_demographics
        )
        
        # Step 5: Trigger inference
        if not self.predictor:
            return {
                'error': 'MODEL_NOT_LOADED',
                'message': 'Model not loaded. Cannot perform inference.',
                'lab_data': normalized_lab,
                'inference_cancelled': True
            }
        
        try:
            inference_result = self.predictor.predict(patient_data)
        except Exception as e:
            self.logger.error(f"Inference failed: {e}")
            return {
                'error': 'INFERENCE_ERROR',
                'message': str(e),
                'lab_data': normalized_lab,
                'inference_cancelled': True
            }
        
        # Step 6: Add lab traceability to result
        final_result = self._add_lab_traceability(inference_result, normalized_lab)
        
        return final_result
    
    def _convert_lab_to_patient_data(self, normalized_lab: Dict[str, Any],
                                    demographics: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Convert normalized lab data to patient data format for AI
        
        Args:
            normalized_lab: Normalized lab data
            demographics: Patient demographics
            
        Returns:
            Patient data dictionary
        """
        patient_data = demographics.copy() if demographics else {}
        
        # Extract results
        results = normalized_lab.get('results', [])
        
        # Map results to patient data fields
        for result in results:
            analyte = result.get('analyte', '').lower()
            value = result.get('value')
            
            # Try to convert value to float
            try:
                if isinstance(value, str):
                    # Remove non-numeric characters
                    import re
                    value_str = re.sub(r'[^\d.-]', '', value)
                    value = float(value_str) if value_str else None
                else:
                    value = float(value)
            except (ValueError, TypeError):
                continue
            
            # Map to patient data fields
            if 'hemoglobin' in analyte or 'hgb' in analyte:
                patient_data['hemoglobin'] = value
            elif 'hematocrit' in analyte or 'hct' in analyte:
                patient_data['hematocrit'] = value
            elif 'leukosit' in analyte or 'wbc' in analyte:
                patient_data['leukosit'] = value
            elif 'trombosit' in analyte or 'platelet' in analyte:
                patient_data['trombosit'] = value
            elif 'glucose' in analyte or 'glu' in analyte:
                patient_data['glucose'] = value
            elif 'kreatinin' in analyte or 'creatinine' in analyte:
                patient_data['kreatinin'] = value
            elif 'ureum' in analyte or 'urea' in analyte:
                patient_data['ureum'] = value
            elif 'sgot' in analyte or 'ast' in analyte:
                patient_data['sgot'] = value
            elif 'sgpt' in analyte or 'alt' in analyte:
                patient_data['sgpt'] = value
            elif 'bilirubin' in analyte or 'bil' in analyte:
                patient_data['bilirubin'] = value
        
        # Add sample metadata
        sample_metadata = normalized_lab.get('sample_metadata', {})
        patient_data['lab_sample_id'] = sample_metadata.get('sample_id')
        patient_data['lab_timestamp'] = sample_metadata.get('timestamp')
        patient_data['lab_device_id'] = sample_metadata.get('device_id')
        
        return patient_data
    
    def _add_lab_traceability(self, inference_result: Dict[str, Any],
                             normalized_lab: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add lab traceability information to inference result
        
        Args:
            inference_result: AI inference result
            normalized_lab: Normalized lab data
            
        Returns:
            Result with lab traceability
        """
        result = inference_result.copy()
        
        # Add lab traceability section
        result['lab_traceability'] = {
            'sample_metadata': normalized_lab.get('sample_metadata', {}),
            'parsing_metadata': normalized_lab.get('parsing_metadata', {}),
            'normalization_metadata': normalized_lab.get('normalization_metadata', {}),
            'data_quality': normalized_lab.get('data_quality', {}),
            'processed_at': datetime.now().isoformat()
        }
        
        # Add lab results summary
        results = normalized_lab.get('results', [])
        result['lab_results_summary'] = {
            'total_results': len(results),
            'analytes': [r.get('analyte') for r in results if r.get('analyte')],
            'normalized': True
        }
        
        return result
    
    def validate_lab_data_before_inference(self, normalized_lab: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate lab data before allowing inference
        
        Args:
            normalized_lab: Normalized lab data
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        # Check required metadata
        if 'sample_metadata' not in normalized_lab:
            errors.append("Missing sample metadata")
        else:
            metadata = normalized_lab['sample_metadata']
            if not metadata.get('sample_id'):
                errors.append("Missing sample_id")
            if not metadata.get('timestamp'):
                errors.append("Missing timestamp")
            if metadata.get('qc_status') != 'PASS':
                errors.append(f"QC status is {metadata.get('qc_status')}, not PASS")
        
        # Check results
        if 'results' not in normalized_lab:
            errors.append("Missing results")
        elif not normalized_lab['results']:
            errors.append("Empty results")
        
        # Check data quality
        data_quality = normalized_lab.get('data_quality', {})
        completeness = data_quality.get('completeness', 1.0)
        if completeness < 0.5:
            errors.append(f"Data completeness too low: {completeness:.1%}")
        
        return len(errors) == 0, errors

