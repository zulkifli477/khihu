"""
Lab Data Normalizer
Main normalization engine for lab data
"""
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

from src.lab_normalization.unit_converter import UnitConverter
from src.lab_normalization.analyte_mapper import AnalyteMapper

class LabDataNormalizer:
    """
    Normalizes lab data: unit conversion, analyte standardization, missing data handling
    """
    
    def __init__(self):
        """Initialize lab data normalizer"""
        self.unit_converter = UnitConverter()
        self.analyte_mapper = AnalyteMapper()
    
    def normalize(self, lab_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Normalize lab data
        
        Args:
            lab_data: Lab data dictionary (from interface layer)
            
        Returns:
            Normalized lab data dictionary
        """
        normalized = lab_data.copy()
        
        # Normalize results
        if 'results' in normalized and normalized['results']:
            normalized_results = []
            
            for result in normalized['results']:
                normalized_result = self._normalize_result(result)
                if normalized_result:
                    normalized_results.append(normalized_result)
            
            normalized['results'] = normalized_results
        
        # Add normalization metadata
        normalized['normalization_metadata'] = {
            'normalized_at': datetime.now().isoformat(),
            'normalizer_version': '1.0'
        }
        
        return normalized
    
    def _normalize_result(self, result: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Normalize a single lab result
        
        Args:
            result: Single result dictionary
            
        Returns:
            Normalized result or None if invalid
        """
        if not result.get('analyte') or result.get('value') is None:
            return None
        
        # Map analyte to standard name
        analyte = result['analyte']
        standard_analyte = self.analyte_mapper.map_to_standard(analyte)
        
        # Get value and unit
        value = result['value']
        unit = result.get('unit', '')
        
        # Normalize unit
        normalized_value, normalized_unit = self.unit_converter.normalize_to_standard(
            value, unit, standard_analyte
        )
        
        # Create normalized result
        normalized_result = {
            'analyte': standard_analyte,
            'original_analyte': analyte,
            'value': normalized_value,
            'original_value': value,
            'unit': normalized_unit,
            'original_unit': unit,
            'reference_range': result.get('reference_range'),
            'status': result.get('status', 'F'),
            'raw_value': result.get('raw_value', value)
        }
        
        # Add metadata if available
        if 'sequence' in result:
            normalized_result['sequence'] = result['sequence']
        
        return normalized_result
    
    def handle_missing_data(self, lab_data: Dict[str, Any], 
                           required_analytes: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Handle missing data in lab results
        
        Args:
            lab_data: Lab data dictionary
            required_analytes: List of required analytes (optional)
            
        Returns:
            Lab data with missing data flags
        """
        if required_analytes is None:
            required_analytes = [
                'hemoglobin', 'hematocrit', 'leukosit', 'trombosit',
                'glucose', 'kreatinin', 'ureum'
            ]
        
        results = lab_data.get('results', [])
        found_analytes = {self.analyte_mapper.map_to_standard(r.get('analyte', '')) 
                         for r in results if r.get('analyte')}
        
        missing_analytes = [a for a in required_analytes if a not in found_analytes]
        
        lab_data['data_quality'] = {
            'missing_analytes': missing_analytes,
            'completeness': 1.0 - (len(missing_analytes) / len(required_analytes)) if required_analytes else 1.0,
            'total_results': len(results),
            'required_analytes': required_analytes
        }
        
        return lab_data
    
    def validate_normalized_data(self, normalized_data: Dict[str, Any]) -> Tuple[bool, List[str]]:
        """
        Validate normalized lab data
        
        Args:
            normalized_data: Normalized lab data
            
        Returns:
            Tuple of (is_valid, error_messages)
        """
        errors = []
        
        if 'results' not in normalized_data:
            errors.append("Missing results")
            return False, errors
        
        results = normalized_data['results']
        if not results:
            errors.append("Empty results")
            return False, errors
        
        for i, result in enumerate(results):
            if not result.get('analyte'):
                errors.append(f"Result {i}: Missing analyte")
            if result.get('value') is None:
                errors.append(f"Result {i}: Missing value")
            if not result.get('unit'):
                errors.append(f"Result {i}: Missing unit")
        
        return len(errors) == 0, errors

