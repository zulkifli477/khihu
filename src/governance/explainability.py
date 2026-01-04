"""
Explainability Layer
Explains clinical decisions without exposing internal model reasoning
Rule-based explanations only
"""
from typing import Dict, Any, Optional, List

class ExplainabilityLayer:
    """
    Explainability layer for clinical decisions
    Provides rule-based explanations without exposing model internals
    """
    
    def __init__(self):
        """Initialize explainability layer"""
        pass
    
    def explain_diagnosis(self, reasoning_result: Dict[str, Any],
                         evidence: Dict[str, Any],
                         matched_patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Explain diagnosis decision
        
        Args:
            reasoning_result: Clinical reasoning result
            evidence: Aggregated evidence
            matched_patterns: Matched disease patterns
            
        Returns:
            Explanation dictionary
        """
        primary_diagnosis = reasoning_result.get('diagnosis_utama')
        differentials = reasoning_result.get('diagnosis_banding', [])
        
        explanation = {
            'primary_diagnosis_explanation': self._explain_primary_diagnosis(
                primary_diagnosis, evidence, matched_patterns
            ),
            'differential_explanations': [
                self._explain_differential(diff, evidence) for diff in differentials
            ],
            'supporting_factors': self._identify_supporting_factors(
                primary_diagnosis, evidence
            ),
            'contradicting_factors': self._identify_contradicting_factors(
                primary_diagnosis, evidence
            ),
            'confidence_basis': self._explain_confidence_basis(
                reasoning_result, evidence
            )
        }
        
        return explanation
    
    def _explain_primary_diagnosis(self, primary_diagnosis: Optional[Dict[str, Any]],
                                   evidence: Dict[str, Any],
                                   matched_patterns: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Explain primary diagnosis selection"""
        if not primary_diagnosis:
            return {
                'reason': 'No primary diagnosis selected',
                'explanation': 'Data tidak cukup untuk menentukan diagnosis utama'
            }
        
        # Find matching pattern
        primary_icd10 = primary_diagnosis.get('icd10', '')
        matched_pattern = None
        for pattern in matched_patterns:
            if pattern.get('icd10_code') == primary_icd10:
                matched_pattern = pattern
                break
        
        if not matched_pattern:
            return {
                'reason': 'Pattern match not found',
                'explanation': 'Diagnosis dipilih berdasarkan analisis klinis'
            }
        
        fit_score = matched_pattern.get('fit_score', 0)
        matched_symptoms = matched_pattern.get('matched_symptoms', [])
        matched_labs = matched_pattern.get('matched_labs', [])
        
        explanation_parts = []
        
        # Explain based on fit score
        if fit_score >= 0.8:
            explanation_parts.append(f"Kesesuaian klinis tinggi ({fit_score:.1%})")
        elif fit_score >= 0.6:
            explanation_parts.append(f"Kesesuaian klinis sedang ({fit_score:.1%})")
        else:
            explanation_parts.append(f"Kesesuaian klinis terbatas ({fit_score:.1%})")
        
        # Explain symptom matches
        if matched_symptoms:
            explanation_parts.append(
                f"Gejala yang sesuai: {', '.join(matched_symptoms[:3])}"
            )
        
        # Explain lab matches
        if matched_labs:
            explanation_parts.append(
                f"Hasil lab yang sesuai: {', '.join(matched_labs[:2])}"
            )
        
        return {
            'reason': 'Pattern matching dengan evidence klinis',
            'explanation': ' | '.join(explanation_parts),
            'fit_score': fit_score,
            'matched_evidence_count': len(matched_symptoms) + len(matched_labs)
        }
    
    def _explain_differential(self, differential: Dict[str, Any],
                             evidence: Dict[str, Any]) -> Dict[str, Any]:
        """Explain differential diagnosis"""
        icd10 = differential.get('icd10', '')
        name = differential.get('nama', '')
        fit_score = differential.get('fit_score', 0)
        
        return {
            'diagnosis': name,
            'icd10': icd10,
            'reason': f'Kandidat diagnosis dengan kesesuaian {fit_score:.1%}',
            'explanation': f'{name} dipertimbangkan sebagai diagnosis banding karena adanya beberapa gejala dan temuan yang konsisten, meskipun kesesuaiannya lebih rendah dibanding diagnosis utama.'
        }
    
    def _identify_supporting_factors(self, primary_diagnosis: Optional[Dict[str, Any]],
                                    evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify factors supporting diagnosis"""
        supporting = []
        
        if not primary_diagnosis:
            return supporting
        
        matched_evidence = primary_diagnosis.get('matched_evidence', {})
        
        # Supporting symptoms
        symptoms = matched_evidence.get('symptoms', [])
        if symptoms:
            supporting.append({
                'type': 'symptoms',
                'description': f'Gejala yang mendukung: {", ".join(symptoms[:3])}',
                'strength': 'MODERATE'
            })
        
        # Supporting lab results
        labs = matched_evidence.get('labs', [])
        if labs:
            supporting.append({
                'type': 'lab_results',
                'description': f'Hasil lab yang mendukung: {", ".join(labs[:2])}',
                'strength': 'HIGH'
            })
        
        # Supporting vital signs
        vitals = matched_evidence.get('vitals', [])
        if vitals:
            supporting.append({
                'type': 'vital_signs',
                'description': f'Tanda vital yang mendukung: {", ".join(vitals[:2])}',
                'strength': 'MODERATE'
            })
        
        # Imaging support
        if evidence.get('imaging_findings'):
            supporting.append({
                'type': 'imaging',
                'description': 'Temuan imaging memberikan dukungan tambahan',
                'strength': 'MODERATE'
            })
        
        return supporting
    
    def _identify_contradicting_factors(self, primary_diagnosis: Optional[Dict[str, Any]],
                                       evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify factors contradicting diagnosis"""
        contradicting = []
        
        if not primary_diagnosis:
            return contradicting
        
        # Check for missing expected findings
        matched_evidence = primary_diagnosis.get('matched_evidence', {})
        expected_symptoms = primary_diagnosis.get('expected_symptoms', [])
        found_symptoms = matched_evidence.get('symptoms', [])
        
        missing_symptoms = [s for s in expected_symptoms if s not in found_symptoms]
        if missing_symptoms:
            contradicting.append({
                'type': 'missing_symptoms',
                'description': f'Gejala yang diharapkan tidak ditemukan: {", ".join(missing_symptoms[:2])}',
                'impact': 'LOW'
            })
        
        # Check for conflicting lab results
        abnormal_values = evidence.get('abnormal_values', [])
        conflicting_labs = [a for a in abnormal_values if a.get('status') == 'CONFLICTING']
        if conflicting_labs:
            contradicting.append({
                'type': 'conflicting_labs',
                'description': 'Beberapa hasil lab menunjukkan pola yang tidak konsisten',
                'impact': 'MODERATE'
            })
        
        return contradicting
    
    def _explain_confidence_basis(self, reasoning_result: Dict[str, Any],
                                  evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Explain confidence basis"""
        confidence_percent = reasoning_result.get('confidence_percent', 0)
        confidence_result = reasoning_result.get('confidence_result', {})
        
        basis = []
        
        # Data completeness
        completeness = confidence_result.get('data_completeness', 0)
        if completeness < 0.7:
            basis.append({
                'factor': 'Data Completeness',
                'value': f'{completeness:.1%}',
                'impact': 'NEGATIVE',
                'explanation': 'Data tidak lengkap mengurangi keyakinan diagnosis'
            })
        else:
            basis.append({
                'factor': 'Data Completeness',
                'value': f'{completeness:.1%}',
                'impact': 'POSITIVE',
                'explanation': 'Data lengkap meningkatkan keyakinan diagnosis'
            })
        
        # Evidence quality
        evidence_quality = confidence_result.get('evidence_quality', 0)
        if evidence_quality >= 0.7:
            basis.append({
                'factor': 'Evidence Quality',
                'value': f'{evidence_quality:.1%}',
                'impact': 'POSITIVE',
                'explanation': 'Kualitas evidence baik dengan abnormal values yang jelas'
            })
        
        # Pattern match strength
        match_strength = confidence_result.get('match_strength', 0)
        if match_strength >= 0.7:
            basis.append({
                'factor': 'Pattern Match',
                'value': f'{match_strength:.1%}',
                'impact': 'POSITIVE',
                'explanation': 'Pola penyakit sangat sesuai dengan evidence'
            })
        
        # Red flags
        red_flags = evidence.get('red_flags', [])
        if red_flags:
            basis.append({
                'factor': 'Red Flags',
                'value': f'{len(red_flags)} detected',
                'impact': 'NEGATIVE',
                'explanation': 'Adanya red flags memerlukan evaluasi lebih lanjut'
            })
        
        return basis
    
    def generate_explainability_summary(self, explanation: Dict[str, Any]) -> str:
        """
        Generate human-readable explainability summary
        
        Args:
            explanation: Explanation dictionary
            
        Returns:
            Summary text
        """
        summary_parts = []
        
        # Primary diagnosis explanation
        primary_expl = explanation.get('primary_diagnosis_explanation', {})
        if primary_expl:
            summary_parts.append(
                f"Diagnosis Utama: {primary_expl.get('explanation', '')}"
            )
        
        # Supporting factors
        supporting = explanation.get('supporting_factors', [])
        if supporting:
            summary_parts.append(
                f"Faktor Pendukung: {len(supporting)} faktor mendukung diagnosis"
            )
        
        # Contradicting factors
        contradicting = explanation.get('contradicting_factors', [])
        if contradicting:
            summary_parts.append(
                f"Faktor Penolak: {len(contradicting)} faktor yang perlu dipertimbangkan"
            )
        
        # Confidence basis
        confidence_basis = explanation.get('confidence_basis', [])
        if confidence_basis:
            summary_parts.append(
                f"Basis Keyakinan: {len(confidence_basis)} faktor mempengaruhi confidence"
            )
        
        return " | ".join(summary_parts) if summary_parts else "Penjelasan tidak tersedia"

