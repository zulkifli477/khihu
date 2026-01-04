"""
DICOM Loader for Medical Imaging
Handles DICOM file loading and basic parsing
Note: Uses pydicom if available, falls back to basic parsing
"""
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import os
import json

class DICOMLoader:
    """
    DICOM file loader and basic parser
    Handles DICOM metadata extraction
    """
    
    def __init__(self):
        """Initialize DICOM loader"""
        self.pydicom_available = self._check_pydicom()
    
    def _check_pydicom(self) -> bool:
        """Check if pydicom is available"""
        try:
            import pydicom
            return True
        except ImportError:
            return False
    
    def load_dicom(self, file_path: str) -> Dict[str, Any]:
        """
        Load DICOM file and extract metadata
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            Dictionary with DICOM metadata and image data reference
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"DICOM file not found: {file_path}")
        
        metadata = {
            'file_path': file_path,
            'file_size': os.path.getsize(file_path),
            'loaded_at': datetime.now().isoformat()
        }
        
        if self.pydicom_available:
            metadata.update(self._load_with_pydicom(file_path))
        else:
            metadata.update(self._load_basic_metadata(file_path))
        
        return metadata
    
    def _load_with_pydicom(self, file_path: str) -> Dict[str, Any]:
        """
        Load DICOM using pydicom library
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            Metadata dictionary
        """
        try:
            import pydicom
            ds = pydicom.dcmread(file_path)
            
            return {
                'study_instance_uid': str(ds.get('StudyInstanceUID', '')),
                'series_instance_uid': str(ds.get('SeriesInstanceUID', '')),
                'sop_instance_uid': str(ds.get('SOPInstanceUID', '')),
                'modality': str(ds.get('Modality', '')),
                'study_date': str(ds.get('StudyDate', '')),
                'study_time': str(ds.get('StudyTime', '')),
                'patient_id': str(ds.get('PatientID', '')),
                'patient_name': str(ds.get('PatientName', '')),
                'patient_age': str(ds.get('PatientAge', '')),
                'patient_sex': str(ds.get('PatientSex', '')),
                'study_description': str(ds.get('StudyDescription', '')),
                'series_description': str(ds.get('SeriesDescription', '')),
                'body_part_examined': str(ds.get('BodyPartExamined', '')),
                'image_orientation_patient': str(ds.get('ImageOrientationPatient', '')),
                'slice_thickness': float(ds.get('SliceThickness', 0)) if ds.get('SliceThickness') else None,
                'pixel_spacing': str(ds.get('PixelSpacing', '')) if ds.get('PixelSpacing') else None,
                'rows': int(ds.get('Rows', 0)),
                'columns': int(ds.get('Columns', 0)),
                'bits_allocated': int(ds.get('BitsAllocated', 0)),
                'window_center': float(ds.get('WindowCenter', 0)) if ds.get('WindowCenter') else None,
                'window_width': float(ds.get('WindowWidth', 0)) if ds.get('WindowWidth') else None,
                'contrast_bolus_agent': str(ds.get('ContrastBolusAgent', '')) if ds.get('ContrastBolusAgent') else None,
                'has_image_data': True,
                'loader': 'pydicom'
            }
        except Exception as e:
            return {
                'error': f'Failed to load DICOM with pydicom: {str(e)}',
                'loader': 'pydicom_failed'
            }
    
    def _load_basic_metadata(self, file_path: str) -> Dict[str, Any]:
        """
        Load basic metadata without pydicom (fallback)
        
        Args:
            file_path: Path to DICOM file
            
        Returns:
            Basic metadata dictionary
        """
        return {
            'modality': 'UNKNOWN',
            'file_format': 'DICOM',
            'has_image_data': True,
            'loader': 'basic',
            'note': 'pydicom not available - limited metadata extraction'
        }
    
    def extract_imaging_type(self, metadata: Dict[str, Any]) -> str:
        """
        Extract imaging type from metadata
        
        Args:
            metadata: DICOM metadata
            
        Returns:
            Imaging type (XRAY, CT, etc.)
        """
        modality = metadata.get('modality', '').upper()
        
        if modality in ['CR', 'DX', 'XR']:
            return 'XRAY'
        elif modality == 'CT':
            return 'CT'
        elif modality == 'MR':
            return 'MRI'
        elif modality == 'US':
            return 'ULTRASOUND'
        else:
            return 'UNKNOWN'
    
    def is_contrast_enhanced(self, metadata: Dict[str, Any]) -> bool:
        """
        Check if imaging is contrast-enhanced
        
        Args:
            metadata: DICOM metadata
            
        Returns:
            True if contrast-enhanced
        """
        contrast_agent = metadata.get('contrast_bolus_agent', '')
        return bool(contrast_agent and contrast_agent.strip())
    
    def get_body_part(self, metadata: Dict[str, Any]) -> Optional[str]:
        """
        Get body part examined
        
        Args:
            metadata: DICOM metadata
            
        Returns:
            Body part or None
        """
        body_part = metadata.get('body_part_examined', '')
        study_desc = metadata.get('study_description', '')
        
        if body_part:
            return body_part.upper()
        elif study_desc:
            # Try to extract from study description
            desc_upper = study_desc.upper()
            if 'CHEST' in desc_upper or 'THORAX' in desc_upper:
                return 'CHEST'
            elif 'ABDOMEN' in desc_upper:
                return 'ABDOMEN'
            elif 'HEAD' in desc_upper or 'BRAIN' in desc_upper:
                return 'HEAD'
        
        return None

