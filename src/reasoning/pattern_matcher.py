"""
Pattern Matcher
Step 2: Matches clinical evidence with disease patterns
Calculates clinical fit scores
"""
from typing import Dict, Any, List, Tuple
import yaml

from src.utils.helpers import load_yaml_config
from src.utils.disease_group_mapper import DiseaseGroupMapper

class PatternMatcher:
    """
    Matches clinical evidence with disease patterns
    Rule-based pattern matching (not ML)
    """
    
    def __init__(self):
        """Initialize pattern matcher"""
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
        self.disease_mapper = DiseaseGroupMapper()
        
        # Disease patterns (symptom + lab combinations)
        self.disease_patterns = self._load_disease_patterns()
    
    def _load_disease_patterns(self) -> Dict[str, Dict[str, Any]]:
        """Load disease patterns from ICD-10 mapping"""
        patterns = {}
        
        # ICD-10 config uses list structure
        icd10_codes = self.icd10_config.get('icd10_codes', [])
        
        for disease_info in icd10_codes:
            icd10_code = disease_info.get('code', '')
            if icd10_code:
                patterns[icd10_code] = {
                    'name': disease_info.get('name', ''),
                    'category': disease_info.get('category', ''),
                    'symptoms': disease_info.get('typical_symptoms', []),
                    'lab_patterns': disease_info.get('lab_patterns', {}),
                    'vital_patterns': disease_info.get('vital_patterns', {}),
                    'risk_factors': disease_info.get('risk_factors', [])
                }
        
        return patterns
    
    def match_patterns(self, evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Match evidence with disease patterns
        
        Args:
            evidence: Aggregated evidence dictionary
            
        Returns:
            List of matched patterns with fit scores
        """
        matched_patterns = []
        
        symptoms = evidence.get('symptoms', {})
        lab_results = evidence.get('lab_results', {})
        vital_signs = evidence.get('vital_signs', {})
        demographics = evidence.get('demographics', {})
        lifestyle = evidence.get('lifestyle', {})
        medical_history = evidence.get('medical_history', {})
        
        # Match each disease pattern
        for icd10_code, pattern in self.disease_patterns.items():
            fit_score = self._calculate_fit_score(
                pattern,
                symptoms,
                lab_results,
                vital_signs,
                demographics,
                lifestyle,
                medical_history
            )
            
            if fit_score > 0:
                matched_patterns.append({
                    'icd10_code': icd10_code,
                    'disease_name': pattern['name'],
                    'category': pattern['category'],
                    'fit_score': fit_score,
                    'matched_symptoms': self._get_matched_symptoms(pattern, symptoms),
                    'matched_labs': self._get_matched_labs(pattern, lab_results),
                    'matched_vitals': self._get_matched_vitals(pattern, vital_signs),
                    'risk_factor_match': self._check_risk_factors(pattern, demographics, lifestyle, medical_history)
                })
        
        # Sort by fit score (descending)
        matched_patterns.sort(key=lambda x: x['fit_score'], reverse=True)
        
        return matched_patterns
    
    def _calculate_fit_score(self, pattern: Dict[str, Any],
                            symptoms: Dict[str, Any],
                            lab_results: Dict[str, Any],
                            vital_signs: Dict[str, Any],
                            demographics: Dict[str, Any],
                            lifestyle: Dict[str, Any],
                            medical_history: Dict[str, Any]) -> float:
        """
        Calculate clinical fit score for a disease pattern
        
        Args:
            pattern: Disease pattern dictionary
            symptoms: Symptoms dictionary
            lab_results: Lab results dictionary
            vital_signs: Vital signs dictionary
            demographics: Demographics dictionary
            lifestyle: Lifestyle dictionary
            medical_history: Medical history dictionary
            
        Returns:
            Fit score (0.0 - 1.0)
        """
        score = 0.0
        max_score = 0.0
        
        # Symptom matching (40% weight)
        pattern_symptoms = pattern.get('symptoms', [])
        if pattern_symptoms:
            max_score += 0.4
            matched_symptoms = 0
            for symptom in pattern_symptoms:
                if symptom.lower() in [k.lower() for k in symptoms.keys()]:
                    if symptoms.get(symptom.lower().replace(' ', '_'), False):
                        matched_symptoms += 1
            
            if matched_symptoms > 0:
                score += 0.4 * (matched_symptoms / len(pattern_symptoms))
        
        # Lab pattern matching (30% weight)
        lab_patterns = pattern.get('lab_patterns', {})
        if lab_patterns:
            max_score += 0.3
            lab_matches = 0
            total_lab_checks = 0
            
            for lab_param, expected_pattern in lab_patterns.items():
                total_lab_checks += 1
                actual_value = lab_results.get(lab_param)
                
                if actual_value is not None:
                    if expected_pattern == 'HIGH' and actual_value > self._get_high_threshold(lab_param):
                        lab_matches += 1
                    elif expected_pattern == 'LOW' and actual_value < self._get_low_threshold(lab_param):
                        lab_matches += 1
                    elif expected_pattern == 'NORMAL' and self._is_normal(lab_param, actual_value, demographics):
                        lab_matches += 1
            
            if total_lab_checks > 0:
                score += 0.3 * (lab_matches / total_lab_checks)
        
        # Vital sign matching (20% weight)
        vital_patterns = pattern.get('vital_patterns', {})
        if vital_patterns:
            max_score += 0.2
            vital_matches = 0
            total_vital_checks = 0
            
            for vital_param, expected_pattern in vital_patterns.items():
                total_vital_checks += 1
                actual_value = vital_signs.get(vital_param)
                
                if actual_value is not None:
                    if expected_pattern == 'HIGH' and actual_value > self._get_vital_high_threshold(vital_param):
                        vital_matches += 1
                    elif expected_pattern == 'LOW' and actual_value < self._get_vital_low_threshold(vital_param):
                        vital_matches += 1
            
            if total_vital_checks > 0:
                score += 0.2 * (vital_matches / total_vital_checks)
        
        # Risk factor matching (10% weight)
        risk_factors = pattern.get('risk_factors', [])
        if risk_factors:
            max_score += 0.1
            risk_matches = 0
            
            for risk_factor in risk_factors:
                if self._check_risk_factor(risk_factor, demographics, lifestyle, medical_history):
                    risk_matches += 1
            
            if risk_matches > 0:
                score += 0.1 * (risk_matches / len(risk_factors))
        
        # Normalize score
        if max_score > 0:
            score = score / max_score
        
        return min(1.0, score)
    
    def _get_matched_symptoms(self, pattern: Dict[str, Any], symptoms: Dict[str, Any]) -> List[str]:
        """Get list of matched symptoms"""
        matched = []
        pattern_symptoms = pattern.get('symptoms', [])
        
        for symptom in pattern_symptoms:
            symptom_key = symptom.lower().replace(' ', '_')
            if symptom_key in symptoms and symptoms[symptom_key]:
                matched.append(symptom)
        
        return matched
    
    def _get_matched_labs(self, pattern: Dict[str, Any], lab_results: Dict[str, Any]) -> List[str]:
        """Get list of matched lab patterns"""
        matched = []
        lab_patterns = pattern.get('lab_patterns', {})
        
        for lab_param, expected_pattern in lab_patterns.items():
            actual_value = lab_results.get(lab_param)
            if actual_value is not None:
                if expected_pattern == 'HIGH' and actual_value > self._get_high_threshold(lab_param):
                    matched.append(f"{lab_param}: HIGH")
                elif expected_pattern == 'LOW' and actual_value < self._get_low_threshold(lab_param):
                    matched.append(f"{lab_param}: LOW")
        
        return matched
    
    def _get_matched_vitals(self, pattern: Dict[str, Any], vital_signs: Dict[str, Any]) -> List[str]:
        """Get list of matched vital patterns"""
        matched = []
        vital_patterns = pattern.get('vital_patterns', {})
        
        for vital_param, expected_pattern in vital_patterns.items():
            actual_value = vital_signs.get(vital_param)
            if actual_value is not None:
                if expected_pattern == 'HIGH' and actual_value > self._get_vital_high_threshold(vital_param):
                    matched.append(f"{vital_param}: HIGH")
                elif expected_pattern == 'LOW' and actual_value < self._get_vital_low_threshold(vital_param):
                    matched.append(f"{vital_param}: LOW")
        
        return matched
    
    def _check_risk_factors(self, pattern: Dict[str, Any],
                           demographics: Dict[str, Any],
                           lifestyle: Dict[str, Any],
                           medical_history: Dict[str, Any]) -> bool:
        """Check if risk factors match"""
        risk_factors = pattern.get('risk_factors', [])
        if not risk_factors:
            return False
        
        for risk_factor in risk_factors:
            if self._check_risk_factor(risk_factor, demographics, lifestyle, medical_history):
                return True
        
        return False
    
    def _check_risk_factor(self, risk_factor: str,
                          demographics: Dict[str, Any],
                          lifestyle: Dict[str, Any],
                          medical_history: Dict[str, Any]) -> bool:
        """Check if a specific risk factor is present"""
        risk_lower = risk_factor.lower()
        
        # Age-based risk
        if 'age' in risk_lower:
            age = demographics.get('age')
            if age:
                if 'elderly' in risk_lower and age >= 60:
                    return True
                if 'young' in risk_lower and age < 18:
                    return True
        
        # Gender-based risk
        if 'gender' in risk_lower or 'sex' in risk_lower:
            gender = demographics.get('gender', '').lower()
            if gender in risk_lower:
                return True
        
        # Lifestyle risk
        if 'smoking' in risk_lower:
            smoking = lifestyle.get('smoking', '').lower()
            if 'active' in smoking or 'pecandu' in smoking:
                return True
        
        if 'alcohol' in risk_lower:
            alcohol = lifestyle.get('alcohol', '').lower()
            if 'active' in alcohol or 'pecandu' in alcohol:
                return True
        
        # Medical history risk
        past_diseases = medical_history.get('past_diseases', [])
        for disease in past_diseases:
            if risk_lower in disease.lower():
                return True
        
        return False
    
    def _get_high_threshold(self, lab_param: str) -> float:
        """Get high threshold for lab parameter"""
        thresholds = {
            'leukosit': 11000,
            'glucose': 126,
            'kreatinin': 1.2,
            'ureum': 45,
            'sgot': 40,
            'sgpt': 40
        }
        return thresholds.get(lab_param.lower(), float('inf'))
    
    def _get_low_threshold(self, lab_param: str) -> float:
        """Get low threshold for lab parameter"""
        thresholds = {
            'hemoglobin': 12.0,
            'hematocrit': 36.0,
            'leukosit': 4000,
            'trombosit': 150000,
            'glucose': 70
        }
        return thresholds.get(lab_param.lower(), float('-inf'))
    
    def _is_normal(self, lab_param: str, value: float, demographics: Dict[str, Any]) -> bool:
        """Check if lab value is normal"""
        high_threshold = self._get_high_threshold(lab_param)
        low_threshold = self._get_low_threshold(lab_param)
        return low_threshold <= value <= high_threshold
    
    def _get_vital_high_threshold(self, vital_param: str) -> float:
        """Get high threshold for vital sign"""
        thresholds = {
            'systolic_bp': 140,
            'diastolic_bp': 90,
            'temperature': 37.3,
            'heart_rate': 100
        }
        return thresholds.get(vital_param.lower(), float('inf'))
    
    def _get_vital_low_threshold(self, vital_param: str) -> float:
        """Get low threshold for vital sign"""
        thresholds = {
            'spo2': 95,
            'heart_rate': 60
        }
        return thresholds.get(vital_param.lower(), float('-inf'))

