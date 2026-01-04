"""
Multimodal Predictor
Extends MedicalPredictor to support imaging + lab + clinical data
"""
from typing import Dict, Any, Optional, List
import numpy as np

from src.inference.predictor import MedicalPredictor
from src.imaging_interface.dicom_loader import DICOMLoader
from src.imaging_interface.metadata_parser import ImagingMetadataParser
from src.imaging_interface.study_registry import ImagingStudyRegistry
from src.imaging_preprocessing.normalization import ImagingNormalizer
from src.imaging_preprocessing.windowing import CTWindowing
from src.imaging_models.xray_feature_extractor import XRayFeatureExtractor
from src.imaging_models.ct_feature_extractor import CTFeatureExtractor
from src.imaging_reasoning.imaging_clinical_mapper import ImagingClinicalMapper
from src.imaging_reasoning.imaging_support_scorer import ImagingSupportScorer
from src.utils.logger import setup_logger

class MultimodalPredictor(MedicalPredictor):
    """
    Multimodal predictor that integrates imaging with clinical data
    Extends MedicalPredictor without modifying it
    """
    
    def __init__(self, model_path: Optional[str] = None, 
                 config_path: str = "config/model_config.yaml",
                 enable_imaging: bool = True):
        """
        Initialize multimodal predictor
        
        Args:
            model_path: Path to trained model
            config_path: Path to model configuration
            enable_imaging: Whether to enable imaging features
        """
        # Initialize base predictor
        super().__init__(model_path, config_path)
        
        self.enable_imaging = enable_imaging
        self.logger = setup_logger("MultimodalPredictor")
        
        if enable_imaging:
            # Initialize imaging components
            self.dicom_loader = DICOMLoader()
            self.metadata_parser = ImagingMetadataParser()
            self.study_registry = ImagingStudyRegistry()
            self.imaging_normalizer = ImagingNormalizer()
            self.ct_windowing = CTWindowing()
            self.xray_extractor = XRayFeatureExtractor()
            self.ct_extractor = CTFeatureExtractor()
            self.imaging_mapper = ImagingClinicalMapper()
            self.support_scorer = ImagingSupportScorer()
    
    def predict_with_imaging(self, patient_data: Dict[str, Any],
                            imaging_data: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Predict with imaging data integrated
        
        Args:
            patient_data: Patient clinical data
            imaging_data: Imaging data dictionary with:
                - file_path: Path to DICOM file (optional)
                - image_array: Image array (optional)
                - metadata: Imaging metadata (optional)
            
        Returns:
            Complete prediction result with imaging support
        """
        # Step 1: Get base clinical prediction
        clinical_result = self.predict(patient_data)
        
        # Step 2: Process imaging if available and enabled
        if self.enable_imaging and imaging_data:
            imaging_support = self._process_imaging(imaging_data, patient_data, clinical_result)
            
            # Step 3: Integrate imaging support into result
            final_result = self._integrate_imaging_support(clinical_result, imaging_support)
        else:
            final_result = clinical_result
            final_result['imaging_support'] = {
                'available': False,
                'note': 'Imaging tidak tersedia atau dinonaktifkan'
            }
        
        return final_result
    
    def _process_imaging(self, imaging_data: Dict[str, Any],
                        patient_data: Dict[str, Any],
                        clinical_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Process imaging data and extract features
        
        Args:
            imaging_data: Imaging data dictionary
            patient_data: Patient clinical data
            clinical_result: Clinical prediction result
            
        Returns:
            Imaging support dictionary
        """
        try:
            # Load and parse imaging
            if 'file_path' in imaging_data:
                dicom_metadata = self.dicom_loader.load_dicom(imaging_data['file_path'])
                standardized_metadata = self.metadata_parser.parse_metadata(dicom_metadata)
            elif 'metadata' in imaging_data:
                standardized_metadata = self.metadata_parser.parse_metadata(imaging_data['metadata'])
            else:
                standardized_metadata = {}
            
            # Register study
            study_id = self.study_registry.register_study(
                standardized_metadata,
                imaging_data.get('file_path')
            )
            
            # Extract imaging type and body part
            imaging_type = standardized_metadata.get('imaging_type', 'UNKNOWN')
            body_part = standardized_metadata.get('series_info', {}).get('body_part', '')
            
            # Get image array
            image_array = imaging_data.get('image_array')
            if image_array is None and 'file_path' in imaging_data:
                # In real implementation, would load image from DICOM
                # For now, skip if no image array provided
                return {
                    'available': False,
                    'note': 'Image array tidak tersedia'
                }
            
            # Normalize image
            normalized_image = self.imaging_normalizer.normalize(
                image_array,
                standardized_metadata
            )
            
            # Extract features based on imaging type
            if imaging_type == 'XRAY':
                features = self.xray_extractor.extract_features(
                    normalized_image,
                    standardized_metadata
                )
            elif imaging_type == 'CT':
                # Apply windowing if CT
                window_center, window_width = self.ct_windowing.get_recommended_window(
                    body_part=body_part
                )
                windowed_image = self.ct_windowing.apply_window(
                    normalized_image,
                    window_center=window_center,
                    window_width=window_width
                )
                features = self.ct_extractor.extract_features_from_slice(
                    windowed_image,
                    metadata=standardized_metadata
                )
            else:
                return {
                    'available': False,
                    'note': f'Imaging type {imaging_type} tidak didukung'
                }
            
            # Map features to findings
            findings = self.imaging_mapper.map_features_to_findings(
                features,
                imaging_type,
                body_part=body_part,
                metadata=standardized_metadata
            )
            
            # Correlate with clinical data
            symptoms = {k: v for k, v in patient_data.items() 
                       if k in ['cough', 'dyspnea', 'fever', 'chest_pain']}
            lab_data = {k: v for k, v in patient_data.items() 
                       if k in ['leukosit', 'hemoglobin', 'glucose']}
            vital_signs = {k: v for k, v in patient_data.items() 
                          if k in ['systolic_bp', 'heart_rate', 'temperature', 'spo2']}
            
            correlation = self.imaging_mapper.correlate_with_clinical_data(
                findings,
                symptoms,
                lab_data,
                vital_signs
            )
            
            # Score support
            support_score = self.support_scorer.score_support(
                findings,
                clinical_result.get('diagnosis_utama', {}),
                symptoms,
                lab_data
            )
            
            # Generate imaging notes
            imaging_notes = self.imaging_mapper.generate_imaging_notes(correlation)
            support_statement = self.support_scorer.generate_support_statement(
                support_score,
                findings
            )
            
            return {
                'available': True,
                'study_id': study_id,
                'imaging_type': imaging_type,
                'body_part': body_part,
                'findings': findings,
                'correlation': correlation,
                'support_score': support_score,
                'imaging_notes': imaging_notes,
                'support_statement': support_statement,
                'metadata': standardized_metadata
            }
        
        except Exception as e:
            self.logger.error(f"Error processing imaging: {e}")
            return {
                'available': False,
                'error': str(e),
                'note': 'Gagal memproses imaging data'
            }
    
    def _integrate_imaging_support(self, clinical_result: Dict[str, Any],
                                   imaging_support: Dict[str, Any]) -> Dict[str, Any]:
        """
        Integrate imaging support into clinical result
        
        Args:
            clinical_result: Clinical prediction result
            imaging_support: Imaging support dictionary
            
        Returns:
            Integrated result
        """
        result = clinical_result.copy()
        
        # Add imaging support section
        result['imaging_support'] = {
            'available': imaging_support.get('available', False),
            'imaging_findings': imaging_support.get('findings', []),
            'imaging_support_level': imaging_support.get('support_score', {}).get('support_level', 'LOW'),
            'correlated_disease_groups': imaging_support.get('correlation', {}).get('correlated_disease_groups', []),
            'imaging_notes': imaging_support.get('imaging_notes', ''),
            'support_statement': imaging_support.get('support_statement', ''),
            'study_id': imaging_support.get('study_id')
        }
        
        # Update clinical interpretation with imaging
        if imaging_support.get('available') and imaging_support.get('imaging_notes'):
            original_interpretation = result.get('interpretasi', '')
            imaging_notes = imaging_support.get('imaging_notes', '')
            
            result['interpretasi'] = f"{original_interpretation}\n\nTemuan Imaging:\n{imaging_notes}"
        
        # Add safety note about imaging
        if 'safety_warning' not in result:
            result['safety_warning'] = []
        
        result['safety_warning'].append({
            'type': 'IMAGING_DISCLAIMER',
            'message': 'Temuan imaging hanya sebagai supporting evidence. Diagnosis akhir memerlukan interpretasi oleh radiolog dan dokter yang kompeten.',
            'severity': 'INFO',
            'always_display': True
        })
        
        return result

