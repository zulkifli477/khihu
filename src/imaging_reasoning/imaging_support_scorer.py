"""
Imaging Support Scorer
Scores how much imaging findings support clinical diagnosis
"""
from typing import Dict, Any, List, Optional
import numpy as np

class ImagingSupportScorer:
    """
    Scores imaging support for clinical findings
    Determines support level: LOW, MODERATE, HIGH
    """
    
    def __init__(self):
        """Initialize imaging support scorer"""
        pass
    
    def score_support(self, imaging_findings: List[Dict[str, Any]],
                     clinical_diagnosis: Dict[str, Any],
                     symptoms: Dict[str, Any],
                     lab_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Score how much imaging supports clinical diagnosis
        
        Args:
            imaging_findings: List of imaging findings
            clinical_diagnosis: Clinical diagnosis from AI
            symptoms: Symptoms dictionary
            lab_data: Lab data dictionary
            
        Returns:
            Support score dictionary
        """
        diagnosis_code = clinical_diagnosis.get('diagnosis_primary', {}).get('code', '')
        diagnosis_name = clinical_diagnosis.get('diagnosis_primary', {}).get('nama', '')
        
        # Check if imaging findings correlate with diagnosis
        support_score = 0.0
        support_reasons = []
        
        # Check each finding
        for finding in imaging_findings:
            finding_type = finding.get('finding', '')
            correlated_groups = finding.get('correlated_disease_groups', [])
            
            # Check if finding supports diagnosis
            if self._finding_supports_diagnosis(finding_type, diagnosis_code, diagnosis_name):
                support_score += 0.3
                support_reasons.append(f"Temuan imaging '{finding.get('description', '')}' mendukung diagnosis")
            
            # Check disease group correlation
            if self._check_disease_group_correlation(correlated_groups, diagnosis_code):
                support_score += 0.2
                support_reasons.append("Temuan imaging konsisten dengan kelompok penyakit diagnosis")
        
        # Normalize score to [0, 1]
        support_score = min(1.0, support_score)
        
        # Determine support level
        if support_score >= 0.7:
            support_level = 'HIGH'
        elif support_score >= 0.4:
            support_level = 'MODERATE'
        else:
            support_level = 'LOW'
        
        return {
            'support_score': support_score,
            'support_level': support_level,
            'support_reasons': support_reasons,
            'imaging_findings_count': len(imaging_findings)
        }
    
    def _finding_supports_diagnosis(self, finding_type: str,
                                    diagnosis_code: str,
                                    diagnosis_name: str) -> bool:
        """
        Check if imaging finding supports diagnosis
        
        Args:
            finding_type: Type of imaging finding
            diagnosis_code: ICD-10 code
            diagnosis_name: Diagnosis name
            
        Returns:
            True if finding supports diagnosis
        """
        # Simple pattern matching
        finding_lower = finding_type.lower()
        diagnosis_lower = diagnosis_name.lower()
        
        # Respiratory findings support respiratory diagnoses
        if 'chest' in finding_lower or 'respiratory' in finding_lower:
            if any(term in diagnosis_lower for term in ['pneumonia', 'tb', 'tuberculosis', 'respiratory', 'ispa']):
                return True
        
        # COVID-19 specific
        if 'ground_glass' in finding_lower or 'covid' in finding_lower:
            if 'covid' in diagnosis_lower or diagnosis_code == 'U07.1':
                return True
        
        # TB specific
        if 'consolidation' in finding_lower and 'tb' in finding_lower:
            if 'tb' in diagnosis_lower or 'tuberculosis' in diagnosis_lower:
                return True
        
        return False
    
    def _check_disease_group_correlation(self, correlated_groups: List[str],
                                        diagnosis_code: str) -> bool:
        """
        Check if disease groups correlate with diagnosis
        
        Args:
            correlated_groups: List of disease group paths
            diagnosis_code: ICD-10 code
            
        Returns:
            True if correlated
        """
        # In real implementation, would check if diagnosis_code belongs to any group
        # For now, simple check
        return len(correlated_groups) > 0
    
    def generate_support_statement(self, support_score: Dict[str, Any],
                                   imaging_findings: List[Dict[str, Any]]) -> str:
        """
        Generate support statement for clinical interpretation
        
        Args:
            support_score: Support score dictionary
            imaging_findings: List of imaging findings
            
        Returns:
            Support statement text
        """
        support_level = support_score.get('support_level', 'LOW')
        reasons = support_score.get('support_reasons', [])
        
        statements = {
            'HIGH': 'Temuan imaging sangat mendukung diagnosis klinis.',
            'MODERATE': 'Temuan imaging mendukung diagnosis klinis.',
            'LOW': 'Temuan imaging memberikan dukungan terbatas untuk diagnosis klinis.'
        }
        
        statement = statements.get(support_level, statements['LOW'])
        
        if reasons:
            statement += " " + "; ".join(reasons)
        
        return statement

