"""
Safety checks for medical data and predictions
"""
from typing import Dict, Any, List
import yaml

from src.utils.helpers import load_yaml_config

class SafetyChecker:
    """
    Safety checks for medical AI predictions
    """
    
    def __init__(self, safety_config_path: str = "config/safety_rules.yaml"):
        """
        Initialize safety checker
        
        Args:
            safety_config_path: Path to safety rules configuration
        """
        self.safety_config = load_yaml_config(safety_config_path)
        self.red_flags = self.safety_config['safety_rules']['red_flags']
        self.emergency_conditions = self.safety_config['safety_rules']['emergency_conditions']
        self.disclaimer = self.safety_config['disclaimer']
    
    def check_red_flags(self, patient_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Check for red flags in patient data
        
        Args:
            patient_data: Dictionary containing patient data
            
        Returns:
            List of red flag warnings
        """
        warnings = []
        
        for flag in self.red_flags:
            condition = flag['condition']
            message = flag['message']
            severity = flag['severity']
            
            # Simple condition evaluation (can be extended)
            if self._evaluate_condition(condition, patient_data):
                warnings.append({
                    'type': 'red_flag',
                    'condition': condition,
                    'message': message,
                    'severity': severity
                })
        
        return warnings
    
    def _evaluate_condition(self, condition: str, data: Dict[str, Any]) -> bool:
        """
        Evaluate safety condition
        
        Args:
            condition: Condition string (e.g., "systolic_bp < 90")
            data: Patient data dictionary
            
        Returns:
            True if condition is met
        """
        try:
            # Simple parsing for conditions like "systolic_bp < 90"
            parts = condition.split()
            if len(parts) == 3:
                key = parts[0]
                operator = parts[1]
                value = float(parts[2])
                
                if key in data:
                    patient_value = float(data[key])
                    
                    if operator == '<':
                        return patient_value < value
                    elif operator == '>':
                        return patient_value > value
                    elif operator == '<=':
                        return patient_value <= value
                    elif operator == '>=':
                        return patient_value >= value
                    elif operator == '==':
                        return patient_value == value
            
        except (ValueError, KeyError, IndexError):
            pass
        
        return False
    
    def get_disclaimer(self) -> str:
        """
        Get medical disclaimer text
        
        Returns:
            Disclaimer text
        """
        return self.disclaimer

