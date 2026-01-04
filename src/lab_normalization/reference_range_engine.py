"""
Reference Range Engine
Determines appropriate reference ranges based on age, gender, and conditions
"""
from typing import Dict, Any, Optional, List, Tuple
from datetime import datetime
import yaml

from src.utils.helpers import load_yaml_config

class ReferenceRangeEngine:
    """
    Determines reference ranges for lab values
    Based on age, gender, and special conditions
    """
    
    def __init__(self, config_path: str = "config/lab_reference_ranges.yaml"):
        """
        Initialize reference range engine
        
        Args:
            config_path: Path to reference ranges configuration
        """
        self.config = load_yaml_config(config_path)
        self.reference_ranges = self.config.get('reference_ranges', {})
        self.device_adjustments = self.config.get('device_adjustments', {})
        self.condition_adjustments = self.config.get('condition_adjustments', {})
    
    def get_reference_range(self, analyte: str, age: Optional[int] = None,
                           gender: Optional[str] = None,
                           conditions: Optional[List[str]] = None,
                           device_id: Optional[str] = None) -> Dict[str, Any]:
        """
        Get reference range for analyte
        
        Args:
            analyte: Analyte name (standardized)
            age: Patient age in years
            gender: Patient gender (Male/Female)
            conditions: List of special conditions (e.g., ['pregnancy'])
            device_id: Device identifier (optional, for method-specific ranges)
            
        Returns:
            Reference range dictionary
        """
        analyte_lower = analyte.lower()
        
        # Find matching analyte in config
        analyte_config = None
        for key in self.reference_ranges.keys():
            if key.lower() in analyte_lower or analyte_lower in key.lower():
                analyte_config = self.reference_ranges[key]
                break
        
        if not analyte_config:
            return {
                'range': None,
                'unit': None,
                'note': 'Reference range not available for this analyte'
            }
        
        # Get base range
        range_info = self._get_base_range(analyte_config, age, gender)
        
        # Apply condition adjustments
        if conditions:
            range_info = self._apply_condition_adjustments(range_info, analyte, conditions)
        
        # Apply device/method adjustments
        if device_id:
            range_info = self._apply_device_adjustments(range_info, analyte, device_id)
        
        return range_info
    
    def _get_base_range(self, analyte_config: Dict[str, Any],
                       age: Optional[int], gender: Optional[str]) -> Dict[str, Any]:
        """
        Get base reference range
        
        Args:
            analyte_config: Analyte configuration
            age: Patient age
            gender: Patient gender
            
        Returns:
            Base range information
        """
        unit = analyte_config.get('unit', '')
        
        # Check for age-gender specific ranges
        if 'age_gender_specific' in analyte_config:
            if age is not None and gender:
                for range_def in analyte_config['age_gender_specific']:
                    age_range = range_def.get('age_range', [])
                    if len(age_range) == 2 and age_range[0] <= age < age_range[1]:
                        gender_key = 'male' if gender.lower() in ['male', 'm', 'laki-laki'] else 'female'
                        if gender_key in range_def:
                            return {
                                'range': range_def[gender_key],
                                'unit': unit,
                                'type': 'age_gender_specific'
                            }
        
        # Check for age-specific ranges
        if 'age_specific' in analyte_config:
            if age is not None:
                for range_def in analyte_config['age_specific']:
                    age_range = range_def.get('age_range', [])
                    if len(age_range) == 2 and age_range[0] <= age < age_range[1]:
                        if 'range' in range_def:
                            return {
                                'range': range_def['range'],
                                'unit': unit,
                                'type': 'age_specific'
                            }
        
        # Check for universal ranges
        if 'universal' in analyte_config:
            return {
                'range': analyte_config['universal'].get('range'),
                'unit': unit,
                'type': 'universal'
            }
        
        # Check for other range types (e.g., fasting, random)
        if 'normal' in analyte_config:
            return {
                'range': analyte_config.get('normal'),
                'unit': unit,
                'type': 'normal'
            }
        
        return {
            'range': None,
            'unit': unit,
            'note': 'Reference range not found'
        }
    
    def _apply_condition_adjustments(self, range_info: Dict[str, Any],
                                    analyte: str, conditions: List[str]) -> Dict[str, Any]:
        """
        Apply condition-specific adjustments to reference range
        
        Args:
            range_info: Current range information
            analyte: Analyte name
            conditions: List of conditions
            
        Returns:
            Adjusted range information
        """
        adjusted = range_info.copy()
        
        for condition in conditions:
            condition_lower = condition.lower()
            
            if condition_lower in self.condition_adjustments:
                adjustments = self.condition_adjustments[condition_lower]
                
                for analyte_key, adjustment in adjustments.items():
                    if analyte_key.lower() in analyte.lower():
                        if 'range' in adjusted and adjusted['range']:
                            range_list = list(adjusted['range'])
                            adj_value = adjustment.get('adjustment', 0)
                            
                            # Apply adjustment to both ends of range
                            range_list[0] = range_list[0] + adj_value
                            range_list[1] = range_list[1] + adj_value
                            
                            adjusted['range'] = tuple(range_list)
                            adjusted['condition_adjusted'] = condition
                            adjusted['adjustment'] = adj_value
        
        return adjusted
    
    def _apply_device_adjustments(self, range_info: Dict[str, Any],
                                 analyte: str, device_id: str) -> Dict[str, Any]:
        """
        Apply device/method-specific adjustments
        
        Args:
            range_info: Current range information
            analyte: Analyte name
            device_id: Device identifier
            
        Returns:
            Adjusted range information
        """
        adjusted = range_info.copy()
        
        analyte_lower = analyte.lower()
        for analyte_key in self.device_adjustments.keys():
            if analyte_key.lower() in analyte_lower:
                # In real implementation, would map device_id to method
                # For now, use default method
                method = 'method_1'  # Default
                if method in self.device_adjustments[analyte_key]:
                    method_config = self.device_adjustments[analyte_key][method]
                    factor = method_config.get('factor', 1.0)
                    offset = method_config.get('offset', 0)
                    
                    if 'range' in adjusted and adjusted['range']:
                        range_list = list(adjusted['range'])
                        range_list[0] = range_list[0] * factor + offset
                        range_list[1] = range_list[1] * factor + offset
                        adjusted['range'] = tuple(range_list)
                        adjusted['device_adjusted'] = device_id
        
        return adjusted
    
    def interpret_value(self, value: float, analyte: str,
                       age: Optional[int] = None,
                       gender: Optional[str] = None,
                       conditions: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Interpret lab value against reference range
        
        Args:
            value: Lab value
            analyte: Analyte name
            age: Patient age
            gender: Patient gender
            conditions: Special conditions
            
        Returns:
            Interpretation dictionary
        """
        range_info = self.get_reference_range(analyte, age, gender, conditions)
        
        if not range_info.get('range'):
            return {
                'value': value,
                'interpretation': 'UNKNOWN',
                'note': 'Reference range not available'
            }
        
        ref_range = range_info['range']
        if len(ref_range) != 2:
            return {
                'value': value,
                'interpretation': 'UNKNOWN',
                'note': 'Invalid reference range'
            }
        
        low, high = ref_range
        
        if value < low:
            interpretation = 'LOW'
        elif value > high:
            interpretation = 'HIGH'
        else:
            interpretation = 'NORMAL'
        
        return {
            'value': value,
            'reference_range': ref_range,
            'unit': range_info.get('unit'),
            'interpretation': interpretation,
            'low': value < low,
            'high': value > high,
            'normal': low <= value <= high
        }

