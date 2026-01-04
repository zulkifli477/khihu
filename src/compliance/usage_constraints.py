"""
Usage Constraints
Enforces clinical control principles and usage limitations
"""
from typing import Dict, Any, Optional, List

class UsageConstraints:
    """
    Usage constraints for clinical control
    Enforces "Clinical Decision Support Only" principle
    """
    
    def __init__(self):
        """Initialize usage constraints"""
        self.domain_limits = {
            'supported_diseases': 25000,  # Approximate
            'supported_icd10_ranges': [
                'A00-B99',  # Infectious
                'E00-E90',  # Endocrine
                'I00-I99',  # Cardiovascular
                'J00-J99',  # Respiratory
                'N00-N99',  # Urinary
                # ... more ranges
            ],
            'supported_modalities': ['X-ray', 'CT', 'Lab', 'Clinical']
        }
    
    def validate_domain(self, patient_data: Dict[str, Any],
                       reasoning_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate if case is within supported domain
        
        Args:
            patient_data: Patient data
            reasoning_result: Reasoning result
            
        Returns:
            Domain validation result
        """
        validation = {
            'within_domain': True,
            'warnings': [],
            'reject_reason': None
        }
        
        # Check if diagnosis is in supported range
        primary_diagnosis = reasoning_result.get('diagnosis_utama')
        if primary_diagnosis:
            icd10 = primary_diagnosis.get('icd10', '')
            if icd10:
                # Check if ICD-10 is in supported ranges
                icd10_prefix = icd10.split('.')[0]
                supported = False
                
                for range_str in self.domain_limits['supported_icd10_ranges']:
                    if '-' in range_str:
                        start, end = range_str.split('-')
                        if start <= icd10_prefix <= end:
                            supported = True
                            break
                
                if not supported:
                    validation['within_domain'] = False
                    validation['reject_reason'] = f'ICD-10 {icd10} di luar domain yang didukung'
                    validation['warnings'].append(
                        'Diagnosis di luar domain - confidence dikurangi'
                    )
        
        # Check confidence threshold
        confidence = reasoning_result.get('confidence_percent', 0)
        if confidence < 40:
            validation['warnings'].append(
                'Confidence sangat rendah - kasus mungkin di luar domain'
            )
        
        return validation
    
    def enforce_clinical_control(self, reasoning_result: Dict[str, Any],
                                safety_result: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Enforce clinical control principles
        
        Args:
            reasoning_result: Reasoning result
            safety_result: Safety layer result (optional)
            
        Returns:
            Control enforcement result
        """
        control = {
            'decision_support_only': True,
            'autonomous_decision': False,
            'doctor_confirmation_required': True,
            'output_locked': False,
            'lock_reason': None
        }
        
        # Check if safety rules are active
        if safety_result:
            safety_overrides = safety_result.get('safety_overrides', [])
            red_flags = safety_result.get('red_flags_detected', [])
            
            if red_flags:
                control['output_locked'] = True
                control['lock_reason'] = 'Red flags detected - emergency intervention required'
                control['doctor_confirmation_required'] = True
        
        # Check confidence threshold
        confidence = reasoning_result.get('confidence_percent', 0)
        if confidence < 50:
            control['doctor_confirmation_required'] = True
            control['warnings'] = ['Low confidence - doctor confirmation mandatory']
        
        # Always enforce "Clinical Decision Support Only"
        control['regulatory_notice'] = 'Clinical Decision Support Only - Not for autonomous medical decision'
        
        return control
    
    def generate_regulatory_notice(self) -> str:
        """
        Generate regulatory notice
        
        Returns:
            Regulatory notice text
        """
        return (
            "Clinical Decision Support Only - "
            "This system is intended as a clinical decision support tool. "
            "All decisions must be confirmed by a qualified healthcare professional. "
            "Not for autonomous medical decision-making."
        )
    
    def check_usage_limits(self, reasoning_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check usage limits and constraints
        
        Args:
            reasoning_result: Reasoning result
            
        Returns:
            Usage limits check result
        """
        limits = {
            'within_limits': True,
            'warnings': []
        }
        
        # Check confidence limits
        confidence = reasoning_result.get('confidence_percent', 0)
        if confidence < 40:
            limits['warnings'].append(
                'Confidence below minimum threshold - additional validation required'
            )
        
        # Check for missing critical data
        # (This would be checked in evidence completeness)
        
        return limits

