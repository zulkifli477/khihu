"""
Imaging Metadata Parser
Parses and standardizes imaging metadata
"""
from typing import Dict, Any, Optional, List
from datetime import datetime

class ImagingMetadataParser:
    """
    Parses and standardizes imaging metadata
    """
    
    def __init__(self):
        """Initialize metadata parser"""
        pass
    
    def parse_metadata(self, raw_metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Parse and standardize imaging metadata
        
        Args:
            raw_metadata: Raw metadata from DICOM loader
            
        Returns:
            Standardized metadata dictionary
        """
        standardized = {
            'study_info': {
                'study_instance_uid': raw_metadata.get('study_instance_uid'),
                'study_date': self._parse_date(raw_metadata.get('study_date')),
                'study_time': raw_metadata.get('study_time'),
                'study_description': raw_metadata.get('study_description', ''),
                'modality': raw_metadata.get('modality', '').upper()
            },
            'series_info': {
                'series_instance_uid': raw_metadata.get('series_instance_uid'),
                'series_description': raw_metadata.get('series_description', ''),
                'body_part': raw_metadata.get('body_part_examined', ''),
                'slice_thickness': raw_metadata.get('slice_thickness'),
                'contrast_enhanced': self._check_contrast(raw_metadata)
            },
            'image_info': {
                'sop_instance_uid': raw_metadata.get('sop_instance_uid'),
                'rows': raw_metadata.get('rows', 0),
                'columns': raw_metadata.get('columns', 0),
                'pixel_spacing': raw_metadata.get('pixel_spacing'),
                'window_center': raw_metadata.get('window_center'),
                'window_width': raw_metadata.get('window_width'),
                'bits_allocated': raw_metadata.get('bits_allocated', 0)
            },
            'patient_info': {
                'patient_id': raw_metadata.get('patient_id'),
                'patient_age': self._parse_age(raw_metadata.get('patient_age')),
                'patient_sex': raw_metadata.get('patient_sex', '').upper()
            },
            'imaging_type': self._determine_imaging_type(raw_metadata),
            'parsed_at': datetime.now().isoformat()
        }
        
        return standardized
    
    def _parse_date(self, date_str: Optional[str]) -> Optional[str]:
        """
        Parse DICOM date string to ISO format
        
        Args:
            date_str: DICOM date string (YYYYMMDD)
            
        Returns:
            ISO date string or None
        """
        if not date_str or len(date_str) < 8:
            return None
        
        try:
            year = date_str[0:4]
            month = date_str[4:6]
            day = date_str[6:8]
            return f"{year}-{month}-{day}"
        except:
            return None
    
    def _parse_age(self, age_str: Optional[str]) -> Optional[int]:
        """
        Parse DICOM age string to integer
        
        Args:
            age_str: DICOM age string (e.g., "045Y" for 45 years)
            
        Returns:
            Age in years or None
        """
        if not age_str:
            return None
        
        try:
            # DICOM age format: "045Y", "012M", "003D"
            if age_str.endswith('Y'):
                return int(age_str[:-1])
            elif age_str.endswith('M'):
                return int(age_str[:-1]) // 12
            elif age_str.endswith('D'):
                return int(age_str[:-1]) // 365
            else:
                return int(age_str)
        except:
            return None
    
    def _check_contrast(self, metadata: Dict[str, Any]) -> bool:
        """Check if contrast-enhanced"""
        contrast_agent = metadata.get('contrast_bolus_agent', '')
        return bool(contrast_agent and contrast_agent.strip())
    
    def _determine_imaging_type(self, metadata: Dict[str, Any]) -> str:
        """Determine imaging type"""
        modality = metadata.get('modality', '').upper()
        
        type_mapping = {
            'CR': 'XRAY',
            'DX': 'XRAY',
            'XR': 'XRAY',
            'CT': 'CT',
            'MR': 'MRI',
            'US': 'ULTRASOUND'
        }
        
        return type_mapping.get(modality, 'UNKNOWN')
    
    def extract_clinical_context(self, metadata: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extract clinical context from imaging metadata
        
        Args:
            metadata: Standardized metadata
            
        Returns:
            Clinical context dictionary
        """
        context = {
            'body_part': metadata.get('series_info', {}).get('body_part', ''),
            'imaging_type': metadata.get('imaging_type', ''),
            'contrast_enhanced': metadata.get('series_info', {}).get('contrast_enhanced', False),
            'study_description': metadata.get('study_info', {}).get('study_description', ''),
            'patient_age': metadata.get('patient_info', {}).get('patient_age'),
            'patient_sex': metadata.get('patient_info', {}).get('patient_sex')
        }
        
        return context

