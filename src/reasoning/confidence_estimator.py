"""
Confidence Estimator
Step 5: Estimates confidence based on data completeness and evidence quality
"""
from typing import Dict, Any, List, Optional

class ConfidenceEstimator:
    """
    Estimates confidence in diagnosis based on:
    - Data completeness
    - Evidence quality
    - Pattern match strength
    """
    
    def __init__(self):
        """Initialize confidence estimator"""
        pass
    
    def estimate_confidence(self, evidence: Dict[str, Any],
                           primary_diagnosis: Optional[Dict[str, Any]],
                           matched_patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Estimate confidence in diagnosis
        
        Args:
            evidence: Aggregated evidence dictionary
            primary_diagnosis: Primary diagnosis dictionary
            matched_patterns: List of matched patterns
            
        Returns:
            Confidence estimation dictionary
        """
        # Calculate data completeness
        completeness = self._calculate_completeness(evidence)
        
        # Calculate evidence quality
        evidence_quality = self._calculate_evidence_quality(evidence, primary_diagnosis)
        
        # Calculate pattern match strength
        match_strength = self._calculate_match_strength(primary_diagnosis, matched_patterns)
        
        # Combine factors
        base_confidence = (completeness * 0.3) + (evidence_quality * 0.4) + (match_strength * 0.3)
        
        # Apply modifiers
        confidence = self._apply_modifiers(base_confidence, evidence, primary_diagnosis)
        
        # Convert to percentage
        confidence_percent = round(confidence * 100, 1)
        
        return {
            'confidence': confidence,
            'confidence_percent': confidence_percent,
            'confidence_label': self._get_confidence_label(confidence),
            'factors': {
                'completeness': completeness,
                'evidence_quality': evidence_quality,
                'match_strength': match_strength
            },
            'data_completeness': completeness,
            'missing_data': self._identify_missing_data(evidence)
        }
    
    def _calculate_completeness(self, evidence: Dict[str, Any]) -> float:
        """Calculate data completeness score"""
        total_checks = 0
        available_checks = 0
        
        # Demographics (required)
        demographics = evidence.get('demographics', {})
        total_checks += 3
        if demographics.get('age'):
            available_checks += 1
        if demographics.get('gender'):
            available_checks += 1
        if demographics.get('blood_type'):
            available_checks += 1
        
        # Symptoms (at least one)
        symptoms = evidence.get('symptoms', {})
        if symptoms:
            available_checks += 1
        total_checks += 1
        
        # Vital signs (important)
        vital_signs = evidence.get('vital_signs', {})
        vital_keys = ['temperature', 'systolic_bp', 'heart_rate', 'spo2']
        total_checks += len(vital_keys)
        for key in vital_keys:
            if vital_signs.get(key) is not None:
                available_checks += 1
        
        # Lab results (important)
        lab_results = evidence.get('lab_results', {})
        lab_keys = ['hemoglobin', 'leukosit', 'trombosit', 'glucose', 'kreatinin']
        total_checks += len(lab_keys)
        for key in lab_keys:
            if lab_results.get(key) is not None:
                available_checks += 1
        
        if total_checks == 0:
            return 0.0
        
        return available_checks / total_checks
    
    def _calculate_evidence_quality(self, evidence: Dict[str, Any],
                                   primary_diagnosis: Optional[Dict[str, Any]]) -> float:
        """Calculate evidence quality score"""
        quality = 0.5  # Base quality
        
        # Check if we have abnormal values (indicates active disease)
        abnormal_values = evidence.get('abnormal_values', [])
        if abnormal_values:
            quality += 0.2
        
        # Check if we have red flags (indicates severity)
        red_flags = evidence.get('red_flags', [])
        if red_flags:
            quality += 0.1  # Red flags increase quality (more definitive)
        
        # Check if primary diagnosis has strong match
        if primary_diagnosis:
            fit_score = primary_diagnosis.get('fit_score', 0)
            quality += fit_score * 0.2
        
        return min(1.0, quality)
    
    def _calculate_match_strength(self, primary_diagnosis: Optional[Dict[str, Any]],
                                 matched_patterns: List[Dict[str, Any]]) -> float:
        """Calculate pattern match strength"""
        if not primary_diagnosis or not matched_patterns:
            return 0.0
        
        # Primary diagnosis fit score
        primary_fit = primary_diagnosis.get('fit_score', 0)
        
        # Gap between primary and second best
        if len(matched_patterns) > 1:
            second_fit = matched_patterns[1].get('fit_score', 0)
            gap = primary_fit - second_fit
            # Larger gap = stronger match
            gap_bonus = min(0.2, gap * 0.5)
        else:
            gap_bonus = 0.0
        
        return min(1.0, primary_fit + gap_bonus)
    
    def _apply_modifiers(self, base_confidence: float,
                        evidence: Dict[str, Any],
                        primary_diagnosis: Optional[Dict[str, Any]]) -> float:
        """Apply modifiers to confidence"""
        confidence = base_confidence
        
        # Reduce confidence if missing critical data
        lab_results = evidence.get('lab_results', {})
        if not lab_results.get('leukosit') and not lab_results.get('hemoglobin'):
            confidence *= 0.9  # Missing basic lab
        
        if not evidence.get('vital_signs', {}).get('temperature'):
            confidence *= 0.95  # Missing temperature
        
        # Increase confidence if we have imaging support
        if evidence.get('imaging_findings'):
            confidence *= 1.05
            confidence = min(1.0, confidence)
        
        # Reduce confidence if multiple similar candidates
        # (handled in match_strength calculation)
        
        return max(0.0, min(1.0, confidence))
    
    def _get_confidence_label(self, confidence: float) -> str:
        """Get confidence label"""
        if confidence >= 0.8:
            return 'HIGH'
        elif confidence >= 0.6:
            return 'MODERATE'
        elif confidence >= 0.4:
            return 'LOW'
        else:
            return 'VERY_LOW'
    
    def _identify_missing_data(self, evidence: Dict[str, Any]) -> List[str]:
        """Identify missing critical data"""
        missing = []
        
        # Check demographics
        demographics = evidence.get('demographics', {})
        if not demographics.get('age'):
            missing.append('Usia')
        if not demographics.get('gender'):
            missing.append('Jenis kelamin')
        
        # Check vital signs
        vital_signs = evidence.get('vital_signs', {})
        if not vital_signs.get('temperature'):
            missing.append('Suhu tubuh')
        if not vital_signs.get('systolic_bp'):
            missing.append('Tekanan darah')
        
        # Check lab
        lab_results = evidence.get('lab_results', {})
        if not lab_results.get('leukosit'):
            missing.append('Leukosit')
        if not lab_results.get('hemoglobin'):
            missing.append('Hemoglobin')
        
        return missing

