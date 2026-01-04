"""
Confidence Calibration Engine
Dynamically calibrates confidence based on multiple factors
Not static - influenced by data completeness, conflicts, imaging, safety rules
"""
from typing import Dict, Any, Optional, List

class ConfidenceCalibrationEngine:
    """
    Confidence calibration engine
    Dynamically adjusts confidence based on various factors
    """
    
    def __init__(self):
        """Initialize confidence calibration engine"""
        pass
    
    def calibrate_confidence(self, base_confidence: float,
                            evidence: Dict[str, Any],
                            reasoning_result: Dict[str, Any],
                            safety_result: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
        """
        Calibrate confidence based on multiple factors
        
        Args:
            base_confidence: Base confidence from reasoning engine
            evidence: Aggregated evidence
            reasoning_result: Reasoning result
            safety_result: Safety layer result (optional)
            
        Returns:
            Calibrated confidence dictionary
        """
        calibrated = base_confidence
        adjustments = []
        
        # Factor 1: Data completeness
        completeness = evidence.get('data_completeness', 1.0)
        if completeness < 0.5:
            adjustment = -0.2
            calibrated = max(0.0, calibrated + adjustment)
            adjustments.append({
                'factor': 'Data Completeness',
                'adjustment': adjustment,
                'reason': f'Data completeness rendah ({completeness:.1%})'
            })
        elif completeness < 0.7:
            adjustment = -0.1
            calibrated = max(0.0, calibrated + adjustment)
            adjustments.append({
                'factor': 'Data Completeness',
                'adjustment': adjustment,
                'reason': f'Data completeness sedang ({completeness:.1%})'
            })
        
        # Factor 2: Data conflicts
        conflicts = self._detect_data_conflicts(evidence, reasoning_result)
        if conflicts:
            adjustment = -0.15
            calibrated = max(0.0, calibrated + adjustment)
            adjustments.append({
                'factor': 'Data Conflicts',
                'adjustment': adjustment,
                'reason': f'{len(conflicts)} konflik data terdeteksi'
            })
        
        # Factor 3: Imaging support
        if evidence.get('imaging_findings'):
            imaging_support = evidence.get('imaging_support', {})
            support_level = imaging_support.get('imaging_support_level', 'LOW')
            
            if support_level == 'HIGH':
                adjustment = +0.1
                calibrated = min(1.0, calibrated + adjustment)
                adjustments.append({
                    'factor': 'Imaging Support',
                    'adjustment': adjustment,
                    'reason': 'Temuan imaging sangat mendukung diagnosis'
                })
            elif support_level == 'MODERATE':
                adjustment = +0.05
                calibrated = min(1.0, calibrated + adjustment)
                adjustments.append({
                    'factor': 'Imaging Support',
                    'adjustment': adjustment,
                    'reason': 'Temuan imaging mendukung diagnosis'
                })
        
        # Factor 4: Safety rule overrides
        if safety_result:
            safety_overrides = safety_result.get('safety_overrides', [])
            if safety_overrides:
                # Safety overrides reduce confidence
                adjustment = -0.1
                calibrated = max(0.0, calibrated + adjustment)
                adjustments.append({
                    'factor': 'Safety Overrides',
                    'adjustment': adjustment,
                    'reason': f'{len(safety_overrides)} safety override diterapkan'
                })
            
            # Red flags reduce confidence
            red_flags = safety_result.get('red_flags_detected', [])
            if red_flags:
                adjustment = -0.15
                calibrated = max(0.0, calibrated + adjustment)
                adjustments.append({
                    'factor': 'Red Flags',
                    'adjustment': adjustment,
                    'reason': f'{len(red_flags)} red flag terdeteksi'
                })
        
        # Factor 5: Multiple differentials with similar scores
        differentials = reasoning_result.get('diagnosis_banding', [])
        if len(differentials) >= 2:
            primary_score = reasoning_result.get('confidence', 0)
            second_score = differentials[0].get('fit_score', 0) if differentials else 0
            
            if abs(primary_score - second_score) < 0.1:
                adjustment = -0.1
                calibrated = max(0.0, calibrated + adjustment)
                adjustments.append({
                    'factor': 'Similar Differentials',
                    'adjustment': adjustment,
                    'reason': 'Beberapa diagnosis memiliki kesesuaian serupa'
                })
        
        # Ensure confidence is in valid range
        calibrated = max(0.0, min(1.0, calibrated))
        
        # Convert to percentage
        calibrated_percent = round(calibrated * 100, 1)
        
        # Determine label
        if calibrated >= 0.8:
            label = 'HIGH'
        elif calibrated >= 0.6:
            label = 'MODERATE'
        elif calibrated >= 0.4:
            label = 'LOW'
        else:
            label = 'VERY_LOW'
        
        return {
            'base_confidence': base_confidence,
            'calibrated_confidence': calibrated,
            'calibrated_percent': calibrated_percent,
            'confidence_label': label,
            'adjustments': adjustments,
            'calibration_factors': {
                'data_completeness': completeness,
                'data_conflicts': len(conflicts) if conflicts else 0,
                'imaging_support': bool(evidence.get('imaging_findings')),
                'safety_overrides': len(safety_result.get('safety_overrides', [])) if safety_result else 0
            }
        }
    
    def _detect_data_conflicts(self, evidence: Dict[str, Any],
                              reasoning_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Detect conflicts in clinical data"""
        conflicts = []
        
        # Check symptom-lab conflicts
        symptoms = evidence.get('symptoms', {})
        lab_results = evidence.get('lab_results', {})
        
        # Example: Fever but normal leukosit (could indicate viral vs bacterial)
        if symptoms.get('fever') and lab_results.get('leukosit'):
            leukosit = lab_results['leukosit']
            if 4000 <= leukosit <= 11000:  # Normal range
                conflicts.append({
                    'type': 'symptom_lab_conflict',
                    'description': 'Demam dengan leukosit normal - mungkin infeksi virus',
                    'severity': 'LOW'
                })
        
        # Check vital-lab conflicts
        vital_signs = evidence.get('vital_signs', {})
        if vital_signs.get('temperature', 0) >= 38.5:  # High fever
            if lab_results.get('leukosit', 0) < 4000:  # Low leukosit
                conflicts.append({
                    'type': 'vital_lab_conflict',
                    'description': 'Demam tinggi dengan leukopenia - perlu evaluasi lebih lanjut',
                    'severity': 'MODERATE'
                })
        
        return conflicts

