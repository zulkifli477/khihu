"""
Unit Converter for Lab Data Normalization
Converts lab values to standard units
"""
from typing import Dict, Any, Optional, Tuple
import re

class UnitConverter:
    """
    Converts lab values between different units
    Standardizes units to SI units or common medical units
    """
    
    def __init__(self):
        """Initialize unit converter"""
        # Unit conversion mappings
        self.conversion_factors = {
            # Glucose
            'glucose': {
                'mg/dL': 1.0,
                'mg/dl': 1.0,
                'mmol/L': 18.016,  # mg/dL = mmol/L * 18.016
                'mmol/l': 18.016,
                'g/L': 100.0,
                'g/l': 100.0
            },
            # Hemoglobin
            'hemoglobin': {
                'g/dL': 1.0,
                'g/dl': 1.0,
                'g/L': 0.1,
                'g/l': 0.1,
                'mmol/L': 1.612,  # g/dL = mmol/L * 1.612
                'mmol/l': 1.612
            },
            # Creatinine
            'creatinine': {
                'mg/dL': 1.0,
                'mg/dl': 1.0,
                'μmol/L': 0.0113,  # mg/dL = μmol/L * 0.0113
                'umol/L': 0.0113,
                'μmol/l': 0.0113,
                'umol/l': 0.0113,
                'mmol/L': 11.3,
                'mmol/l': 11.3
            },
            # Urea/Ureum
            'urea': {
                'mg/dL': 1.0,
                'mg/dl': 1.0,
                'mmol/L': 6.006,  # mg/dL = mmol/L * 6.006
                'mmol/l': 6.006,
                'g/L': 100.0,
                'g/l': 100.0
            },
            # SGOT/AST
            'sgot': {
                'U/L': 1.0,
                'U/l': 1.0,
                'IU/L': 1.0,
                'IU/l': 1.0,
                'μkat/L': 16.67,  # U/L = μkat/L * 16.67
                'ukat/L': 16.67
            },
            # SGPT/ALT
            'sgpt': {
                'U/L': 1.0,
                'U/l': 1.0,
                'IU/L': 1.0,
                'IU/l': 1.0,
                'μkat/L': 16.67,
                'ukat/L': 16.67
            },
            # Temperature
            'temperature': {
                '°C': 1.0,
                'C': 1.0,
                '°F': lambda x: (x - 32) * 5/9,  # Celsius = (Fahrenheit - 32) * 5/9
                'F': lambda x: (x - 32) * 5/9
            },
            # Blood Pressure (usually already in mmHg)
            'blood_pressure': {
                'mmHg': 1.0,
                'mm Hg': 1.0,
                'kPa': 7.5  # mmHg = kPa * 7.5
            }
        }
        
        # Standard units (target units)
        self.standard_units = {
            'glucose': 'mg/dL',
            'hemoglobin': 'g/dL',
            'creatinine': 'mg/dL',
            'urea': 'mg/dL',
            'sgot': 'U/L',
            'sgpt': 'U/L',
            'temperature': '°C',
            'blood_pressure': 'mmHg'
        }
    
    def convert(self, value: Any, from_unit: str, to_unit: str, 
                analyte: Optional[str] = None) -> Tuple[float, str]:
        """
        Convert value from one unit to another
        
        Args:
            value: Value to convert
            from_unit: Source unit
            to_unit: Target unit
            analyte: Analyte name (optional, for analyte-specific conversion)
            
        Returns:
            Tuple of (converted_value, final_unit)
        """
        try:
            # Convert value to float
            if isinstance(value, str):
                # Remove non-numeric characters except decimal point and minus
                value_str = re.sub(r'[^\d.-]', '', value)
                value = float(value_str)
            else:
                value = float(value)
        except (ValueError, TypeError):
            return value, from_unit  # Return original if cannot convert
        
        # Normalize unit strings
        from_unit = from_unit.strip().replace(' ', '')
        to_unit = to_unit.strip().replace(' ', '')
        
        # If units are the same, no conversion needed
        if from_unit.lower() == to_unit.lower():
            return value, to_unit
        
        # If analyte specified, use analyte-specific conversion
        if analyte:
            analyte_lower = analyte.lower()
            for key in self.conversion_factors.keys():
                if key in analyte_lower:
                    factors = self.conversion_factors[key]
                    if from_unit in factors and to_unit in factors:
                        # Get conversion factor
                        from_factor = factors[from_unit]
                        to_factor = factors[to_unit]
                        
                        # Handle lambda functions (for temperature)
                        if callable(from_factor):
                            converted = from_factor(value)
                        elif callable(to_factor):
                            # Reverse conversion
                            converted = value / (to_factor(1) if callable(to_factor) else 1)
                        else:
                            # Convert to base unit, then to target
                            base_value = value * from_factor
                            converted = base_value / to_factor
                        
                        return converted, to_unit
        
        # Generic conversion (if no analyte-specific conversion found)
        return value, from_unit
    
    def normalize_to_standard(self, value: Any, unit: str, 
                              analyte: Optional[str] = None) -> Tuple[float, str]:
        """
        Normalize value to standard unit for analyte
        
        Args:
            value: Value to normalize
            unit: Current unit
            analyte: Analyte name
            
        Returns:
            Tuple of (normalized_value, standard_unit)
        """
        if analyte:
            analyte_lower = analyte.lower()
            for key, standard_unit in self.standard_units.items():
                if key in analyte_lower:
                    converted_value, _ = self.convert(value, unit, standard_unit, analyte)
                    return converted_value, standard_unit
        
        # Default: return as-is
        return value, unit
    
    def is_unit_valid(self, unit: str, analyte: Optional[str] = None) -> bool:
        """
        Check if unit is valid for analyte
        
        Args:
            unit: Unit string
            analyte: Analyte name
            
        Returns:
            True if unit is valid
        """
        if analyte:
            analyte_lower = analyte.lower()
            for key in self.conversion_factors.keys():
                if key in analyte_lower:
                    return unit in self.conversion_factors[key]
        
        return True  # Assume valid if no specific check

