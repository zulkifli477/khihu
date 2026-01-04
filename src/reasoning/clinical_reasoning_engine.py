"""
Clinical Reasoning Engine
Main engine that orchestrates the clinical reasoning process
Converts raw clinical data into logical medical diagnosis
"""
from typing import Dict, Any, Optional, List
from datetime import datetime

from src.reasoning.evidence_aggregator import EvidenceAggregator
from src.reasoning.pattern_matcher import PatternMatcher
from src.reasoning.differential_generator import DifferentialGenerator
from src.reasoning.confidence_estimator import ConfidenceEstimator
from src.reasoning.context_enricher import ClinicalContextEnricher
from src.utils.helpers import load_yaml_config
from src.utils.logger import setup_logger
from typing import List

class ClinicalReasoningEngine:
    """
    Clinical Reasoning Engine
    Rule-based, transparent, and auditable clinical reasoning
    """
    
    def __init__(self):
        """Initialize clinical reasoning engine"""
        self.logger = setup_logger("ClinicalReasoningEngine")
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
        
        # Initialize sub-components
        self.evidence_aggregator = EvidenceAggregator()
        self.pattern_matcher = PatternMatcher()
        self.differential_generator = DifferentialGenerator()
        self.confidence_estimator = ConfidenceEstimator()
        self.context_enricher = ClinicalContextEnricher()
    
    def reason(self, patient_data: Dict[str, Any],
              imaging_findings: Optional[List[Dict[str, Any]]] = None) -> Dict[str, Any]:
        """
        Perform clinical reasoning on patient data
        
        Args:
            patient_data: Patient data dictionary
            imaging_findings: Optional imaging findings list
            
        Returns:
            Complete reasoning result dictionary
        """
        # Step 1: Evidence Aggregation
        evidence = self.evidence_aggregator.aggregate(patient_data)
        
        # Add imaging findings if available
        if imaging_findings:
            evidence['imaging_findings'] = imaging_findings
        
        # Step 2: Pattern Matching
        matched_patterns = self.pattern_matcher.match_patterns(evidence)
        
        # Step 2.5: Clinical Context Enrichment
        enriched_context = self.context_enricher.enrich_context(evidence, matched_patterns)
        matched_patterns = enriched_context.get('enriched_patterns', matched_patterns)
        
        # Step 3 & 4: Differential Diagnosis Generation & Prioritization
        differentials = self.differential_generator.generate_differentials(
            matched_patterns,
            evidence
        )
        
        # Step 5: Confidence Estimation
        confidence_result = self.confidence_estimator.estimate_confidence(
            evidence,
            differentials.get('diagnosis_utama'),
            matched_patterns
        )
        
        # Generate clinical interpretation (enhanced)
        interpretation = self._generate_interpretation(
            evidence,
            differentials,
            confidence_result,
            enriched_context
        )
        
        # Determine severity
        severity = self._determine_severity(
            evidence,
            differentials.get('diagnosis_utama')
        )
        
        # Generate intervention recommendations
        intervention = self._generate_intervention(
            evidence,
            differentials.get('diagnosis_utama'),
            severity
        )
        
        # Generate action suggestions
        action_suggestions = self._generate_action_suggestions(
            evidence,
            differentials.get('diagnosis_utama'),
            confidence_result
        )
        
        # Generate medication recommendations
        medication_recommendations = self._generate_medication_recommendations(
            differentials.get('diagnosis_utama'),
            severity
        )
        
        # Generate safety warnings
        safety_warnings = self._generate_safety_warnings(
            evidence,
            differentials.get('diagnosis_utama')
        )
        
        # Compile final result
        result = {
            'diagnosis_utama': self._format_diagnosis(differentials.get('diagnosis_utama')),
            'diagnosis_banding': [
                self._format_diagnosis(diff) for diff in differentials.get('diagnosis_banding', [])
            ],
            'interpretasi': interpretation,
            'severity': severity,
            'risk_level': self._determine_risk_level(evidence, severity),
            'confidence': confidence_result['confidence'],
            'confidence_percent': confidence_result['confidence_percent'],
            'confidence_label': confidence_result['confidence_label'],
            'intervensi': intervention,
            'saran_tindakan': action_suggestions,
            'rekomendasi_obat': medication_recommendations,
            'safety_warning': safety_warnings,
            'reasoning_metadata': {
                'processed_at': datetime.now().isoformat(),
                'evidence_summary': {
                    'abnormal_values_count': len(evidence.get('abnormal_values', [])),
                    'red_flags_count': len(evidence.get('red_flags', [])),
                    'data_completeness': confidence_result.get('data_completeness', 0),
                    'missing_data': confidence_result.get('missing_data', [])
                },
                'pattern_matching': {
                    'total_patterns_matched': len(matched_patterns),
                    'top_3_fit_scores': [p['fit_score'] for p in matched_patterns[:3]]
                }
            }
        }
        
        return result
    
    def _generate_interpretation(self, evidence: Dict[str, Any],
                               differentials: Dict[str, Any],
                               confidence_result: Dict[str, Any],
                               enriched_context: Optional[Dict[str, Any]] = None) -> str:
        """Generate clinical interpretation in simple medical language"""
        interpretation_parts = []
        
        primary = differentials.get('diagnosis_utama')
        if not primary:
            return "Data klinis tidak lengkap untuk menghasilkan interpretasi yang memadai. Pemeriksaan lanjutan diperlukan."
        
        # Start with primary diagnosis (non-absolute language)
        interpretation_parts.append(
            f"Berdasarkan analisis data klinis yang tersedia, temuan utama mengarah pada kemungkinan {primary['nama']}."
        )
        
        # Add symptom correlation
        matched_evidence = primary.get('matched_evidence', {})
        symptoms = matched_evidence.get('symptoms', [])
        if symptoms:
            symptom_list = ', '.join(symptoms[:3])  # Limit to 3 main symptoms
            interpretation_parts.append(
                f"Gejala yang ditemukan seperti {symptom_list} menunjukkan korelasi dengan kondisi yang dicurigai."
            )
        
        # Add lab correlation
        labs = matched_evidence.get('labs', [])
        if labs:
            lab_list = ', '.join(labs[:2])  # Limit to 2 main labs
            interpretation_parts.append(
                f"Hasil laboratorium menunjukkan {lab_list} yang dapat mendukung kemungkinan diagnosis ini."
            )
        
        # Add vital signs correlation
        vitals = matched_evidence.get('vitals', [])
        if vitals:
            vital_list = ', '.join(vitals[:2])
            interpretation_parts.append(
                f"Tanda vital menunjukkan {vital_list} yang konsisten dengan temuan klinis."
            )
        
        # Add lifestyle factors as risk modifiers (not determinative)
        if enriched_context:
            lifestyle_mods = enriched_context.get('lifestyle_modifiers', {})
            smoking_mod = lifestyle_mods.get('smoking', {})
            if smoking_mod.get('factor', 1.0) > 1.0:
                interpretation_parts.append(
                    f"Faktor risiko: {smoking_mod.get('description', 'Riwayat merokok dapat memperberat kondisi.')}"
                )
            
            alcohol_mod = lifestyle_mods.get('alcohol', {})
            if alcohol_mod.get('factor', 1.0) > 1.0:
                interpretation_parts.append(
                    f"Faktor risiko: {alcohol_mod.get('description', 'Konsumsi alkohol dapat mempengaruhi kondisi.')}"
                )
        
        # Add demographic context
        demographics = evidence.get('demographics', {})
        age = demographics.get('age')
        gender = demographics.get('gender', '')
        if age and gender:
            interpretation_parts.append(
                f"Pertimbangan khusus: Pasien {gender}, {age} tahun memerlukan evaluasi sesuai kelompok usia."
            )
        
        # Add risk factors from medical history
        medical_history = evidence.get('medical_history', {})
        past_diseases = medical_history.get('past_diseases', [])
        if past_diseases:
            interpretation_parts.append(
                f"Riwayat penyakit terdahulu ({', '.join(past_diseases[:2])}) dapat mempengaruhi perjalanan penyakit."
            )
        
        # Add confidence note (non-absolute)
        confidence = confidence_result.get('confidence_percent', 0)
        if confidence < 60:
            interpretation_parts.append(
                "Keterbatasan data: Keyakinan diagnosis terbatas karena data yang tidak lengkap. Pemeriksaan penunjang lanjutan sangat disarankan untuk konfirmasi."
            )
        elif confidence < 80:
            interpretation_parts.append(
                "Pemeriksaan lanjutan disarankan untuk memperkuat diagnosis."
            )
        
        # Add imaging support if available
        if evidence.get('imaging_findings'):
            interpretation_parts.append(
                "Temuan imaging memberikan dukungan tambahan untuk evaluasi klinis."
            )
        
        # Add non-absolute disclaimer
        interpretation_parts.append(
            "Catatan penting: Interpretasi ini bersifat sementara dan merupakan alat bantu klinis. Diagnosis definitif memerlukan konfirmasi oleh dokter yang kompeten melalui evaluasi menyeluruh."
        )
        
        return " ".join(interpretation_parts)
    
    def _determine_severity(self, evidence: Dict[str, Any],
                           primary_diagnosis: Optional[Dict[str, Any]]) -> str:
        """Determine clinical severity"""
        # Check red flags first
        red_flags = evidence.get('red_flags', [])
        if red_flags:
            critical_flags = [f for f in red_flags if f.get('type') == 'CRITICAL']
            if critical_flags:
                return 'KRITIS'
        
        # Check abnormal values
        abnormal_values = evidence.get('abnormal_values', [])
        critical_abnormal = [
            a for a in abnormal_values
            if a.get('status') in ['CRITICAL', 'HIGH'] and
            a.get('parameter') in ['trombosit', 'spo2', 'glucose', 'systolic_bp']
        ]
        if critical_abnormal:
            return 'BERAT'
        
        # Use primary diagnosis suggestion
        if primary_diagnosis:
            severity_suggestion = primary_diagnosis.get('severity_suggestion', 'SEDANG')
            if severity_suggestion in ['RINGAN', 'SEDANG', 'BERAT', 'KRITIS']:
                return severity_suggestion
        
        # Default based on abnormal values count
        if len(abnormal_values) >= 3:
            return 'BERAT'
        elif len(abnormal_values) >= 1:
            return 'SEDANG'
        else:
            return 'RINGAN'
    
    def _determine_risk_level(self, evidence: Dict[str, Any], severity: str) -> str:
        """Determine risk level"""
        # Critical severity = HIGH risk
        if severity == 'KRITIS':
            return 'HIGH'
        
        # Check red flags
        red_flags = evidence.get('red_flags', [])
        if red_flags:
            return 'HIGH'
        
        # Check severity
        if severity == 'BERAT':
            return 'HIGH'
        elif severity == 'SEDANG':
            return 'MODERATE'
        else:
            return 'LOW'
    
    def _generate_intervention(self, evidence: Dict[str, Any],
                              primary_diagnosis: Optional[Dict[str, Any]],
                              severity: str) -> str:
        """Generate intervention recommendation"""
        interventions = []
        
        # Check for red flags
        red_flags = evidence.get('red_flags', [])
        if red_flags:
            interventions.append("SEGERA KE IGD / RUJUKAN EMERGENCY")
            return " | ".join(interventions)
        
        # Severity-based intervention
        if severity == 'KRITIS':
            interventions.append("SEGERA KE IGD / RUJUKAN EMERGENCY")
        elif severity == 'BERAT':
            interventions.append("Rujukan ke dokter spesialis")
            interventions.append("Monitoring ketat")
        elif severity == 'SEDANG':
            interventions.append("Observasi dan monitoring")
            interventions.append("Konsultasi dokter")
        else:
            interventions.append("Observasi")
            interventions.append("Konsultasi dokter jika gejala memburuk")
        
        return " | ".join(interventions)
    
    def _generate_action_suggestions(self, evidence: Dict[str, Any],
                                   primary_diagnosis: Optional[Dict[str, Any]],
                                   confidence_result: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Generate action suggestions"""
        suggestions = []
        
        # Low confidence = need more data
        if confidence_result.get('confidence_percent', 0) < 60:
            suggestions.append({
                'type': 'Pemeriksaan Lanjutan',
                'priority': 'HIGH',
                'description': 'Pemeriksaan penunjang tambahan diperlukan untuk konfirmasi diagnosis'
            })
        
        # Missing data suggestions
        missing_data = confidence_result.get('missing_data', [])
        if missing_data:
            suggestions.append({
                'type': 'Pemeriksaan Penunjang',
                'priority': 'MODERATE',
                'description': f"Lengkapi data: {', '.join(missing_data)}"
            })
        
        # Primary diagnosis-specific suggestions
        if primary_diagnosis:
            icd10_code = primary_diagnosis.get('icd10', '')
            disease_info = self._get_disease_info(icd10_code)
            
            recommended_tests = disease_info.get('recommended_tests', [])
            for test in recommended_tests:
                suggestions.append({
                    'type': 'Pemeriksaan Penunjang',
                    'priority': 'MODERATE',
                    'description': test
                })
        
        # Monitoring suggestions
        suggestions.append({
            'type': 'Monitoring',
            'priority': 'MODERATE',
            'description': 'Pantau gejala dan tanda vital secara berkala'
        })
        
        return suggestions
    
    def _generate_medication_recommendations(self,
                                           primary_diagnosis: Optional[Dict[str, Any]],
                                           severity: str) -> List[Dict[str, Any]]:
        """Generate medication recommendations (category only, NO dosage)"""
        recommendations = []
        
        if not primary_diagnosis:
            return recommendations
        
        icd10_code = primary_diagnosis.get('icd10', '')
        disease_info = self._get_disease_info(icd10_code)
        
        # Get drug categories from disease info
        drug_categories = disease_info.get('drug_categories', [])
        
        for category in drug_categories:
            recommendations.append({
                'kategori': category,
                'catatan': 'Konsultasi dokter untuk dosis dan resep yang tepat'
            })
        
        # Add disclaimer
        if not recommendations:
            recommendations.append({
                'kategori': 'Terapi sesuai indikasi',
                'catatan': 'Konsultasi dokter untuk rekomendasi obat yang tepat'
            })
        
        return recommendations
    
    def _generate_safety_warnings(self, evidence: Dict[str, Any],
                                 primary_diagnosis: Optional[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Generate safety warnings"""
        warnings = []
        
        # Always include disclaimer
        warnings.append({
            'type': 'DISCLAIMER',
            'message': 'AI ini hanya alat bantu klinis, bukan pengganti dokter.',
            'severity': 'INFO',
            'always_display': True
        })
        
        warnings.append({
            'type': 'LIMITATION',
            'message': 'Diagnosis ini bersifat sementara dan memerlukan konfirmasi oleh dokter yang kompeten.',
            'severity': 'INFO',
            'always_display': True
        })
        
        # Red flag warnings
        red_flags = evidence.get('red_flags', [])
        for red_flag in red_flags:
            warnings.append({
                'type': 'RED_FLAG',
                'message': red_flag.get('description', ''),
                'action': red_flag.get('action', ''),
                'severity': 'CRITICAL',
                'always_display': True
            })
        
        return warnings
    
    def _format_diagnosis(self, diagnosis: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
        """Format diagnosis for output"""
        if not diagnosis:
            return None
        
        return {
            'nama': diagnosis.get('nama', ''),
            'icd10': diagnosis.get('icd10', ''),
            'category': diagnosis.get('category', '')
        }
    
    def _get_disease_info(self, icd10_code: str) -> Dict[str, Any]:
        """Get disease info from ICD-10 config"""
        icd10_codes = self.icd10_config.get('icd10_codes', [])
        for disease_info in icd10_codes:
            if disease_info.get('code') == icd10_code:
                return disease_info
        return {}

