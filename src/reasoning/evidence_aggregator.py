"""
Evidence Aggregator
Step 1: Collects and aggregates all clinical evidence
Identifies abnormal values and red flags
"""
from typing import Dict, Any, List, Optional, Tuple
from datetime import datetime

class EvidenceAggregator:
    """
    Aggregates clinical evidence from patient data
    Identifies abnormal values and red flags
    """
    
    def __init__(self):
        """Initialize evidence aggregator"""
        self.red_flags = []
        self.abnormal_values = []
        self.evidence_summary = {}
    
    def aggregate(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Aggregate all clinical evidence
        
        Args:
            patient_data: Patient data dictionary
            
        Returns:
            Aggregated evidence dictionary
        """
        evidence = {
            'demographics': self._extract_demographics(patient_data),
            'symptoms': self._extract_symptoms(patient_data),
            'vital_signs': self._extract_vital_signs(patient_data),
            'lab_results': self._extract_lab_results(patient_data),
            'medical_history': self._extract_medical_history(patient_data),
            'lifestyle': self._extract_lifestyle(patient_data),
            'abnormal_values': [],
            'red_flags': [],
            'aggregated_at': datetime.now().isoformat()
        }
        
        # Identify abnormal values
        evidence['abnormal_values'] = self._identify_abnormal_values(evidence)
        
        # Identify red flags
        evidence['red_flags'] = self._identify_red_flags(evidence)
        
        return evidence
    
    def _extract_demographics(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract demographic data"""
        return {
            'age': patient_data.get('age'),
            'gender': patient_data.get('gender'),
            'blood_type': patient_data.get('blood_type')
        }
    
    def _extract_symptoms(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract symptoms"""
        symptoms = {}
        
        # Common symptoms
        symptom_keys = [
            'fever', 'cough', 'dyspnea', 'chest_pain', 'headache',
            'nausea', 'vomiting', 'diarrhea', 'abdominal_pain',
            'fatigue', 'weakness', 'weight_loss', 'night_sweats'
        ]
        
        for key in symptom_keys:
            if key in patient_data:
                symptoms[key] = patient_data[key]
        
        return symptoms
    
    def _extract_vital_signs(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract vital signs"""
        return {
            'systolic_bp': patient_data.get('systolic_bp'),
            'diastolic_bp': patient_data.get('diastolic_bp'),
            'heart_rate': patient_data.get('heart_rate'),
            'respiratory_rate': patient_data.get('respiratory_rate'),
            'temperature': patient_data.get('temperature'),
            'spo2': patient_data.get('spo2')
        }
    
    def _extract_lab_results(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract lab results"""
        lab_keys = [
            'hemoglobin', 'hematocrit', 'leukosit', 'trombosit',
            'glucose', 'kreatinin', 'ureum', 'sgot', 'sgpt',
            'bilirubin'
        ]
        
        lab_results = {}
        for key in lab_keys:
            if key in patient_data:
                lab_results[key] = patient_data[key]
        
        # Urine results
        if 'urine_protein' in patient_data:
            lab_results['urine_protein'] = patient_data['urine_protein']
        if 'urine_glucose' in patient_data:
            lab_results['urine_glucose'] = patient_data['urine_glucose']
        if 'urine_leukocyte' in patient_data:
            lab_results['urine_leukocyte'] = patient_data['urine_leukocyte']
        
        # Sputum results
        if 'sputum_afb' in patient_data:
            lab_results['sputum_afb'] = patient_data['sputum_afb']
        
        return lab_results
    
    def _extract_medical_history(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract medical history"""
        return {
            'past_diseases': patient_data.get('past_diseases', []),
            'surgeries': patient_data.get('surgeries', []),
            'family_history': patient_data.get('family_history', []),
            'medications': patient_data.get('medications', []),
            'allergies': patient_data.get('allergies', [])
        }
    
    def _extract_lifestyle(self, patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """Extract lifestyle factors"""
        return {
            'smoking': patient_data.get('smoking', 'Tidak merokok'),
            'alcohol': patient_data.get('alcohol', 'Tidak konsumsi'),
            'physical_activity': patient_data.get('physical_activity'),
            'diet': patient_data.get('diet'),
            'sleep': patient_data.get('sleep')
        }
    
    def _identify_abnormal_values(self, evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify abnormal lab values and vital signs"""
        abnormal = []
        
        # Vital signs abnormalities
        vital_signs = evidence.get('vital_signs', {})
        
        # Blood pressure
        systolic = vital_signs.get('systolic_bp')
        diastolic = vital_signs.get('diastolic_bp')
        if systolic and systolic >= 140:
            abnormal.append({
                'type': 'vital_sign',
                'parameter': 'systolic_bp',
                'value': systolic,
                'status': 'HIGH',
                'description': f'Hipertensi: TD sistolik {systolic} mmHg'
            })
        if diastolic and diastolic >= 90:
            abnormal.append({
                'type': 'vital_sign',
                'parameter': 'diastolic_bp',
                'value': diastolic,
                'status': 'HIGH',
                'description': f'Hipertensi: TD diastolik {diastolic} mmHg'
            })
        
        # Temperature (fever)
        temperature = vital_signs.get('temperature')
        if temperature and temperature >= 37.3:
            abnormal.append({
                'type': 'vital_sign',
                'parameter': 'temperature',
                'value': temperature,
                'status': 'HIGH',
                'description': f'Demam: suhu {temperature}°C'
            })
        
        # SpO2
        spo2 = vital_signs.get('spo2')
        if spo2 and spo2 < 95:
            abnormal.append({
                'type': 'vital_sign',
                'parameter': 'spo2',
                'value': spo2,
                'status': 'LOW',
                'description': f'Hipoksia: SpO2 {spo2}%'
            })
        
        # Lab abnormalities
        lab_results = evidence.get('lab_results', {})
        
        # Hemoglobin
        hb = lab_results.get('hemoglobin')
        if hb:
            gender = evidence.get('demographics', {}).get('gender', '').lower()
            if gender in ['male', 'laki-laki', 'm']:
                if hb < 13.5:
                    abnormal.append({
                        'type': 'lab',
                        'parameter': 'hemoglobin',
                        'value': hb,
                        'status': 'LOW',
                        'description': f'Anemia: Hb {hb} g/dL (normal: 13.5-17.5)'
                    })
            else:
                if hb < 12.0:
                    abnormal.append({
                        'type': 'lab',
                        'parameter': 'hemoglobin',
                        'value': hb,
                        'status': 'LOW',
                        'description': f'Anemia: Hb {hb} g/dL (normal: 12.0-15.5)'
                    })
        
        # Leukosit
        leukosit = lab_results.get('leukosit')
        if leukosit:
            if leukosit > 11000:
                abnormal.append({
                    'type': 'lab',
                    'parameter': 'leukosit',
                    'value': leukosit,
                    'status': 'HIGH',
                    'description': f'Leukositosis: {leukosit} /μL (normal: 4000-11000)'
                })
            elif leukosit < 4000:
                abnormal.append({
                    'type': 'lab',
                    'parameter': 'leukosit',
                    'value': leukosit,
                    'status': 'LOW',
                    'description': f'Leukopenia: {leukosit} /μL (normal: 4000-11000)'
                })
        
        # Trombosit
        trombosit = lab_results.get('trombosit')
        if trombosit:
            if trombosit < 150000:
                abnormal.append({
                    'type': 'lab',
                    'parameter': 'trombosit',
                    'value': trombosit,
                    'status': 'LOW',
                    'description': f'Trombositopenia: {trombosit} /μL (normal: 150000-450000)'
                })
        
        # Glucose
        glucose = lab_results.get('glucose')
        if glucose:
            if glucose >= 126:
                abnormal.append({
                    'type': 'lab',
                    'parameter': 'glucose',
                    'value': glucose,
                    'status': 'HIGH',
                    'description': f'Hiperglikemia: {glucose} mg/dL (normal: 70-100 fasting)'
                })
            elif glucose < 70:
                abnormal.append({
                    'type': 'lab',
                    'parameter': 'glucose',
                    'value': glucose,
                    'status': 'LOW',
                    'description': f'Hipoglikemia: {glucose} mg/dL (normal: 70-100 fasting)'
                })
        
        # Creatinine
        kreatinin = lab_results.get('kreatinin')
        if kreatinin:
            if kreatinin > 1.2:
                abnormal.append({
                    'type': 'lab',
                    'parameter': 'kreatinin',
                    'value': kreatinin,
                    'status': 'HIGH',
                    'description': f'Gagal ginjal: Kreatinin {kreatinin} mg/dL (normal: 0.7-1.2)'
                })
        
        return abnormal
    
    def _identify_red_flags(self, evidence: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Identify critical red flags"""
        red_flags = []
        
        vital_signs = evidence.get('vital_signs', {})
        lab_results = evidence.get('lab_results', {})
        
        # Critical red flags
        # Trombosit < 50,000
        trombosit = lab_results.get('trombosit')
        if trombosit and trombosit < 50000:
            red_flags.append({
                'type': 'CRITICAL',
                'parameter': 'trombosit',
                'value': trombosit,
                'description': f'Trombositopenia kritis: {trombosit} /μL (< 50,000)',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # SpO2 < 90%
        spo2 = vital_signs.get('spo2')
        if spo2 and spo2 < 90:
            red_flags.append({
                'type': 'CRITICAL',
                'parameter': 'spo2',
                'value': spo2,
                'description': f'Hipoksia kritis: SpO2 {spo2}% (< 90%)',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # BP >= 180/120
        systolic = vital_signs.get('systolic_bp')
        diastolic = vital_signs.get('diastolic_bp')
        if systolic and diastolic and systolic >= 180 and diastolic >= 120:
            red_flags.append({
                'type': 'CRITICAL',
                'parameter': 'blood_pressure',
                'value': f'{systolic}/{diastolic}',
                'description': f'Krisis hipertensi: TD {systolic}/{diastolic} mmHg',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        # Glucose >= 400
        glucose = lab_results.get('glucose')
        if glucose and glucose >= 400:
            red_flags.append({
                'type': 'CRITICAL',
                'parameter': 'glucose',
                'value': glucose,
                'description': f'Hiperglikemia kritis: {glucose} mg/dL (>= 400)',
                'action': 'SEGERA KE IGD / RUJUKAN EMERGENCY'
            })
        
        return red_flags

