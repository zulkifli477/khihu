"""
Imaging-Clinical Mapper
Maps imaging features to disease groups and clinical findings
"""
from typing import Dict, Any, List, Optional
import numpy as np

from src.utils.disease_group_mapper import DiseaseGroupMapper

class ImagingClinicalMapper:
    """
    Maps imaging features to clinical context
    Correlates imaging findings with symptoms, lab, and disease groups
    """
    
    def __init__(self):
        """Initialize imaging-clinical mapper"""
        self.disease_mapper = DiseaseGroupMapper()
        
        # Imaging-disease correlation patterns
        self.imaging_patterns = {
            # Chest X-ray patterns
            'chest_xray_consolidation': {
                'disease_groups': [
                    'Infectious.Respiratory Infections.Lower Respiratory Tract Infections',
                    'Infectious.Respiratory Infections.Tuberculosis'
                ],
                'support_level': 'MODERATE',
                'description': 'Konsolidasi paru pada X-ray thorax'
            },
            'chest_xray_pleural_effusion': {
                'disease_groups': [
                    'Infectious.Respiratory Infections.Lower Respiratory Tract Infections',
                    'Non-Infectious.Cardiovascular.Heart Failure'
                ],
                'support_level': 'MODERATE',
                'description': 'Efusi pleura pada X-ray thorax'
            },
            'chest_xray_pneumothorax': {
                'disease_groups': [
                    'Infectious.Respiratory Infections.Lower Respiratory Tract Infections'
                ],
                'support_level': 'HIGH',
                'description': 'Pneumotoraks pada X-ray thorax'
            },
            'chest_xray_normal': {
                'disease_groups': [],
                'support_level': 'LOW',
                'description': 'X-ray thorax dalam batas normal'
            },
            
            # CT patterns
            'ct_chest_ground_glass': {
                'disease_groups': [
                    'Infectious.Systemic Infections.COVID-19',
                    'Infectious.Respiratory Infections.Lower Respiratory Tract Infections'
                ],
                'support_level': 'MODERATE',
                'description': 'Ground glass opacity pada CT thorax'
            },
            'ct_chest_consolidation': {
                'disease_groups': [
                    'Infectious.Respiratory Infections.Lower Respiratory Tract Infections',
                    'Infectious.Respiratory Infections.Tuberculosis'
                ],
                'support_level': 'MODERATE',
                'description': 'Konsolidasi pada CT thorax'
            },
            'ct_abdomen_mass': {
                'disease_groups': [
                    'Non-Infectious.Neoplasms.Malignant Neoplasms'
                ],
                'support_level': 'LOW',  # Low because requires histopathology
                'description': 'Massa pada CT abdomen - memerlukan konfirmasi histopatologi'
            }
        }
    
    def map_features_to_findings(self, imaging_features: np.ndarray,
                                imaging_type: str,
                                body_part: Optional[str] = None,
                                metadata: Optional[Dict[str, Any]] = None) -> List[Dict[str, Any]]:
        """
        Map imaging features to clinical findings
        
        Args:
            imaging_features: Feature vector from imaging model
            imaging_type: Type of imaging (XRAY, CT)
            body_part: Body part examined
            metadata: Imaging metadata
            
        Returns:
            List of imaging findings with clinical correlation
        """
        findings = []
        
        # Simple rule-based mapping (in production, would use ML model)
        # For now, return generic findings based on imaging type and body part
        
        if imaging_type == 'XRAY' and body_part:
            body_part_lower = body_part.lower()
            
            if 'chest' in body_part_lower or 'thorax' in body_part_lower:
                # Chest X-ray findings
                findings.append({
                    'finding': 'chest_xray_consolidation',
                    'description': 'Temuan imaging menunjukkan konsolidasi paru',
                    'support_level': 'MODERATE',
                    'correlated_disease_groups': [
                        'Infectious.Respiratory Infections.Lower Respiratory Tract Infections',
                        'Infectious.Respiratory Infections.Tuberculosis'
                    ],
                    'note': 'Temuan imaging konsisten dengan pneumonia atau TB'
                })
        
        elif imaging_type == 'CT' and body_part:
            body_part_lower = body_part.lower()
            
            if 'chest' in body_part_lower or 'thorax' in body_part_lower:
                findings.append({
                    'finding': 'ct_chest_ground_glass',
                    'description': 'Temuan imaging menunjukkan ground glass opacity',
                    'support_level': 'MODERATE',
                    'correlated_disease_groups': [
                        'Infectious.Systemic Infections.COVID-19',
                        'Infectious.Respiratory Infections.Lower Respiratory Tract Infections'
                    ],
                    'note': 'Temuan imaging mendukung kemungkinan infeksi paru'
                })
        
        # If no specific findings, return generic
        if not findings:
            findings.append({
                'finding': 'imaging_reviewed',
                'description': 'Imaging telah direview',
                'support_level': 'LOW',
                'correlated_disease_groups': [],
                'note': 'Temuan imaging tidak spesifik - diperlukan korelasi dengan gejala dan lab'
            })
        
        return findings
    
    def correlate_with_clinical_data(self, imaging_findings: List[Dict[str, Any]],
                                    symptoms: Dict[str, Any],
                                    lab_data: Dict[str, Any],
                                    vital_signs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Correlate imaging findings with clinical data
        
        Args:
            imaging_findings: List of imaging findings
            symptoms: Symptoms dictionary
            lab_data: Lab data dictionary
            vital_signs: Vital signs dictionary
        
        Returns:
            Correlation analysis dictionary
        """
        correlation = {
            'imaging_findings': imaging_findings,
            'clinical_correlation': [],
            'support_level': 'LOW',
            'correlated_disease_groups': []
        }
        
        # Check if imaging findings support clinical findings
        for finding in imaging_findings:
            finding_type = finding.get('finding', '')
            support_level = finding.get('support_level', 'LOW')
            
            # Check correlation with symptoms
            if 'chest' in finding_type or 'respiratory' in finding_type.lower():
                if symptoms.get('cough') or symptoms.get('dyspnea'):
                    correlation['clinical_correlation'].append({
                        'type': 'symptom_imaging_match',
                        'description': 'Temuan imaging konsisten dengan gejala pernapasan',
                        'confidence': 'MODERATE'
                    })
            
            # Check correlation with lab
            if 'consolidation' in finding_type or 'pneumonia' in finding_type.lower():
                leukosit = lab_data.get('leukosit', 0)
                if leukosit > 10000:
                    correlation['clinical_correlation'].append({
                        'type': 'lab_imaging_match',
                        'description': 'Temuan imaging konsisten dengan leukositosis',
                        'confidence': 'MODERATE'
                    })
            
            # Aggregate support level
            if support_level == 'HIGH':
                correlation['support_level'] = 'HIGH'
            elif support_level == 'MODERATE' and correlation['support_level'] != 'HIGH':
                correlation['support_level'] = 'MODERATE'
            
            # Aggregate disease groups
            disease_groups = finding.get('correlated_disease_groups', [])
            correlation['correlated_disease_groups'].extend(disease_groups)
        
        # Remove duplicates
        correlation['correlated_disease_groups'] = list(set(correlation['correlated_disease_groups']))
        
        return correlation
    
    def generate_imaging_notes(self, correlation: Dict[str, Any]) -> str:
        """
        Generate imaging notes for clinical interpretation
        
        Args:
            correlation: Correlation analysis dictionary
            
        Returns:
            Imaging notes text
        """
        notes = []
        
        findings = correlation.get('imaging_findings', [])
        if findings:
            notes.append("Temuan imaging:")
            for finding in findings:
                desc = finding.get('description', '')
                note = finding.get('note', '')
                if desc:
                    notes.append(f"- {desc}")
                if note:
                    notes.append(f"  {note}")
        
        clinical_corr = correlation.get('clinical_correlation', [])
        if clinical_corr:
            notes.append("\nKorelasi klinis:")
            for corr in clinical_corr:
                notes.append(f"- {corr.get('description', '')}")
        
        if not notes:
            notes.append("Imaging telah direview. Temuan tidak spesifik - diperlukan korelasi dengan gejala dan lab.")
        
        return "\n".join(notes)

