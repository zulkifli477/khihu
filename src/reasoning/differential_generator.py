"""
Differential Generator
Step 3: Generates differential diagnosis candidates
Step 4: Prioritizes and selects primary and differential diagnoses
"""
from typing import Dict, Any, List, Optional
import yaml

from src.utils.helpers import load_yaml_config

class DifferentialGenerator:
    """
    Generates differential diagnosis candidates
    Prioritizes and selects primary diagnosis and 3 differentials
    """
    
    def __init__(self):
        """Initialize differential generator"""
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
    
    def generate_differentials(self, matched_patterns: List[Dict[str, Any]],
                              evidence: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate differential diagnosis list
        
        Args:
            matched_patterns: List of matched patterns with fit scores
            evidence: Aggregated evidence dictionary
            
        Returns:
            Differential diagnosis dictionary with primary and 3 differentials
        """
        if not matched_patterns:
            return {
                'diagnosis_utama': None,
                'diagnosis_banding': [],
                'reasoning': 'Tidak ada pola penyakit yang cocok dengan evidence yang tersedia'
            }
        
        # Step 3: Generate candidates (already sorted by fit score)
        candidates = matched_patterns[:10]  # Top 10 candidates
        
        # Step 4: Prioritize
        primary = self._select_primary_diagnosis(candidates, evidence)
        differentials = self._select_differential_diagnoses(candidates, primary, evidence)
        
        return {
            'diagnosis_utama': primary,
            'diagnosis_banding': differentials,
            'total_candidates': len(matched_patterns),
            'reasoning': self._generate_reasoning(primary, differentials, evidence)
        }
    
    def _select_primary_diagnosis(self, candidates: List[Dict[str, Any]],
                                 evidence: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """
        Select primary diagnosis from candidates
        
        Args:
            candidates: List of diagnosis candidates
            evidence: Aggregated evidence
            
        Returns:
            Primary diagnosis dictionary
        """
        if not candidates:
            return None
        
        # Select highest fit score
        primary_candidate = candidates[0]
        
        # Get ICD-10 info
        icd10_code = primary_candidate['icd10_code']
        disease_info = self._get_disease_info(icd10_code)
        
        return {
            'nama': primary_candidate['disease_name'],
            'icd10': icd10_code,
            'fit_score': primary_candidate['fit_score'],
            'category': primary_candidate['category'],
            'matched_evidence': {
                'symptoms': primary_candidate.get('matched_symptoms', []),
                'labs': primary_candidate.get('matched_labs', []),
                'vitals': primary_candidate.get('matched_vitals', [])
            },
            'severity_suggestion': disease_info.get('typical_severity', 'SEDANG')
        }
    
    def _select_differential_diagnoses(self, candidates: List[Dict[str, Any]],
                                      primary: Optional[Dict[str, Any]],
                                      evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Select 3 differential diagnoses
        
        Args:
            candidates: List of diagnosis candidates
            primary: Primary diagnosis
            evidence: Aggregated evidence
            
        Returns:
            List of 3 differential diagnoses
        """
        differentials = []
        
        if not primary:
            # If no primary, use top 3 candidates
            for candidate in candidates[:3]:
                icd10_code = candidate['icd10_code']
                disease_info = self._get_disease_info(icd10_code)
                
                differentials.append({
                    'nama': candidate['disease_name'],
                    'icd10': icd10_code,
                    'fit_score': candidate['fit_score'],
                    'category': candidate['category']
                })
        else:
            # Exclude primary, select top 3 different categories if possible
            primary_icd10 = primary['icd10']
            primary_category = primary.get('category', '')
            
            selected_categories = {primary_category}
            
            for candidate in candidates:
                if len(differentials) >= 3:
                    break
                
                candidate_icd10 = candidate['icd10_code']
                candidate_category = candidate.get('category', '')
                
                # Skip primary
                if candidate_icd10 == primary_icd10:
                    continue
                
                # Prefer different categories for better differential
                if candidate_category not in selected_categories or len(selected_categories) >= 3:
                    disease_info = self._get_disease_info(candidate_icd10)
                    
                    differentials.append({
                        'nama': candidate['disease_name'],
                        'icd10': candidate_icd10,
                        'fit_score': candidate['fit_score'],
                        'category': candidate_category
                    })
                    selected_categories.add(candidate_category)
        
        return differentials[:3]  # Ensure max 3
    
    def _generate_reasoning(self, primary: Optional[Dict[str, Any]],
                          differentials: List[Dict[str, Any]],
                          evidence: Dict[str, Any]) -> str:
        """Generate reasoning for diagnosis selection"""
        reasoning_parts = []
        
        if primary:
            reasoning_parts.append(f"Diagnosis utama: {primary['nama']} (ICD-10: {primary['icd10']})")
            reasoning_parts.append(f"Kesesuaian klinis: {primary['fit_score']:.1%}")
            
            matched = primary.get('matched_evidence', {})
            if matched.get('symptoms'):
                reasoning_parts.append(f"Gejala yang sesuai: {', '.join(matched['symptoms'])}")
            if matched.get('labs'):
                reasoning_parts.append(f"Lab yang sesuai: {', '.join(matched['labs'])}")
        
        if differentials:
            reasoning_parts.append(f"\nDiagnosis banding ({len(differentials)}):")
            for i, diff in enumerate(differentials, 1):
                reasoning_parts.append(f"{i}. {diff['nama']} (ICD-10: {diff['icd10']}, kesesuaian: {diff['fit_score']:.1%})")
        
        return "\n".join(reasoning_parts)
    
    def _get_disease_info(self, icd10_code: str) -> Dict[str, Any]:
        """Get disease info from ICD-10 config"""
        icd10_codes = self.icd10_config.get('icd10_codes', [])
        for disease_info in icd10_codes:
            if disease_info.get('code') == icd10_code:
                return disease_info
        return {}

