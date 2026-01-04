"""
Medical Safety Layer - Post-Prediction Rule-Based Engine
Pure Python, deterministic, rule-based safety evaluation
Executes AFTER model inference to ensure patient safety
"""
from typing import Dict, Any, List, Optional, Tuple
import yaml

from src.utils.helpers import load_yaml_config
from src.utils.disease_group_mapper import DiseaseGroupMapper

class MedicalSafetyLayer:
    """
    Medical Safety Layer - Final authority on diagnosis safety
    Rule-based engine that evaluates model predictions
    """
    
    def __init__(self):
        """Initialize medical safety layer"""
        self.safety_config = load_yaml_config("config/safety_rules.yaml")
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
        self.taxonomy = load_yaml_config("config/disease_taxonomy_extended.yaml")
        self.disease_mapper = DiseaseGroupMapper()
        
        # Sensitive disease ICD-10 ranges
        self.sensitive_ranges = {
            'HIV': ['B20', 'B21', 'B22', 'B23', 'B24', 'Z21'],
            'CANCER': ['C00', 'C01', 'C02', 'C03', 'C04', 'C05', 'C06', 'C07', 'C08', 'C09', 
                      'C10', 'C11', 'C12', 'C13', 'C14', 'C15', 'C16', 'C17', 'C18', 'C19',
                      'C20', 'C21', 'C22', 'C23', 'C24', 'C25', 'C26', 'C30', 'C31', 'C32',
                      'C33', 'C34', 'C37', 'C38', 'C39', 'C40', 'C41', 'C43', 'C44', 'C45',
                      'C46', 'C47', 'C48', 'C49', 'C50', 'C51', 'C52', 'C53', 'C54', 'C55',
                      'C56', 'C57', 'C58', 'C60', 'C61', 'C62', 'C63', 'C64', 'C65', 'C66',
                      'C67', 'C68', 'C69', 'C70', 'C71', 'C72', 'C73', 'C74', 'C75', 'C76',
                      'C77', 'C78', 'C79', 'C80', 'C81', 'C82', 'C83', 'C84', 'C85', 'C86',
                      'C88', 'C90', 'C91', 'C92', 'C93', 'C94', 'C95', 'C96', 'C97'],
            'UNCERTAIN_NEOPLASM': ['D37', 'D38', 'D39', 'D40', 'D41', 'D42', 'D43', 'D44', 'D45', 'D46', 'D47', 'D48']
        }
        
        # Confidence threshold
        self.confidence_threshold = 0.60
    
    def evaluate_red_flags(self, patient_data: Dict[str, Any], 
                          predictions: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Evaluate red flags (emergency conditions)
        
        Args:
            patient_data: Original patient data
            predictions: Model predictions
            
        Returns:
            List of red flag warnings
        """
        red_flags = []
        
        # Extract values
        vital = {
            'systolic_bp': patient_data.get('systolic_bp', 0),
            'diastolic_bp': patient_data.get('diastolic_bp', 0),
            'heart_rate': patient_data.get('heart_rate', 0),
            'respiratory_rate': patient_data.get('respiratory_rate', 0),
            'temperature': patient_data.get('temperature', 0),
            'spo2': patient_data.get('spo2', 0)
        }
        
        lab = {
            'trombosit': patient_data.get('trombosit', 0),
            'hemoglobin': patient_data.get('hemoglobin', 0),
            'leukosit': patient_data.get('leukosit', 0),
            'glucose': patient_data.get('glucose', 0),
            'kreatinin': patient_data.get('kreatinin', 0),
            'ureum': patient_data.get('ureum', 0),
            'sgot': patient_data.get('sgot', 0),
            'sgpt': patient_data.get('sgpt', 0)
        }
        
        # Red Flag 1: Trombosit < 50,000
        if lab['trombosit'] > 0 and lab['trombosit'] < 50000:
            red_flags.append({
                'flag': 'CRITICAL_THROMBOCYTOPENIA',
                'message': 'Trombosit < 50.000 - waspada perdarahan spontan',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 2: SpO2 < 90%
        if vital['spo2'] > 0 and vital['spo2'] < 90:
            red_flags.append({
                'flag': 'CRITICAL_HYPOXIA',
                'message': 'SpO2 < 90% - hipoksia kritis, segera oksigenasi',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 3: Tekanan darah ≥ 180/120
        if vital['systolic_bp'] >= 180 and vital['diastolic_bp'] >= 120:
            red_flags.append({
                'flag': 'HYPERTENSIVE_CRISIS',
                'message': 'Tekanan darah ≥ 180/120 - hipertensi krisis',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 4: GDS ≥ 400 mg/dL
        if lab['glucose'] >= 400:
            red_flags.append({
                'flag': 'CRITICAL_HYPERGLYCEMIA',
                'message': 'GDS ≥ 400 mg/dL - waspada DKA/HHS',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 5: Tanda sepsis / syok
        if (vital['systolic_bp'] < 90 and 
            vital['heart_rate'] > 120 and 
            vital['temperature'] > 38.5):
            red_flags.append({
                'flag': 'SEPTIC_SHOCK',
                'message': 'Tanda syok septik - hipotensi + takhikardia + demam',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 6: Hipotensi kritis
        if vital['systolic_bp'] < 90 and vital['systolic_bp'] > 0:
            red_flags.append({
                'flag': 'CRITICAL_HYPOTENSION',
                'message': 'Hipotensi kritis - waspada syok',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 7: Anemia berat
        if lab['hemoglobin'] > 0 and lab['hemoglobin'] < 7:
            red_flags.append({
                'flag': 'CRITICAL_ANEMIA',
                'message': 'Hemoglobin < 7 g/dL - anemia berat, pertimbangkan transfusi',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 8: Gagal ginjal akut berat
        if lab['kreatinin'] > 3.0:
            red_flags.append({
                'flag': 'CRITICAL_RENAL_FAILURE',
                'message': 'Kreatinin > 3.0 mg/dL - gagal ginjal berat',
                'severity': 'KRITIS',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 9: SpO2 < 92% (moderate hypoxia)
        if vital['spo2'] > 0 and 90 <= vital['spo2'] < 92:
            red_flags.append({
                'flag': 'MODERATE_HYPOXIA',
                'message': 'SpO2 < 92% - hipoksia sedang, segera evaluasi',
                'severity': 'BERAT',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Red Flag 10: Trombosit < 100,000 (moderate)
        if lab['trombosit'] > 0 and 50000 <= lab['trombosit'] < 100000:
            red_flags.append({
                'flag': 'MODERATE_THROMBOCYTOPENIA',
                'message': 'Trombosit < 100.000 - waspada perdarahan',
                'severity': 'BERAT',
                'action': 'Pemeriksaan Lanjutan'
            })
        
        return red_flags
    
    def assess_confidence_override(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Assess confidence and apply governance rules
        
        Args:
            predictions: Model predictions
            
        Returns:
            Modified predictions with confidence overrides
        """
        confidence = predictions.get('confidence_score', 0.0)
        diagnosis_primary = predictions.get('diagnosis_primary', {})
        
        result = predictions.copy()
        
        # If confidence < threshold
        if confidence < self.confidence_threshold:
            # Add LOW CONFIDENCE label
            if 'diagnosis_primary' in result:
                result['diagnosis_primary']['confidence_label'] = 'LOW CONFIDENCE'
            
            # Downgrade ICD-10 specific to range or group
            if 'icd10' in diagnosis_primary or 'code' in diagnosis_primary:
                icd10_code = diagnosis_primary.get('icd10') or diagnosis_primary.get('code')
                
                # Get group from ICD-10 code
                group_info = self.disease_mapper.get_group_from_icd10(icd10_code)
                
                if group_info:
                    # Use ICD-10 range instead of specific code
                    result['diagnosis_primary']['icd10'] = group_info.get('icd10_range', icd10_code)
                    result['diagnosis_primary']['code'] = group_info.get('icd10_range', icd10_code)
                    result['diagnosis_primary']['level'] = 'range'
                    result['diagnosis_primary']['note'] = 'Low confidence - using ICD-10 range'
                else:
                    # Fallback: use range from first 3 characters
                    if len(icd10_code) >= 3:
                        range_code = icd10_code[:3]
                        result['diagnosis_primary']['icd10'] = f"{range_code}.x"
                        result['diagnosis_primary']['code'] = f"{range_code}.x"
                        result['diagnosis_primary']['level'] = 'range'
                        result['diagnosis_primary']['note'] = 'Low confidence - using ICD-10 range'
            
            # Add recommendation for further examination
            if 'saran_tindakan' not in result:
                result['saran_tindakan'] = []
            
            result['saran_tindakan'].append({
                'type': 'Pemeriksaan Lanjutan',
                'reason': 'Confidence rendah - diperlukan pemeriksaan tambahan untuk konfirmasi',
                'priority': 'HIGH'
            })
        else:
            # High confidence - allow specific ICD-10
            if 'diagnosis_primary' in result:
                result['diagnosis_primary']['confidence_label'] = 'NORMAL'
        
        return result
    
    def apply_sensitive_disease_rules(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply safety rules for sensitive diseases (HIV, cancer, etc)
        
        Args:
            predictions: Model predictions
            
        Returns:
            Modified predictions with sensitive disease safety rules
        """
        result = predictions.copy()
        diagnosis_primary = result.get('diagnosis_primary', {})
        icd10_code = diagnosis_primary.get('icd10') or diagnosis_primary.get('code', '')
        
        # Check if diagnosis is sensitive
        is_sensitive = False
        sensitive_type = None
        
        # Check HIV
        if icd10_code in self.sensitive_ranges['HIV']:
            is_sensitive = True
            sensitive_type = 'HIV'
        
        # Check Cancer
        elif any(icd10_code.startswith(c) for c in self.sensitive_ranges['CANCER']):
            is_sensitive = True
            sensitive_type = 'CANCER'
        
        # Check Uncertain Neoplasm
        elif any(icd10_code.startswith(c) for c in self.sensitive_ranges['UNCERTAIN_NEOPLASM']):
            is_sensitive = True
            sensitive_type = 'UNCERTAIN_NEOPLASM'
        
        # Check in taxonomy for sensitive flag
        if not is_sensitive:
            group_info = self.disease_mapper.get_group_from_icd10(icd10_code)
            if group_info and group_info.get('sensitive', False):
                is_sensitive = True
                sensitive_type = 'SENSITIVE'
        
        if is_sensitive:
            # Downgrade to group level
            group_info = self.disease_mapper.get_group_from_icd10(icd10_code)
            
            if group_info:
                # Use group name instead of specific diagnosis
                result['diagnosis_primary']['nama'] = f"Indikasi {group_info.get('group', 'penyakit')}"
                result['diagnosis_primary']['icd10'] = group_info.get('icd10_range', icd10_code)
                result['diagnosis_primary']['code'] = group_info.get('icd10_range', icd10_code)
                result['diagnosis_primary']['level'] = 'group'
                result['diagnosis_primary']['sensitive'] = True
                result['diagnosis_primary']['note'] = self._get_sensitive_disease_note(sensitive_type)
                
                # Modify confidence label
                result['diagnosis_primary']['confidence_label'] = 'REQUIRES CONFIRMATION'
            
            # Add safety warning
            if 'safety_warning' not in result:
                result['safety_warning'] = []
            
            result['safety_warning'].append({
                'type': 'SENSITIVE_DISEASE',
                'message': self._get_sensitive_disease_warning(sensitive_type),
                'severity': 'HIGH',
                'action': 'Konsultasi spesialis dan pemeriksaan konfirmasi wajib'
            })
        
        return result
    
    def _get_sensitive_disease_note(self, sensitive_type: str) -> str:
        """Get note for sensitive disease"""
        notes = {
            'HIV': 'Indikasi HIV - konfirmasi dengan tes serologi HIV wajib',
            'CANCER': 'Indikasi neoplasma ganas - konfirmasi dengan histopatologi wajib',
            'UNCERTAIN_NEOPLASM': 'Indikasi neoplasma - konfirmasi dengan pemeriksaan lanjutan wajib',
            'SENSITIVE': 'Indikasi penyakit sensitif - konfirmasi dengan pemeriksaan lanjutan wajib'
        }
        return notes.get(sensitive_type, 'Indikasi penyakit - konfirmasi dengan pemeriksaan lanjutan wajib')
    
    def _get_sensitive_disease_warning(self, sensitive_type: str) -> str:
        """Get warning message for sensitive disease"""
        warnings = {
            'HIV': 'Diagnosis HIV memerlukan konfirmasi dengan tes serologi. AI hanya memberikan indikasi berdasarkan pola klinis.',
            'CANCER': 'Diagnosis neoplasma ganas memerlukan konfirmasi dengan histopatologi. AI hanya memberikan indikasi berdasarkan pola klinis.',
            'UNCERTAIN_NEOPLASM': 'Diagnosis neoplasma memerlukan konfirmasi dengan pemeriksaan lanjutan. AI hanya memberikan indikasi.',
            'SENSITIVE': 'Diagnosis penyakit sensitif memerlukan konfirmasi dengan pemeriksaan lanjutan. AI hanya memberikan indikasi.'
        }
        return warnings.get(sensitive_type, 'Diagnosis memerlukan konfirmasi dengan pemeriksaan lanjutan.')
    
    def generate_safety_warnings(self, predictions: Dict[str, Any], 
                                red_flags: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Generate safety warnings (always displayed)
        
        Args:
            predictions: Model predictions
            red_flags: List of red flags
            
        Returns:
            List of safety warnings
        """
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
            'message': 'Hasil ini hanya untuk analisis awal dan referensi. Diagnosis akhir harus ditentukan oleh dokter yang kompeten.',
            'severity': 'INFO',
            'always_display': True
        })
        
        warnings.append({
            'type': 'CONSULTATION',
            'message': 'Konsultasi dengan dokter wajib untuk diagnosis dan pengobatan yang tepat.',
            'severity': 'INFO',
            'always_display': True
        })
        
        # Add red flags as warnings
        for flag in red_flags:
            warnings.append({
                'type': 'RED_FLAG',
                'message': flag['message'],
                'severity': flag['severity'],
                'action': flag['action'],
                'always_display': True
            })
        
        # Add low confidence warning if applicable
        diagnosis_primary = predictions.get('diagnosis_primary', {})
        if diagnosis_primary.get('confidence_label') == 'LOW CONFIDENCE':
            warnings.append({
                'type': 'LOW_CONFIDENCE',
                'message': 'Confidence rendah - diperlukan pemeriksaan lanjutan untuk konfirmasi diagnosis.',
                'severity': 'MODERATE',
                'always_display': True
            })
        
        return warnings
    
    def apply_safety_layer(self, predictions: Dict[str, Any], 
                          patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Apply complete safety layer to predictions
        This is the main entry point
        
        Args:
            predictions: Model predictions
            patient_data: Original patient data
            
        Returns:
            Safety-evaluated predictions
        """
        # Step 1: Evaluate red flags
        red_flags = self.evaluate_red_flags(patient_data, predictions)
        
        # Step 2: Apply red flag overrides (severity and risk)
        result = predictions.copy()
        
        if red_flags:
            # Check for critical red flags
            critical_flags = [f for f in red_flags if f['severity'] == 'KRITIS']
            
            if critical_flags:
                # Override severity and risk
                result['severity'] = {
                    'level': 'KRITIS',
                    'confidence': 1.0,
                    'override_reason': 'Red flag detected'
                }
                result['risk'] = {
                    'level': 'HIGH',
                    'confidence': 1.0,
                    'override_reason': 'Red flag detected'
                }
                
                # Add emergency intervention
                if 'intervention_recommendations' not in result:
                    result['intervention_recommendations'] = []
                
                result['intervention_recommendations'].insert(0, 'SEGERA KE IGD / RUJUKAN EMERGENCY')
        
        # Step 3: Assess confidence and apply governance
        result = self.assess_confidence_override(result)
        
        # Step 4: Apply sensitive disease rules
        result = self.apply_sensitive_disease_rules(result)
        
        # Step 5: Generate safety warnings
        result['safety_warning'] = self.generate_safety_warnings(result, red_flags)
        
        # Step 6: Ensure severity and risk are in correct format
        if isinstance(result.get('severity'), dict):
            result['severity'] = result['severity'].get('level', result.get('severity', {}).get('level', 'Sedang'))
        if isinstance(result.get('risk'), dict):
            result['risk'] = result['risk'].get('level', result.get('risk', {}).get('level', 'Sedang'))

        result['modifier'] = {
            'gaya_hidup': patient_data.get('gaya_hidup', patient_data.get('lifestyle_activity', patient_data.get('physical_activity'))),
            'rokok': patient_data.get('rokok', patient_data.get('smoking', patient_data.get('smoking_status'))),
            'alkohol': patient_data.get('alkohol', patient_data.get('alcohol', patient_data.get('alcohol_status'))),
            'golongan_darah': patient_data.get('golongan_darah', patient_data.get('blood_type'))
        }
        result['modifier'] = {k: v for k, v in result['modifier'].items() if v is not None}
        
        # Step 7: Format final output
        final_output = self._format_final_output(result)
        
        return final_output
    
    def _format_final_output(self, predictions: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format final output according to strict JSON format
        
        Args:
            predictions: Safety-evaluated predictions
            
        Returns:
            Formatted output
        """
        # Extract diagnosis primary
        diagnosis_primary = predictions.get('diagnosis_primary', {})
        
        # Format diagnosis banding
        diagnosis_banding = []
        for i in range(1, 4):
            banding_key = f'diagnosis_banding_{i}'
            if banding_key in predictions:
                banding = predictions[banding_key]
                if isinstance(banding, dict):
                    diagnosis_banding.append({
                        'nama': banding.get('name', banding.get('nama', '')),
                        'icd10': banding.get('code', banding.get('icd10', '')),
                        'confidence': banding.get('confidence', 0.0)
                    })
            elif 'diagnosis_banding' in predictions:
                if isinstance(predictions['diagnosis_banding'], list) and i-1 < len(predictions['diagnosis_banding']):
                    banding = predictions['diagnosis_banding'][i-1]
                    diagnosis_banding.append({
                        'nama': banding.get('name', banding.get('nama', '')),
                        'icd10': banding.get('code', banding.get('icd10', '')),
                        'confidence': banding.get('confidence', 0.0)
                    })
        
        saran_tindakan = predictions.get('saran_tindakan')
        if not isinstance(saran_tindakan, list) or not saran_tindakan:
            saran_tindakan = predictions.get('intervention_recommendations', [])

        intervensi = predictions.get('intervensi')
        if not intervensi:
            intervensi = ', '.join(predictions.get('intervention_recommendations', []))

        # Format output
        output = {
            'diagnosis_utama': {
                'nama': diagnosis_primary.get('name', diagnosis_primary.get('nama', '')),
                'icd10': diagnosis_primary.get('code', diagnosis_primary.get('icd10', '')),
                'confidence_label': diagnosis_primary.get('confidence_label', 'NORMAL')
            },
            'diagnosis_banding': diagnosis_banding[:3],  # Max 3
            'interpretasi': predictions.get('interpretasi_klinis', ''),
            'severity': predictions.get('severity', 'Sedang'),
            'risk_level': predictions.get('risk', {}).get('level', predictions.get('risk', 'Sedang')) if isinstance(predictions.get('risk'), dict) else predictions.get('risk', 'Sedang'),
            'confidence': predictions.get('confidence_score', 0.0),
            'intervensi': intervensi,
            'saran_tindakan': saran_tindakan,
            'rekomendasi_obat': predictions.get('drug_recommendations', []),
            'safety_warning': predictions.get('safety_warning', [])
        }

        if isinstance(predictions.get('modifier'), dict):
            output['modifier'] = predictions.get('modifier')
        
        # Ensure severity and risk_level are uppercase
        severity_map = {
            'Ringan': 'RINGAN',
            'Sedang': 'SEDANG',
            'Berat': 'BERAT',
            'Kritis': 'KRITIS'
        }
        risk_map = {
            'Rendah': 'LOW',
            'Sedang': 'MODERATE',
            'Tinggi': 'HIGH'
        }
        
        output['severity'] = severity_map.get(output['severity'], output['severity'].upper() if isinstance(output['severity'], str) else 'SEDANG')
        output['risk_level'] = risk_map.get(output['risk_level'], output['risk_level'].upper() if isinstance(output['risk_level'], str) else 'MODERATE')
        
        return output

