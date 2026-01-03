"""
Rule engine for medical AI safety and validation
Extended for 25 diseases with specific clinical logic
"""
from typing import Dict, Any, List, Tuple
import yaml

from src.safety.safety_checks import SafetyChecker
from src.utils.helpers import load_yaml_config

class RuleEngine:
    """
    Rule engine for medical AI validation and safety
    Extended with disease-specific clinical logic
    """
    
    def __init__(self):
        """Initialize rule engine"""
        self.safety_checker = SafetyChecker()
        self.icd10_config = load_yaml_config("config/icd10_mapping.yaml")
        self.safety_config = load_yaml_config("config/safety_rules.yaml")
    
    def validate_predictions(self, predictions: Dict[str, Any], patient_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validate and add safety checks to predictions
        
        Args:
            predictions: Model predictions dictionary
            patient_data: Original patient data
            
        Returns:
            Validated predictions with safety warnings
        """
        validated = predictions.copy()
        
        # Check red flags
        red_flags = self.safety_checker.check_red_flags(patient_data)
        validated['safety_warnings'] = red_flags
        
        # Add clinical correlation analysis
        diagnosis_code = validated.get('diagnosis_primary', {}).get('code', '')
        validated['clinical_correlation'] = self._analyze_clinical_correlation(
            diagnosis_code, patient_data
        )
        
        # Classify disease type
        validated['disease_type'] = self._classify_disease_type(diagnosis_code)
        
        # Add disclaimer
        validated['disclaimer'] = self.safety_checker.get_disclaimer()
        
        return validated
    
    def _classify_disease_type(self, icd10_code: str) -> str:
        """
        Classify disease as infectious or non-infectious
        
        Args:
            icd10_code: ICD-10 code
            
        Returns:
            Disease type classification
        """
        # Find disease in config
        for disease in self.icd10_config['icd10_codes']:
            if disease['code'] == icd10_code:
                return disease.get('disease_type', 'unknown')
        
        return 'unknown'
    
    def _analyze_clinical_correlation(self, icd10_code: str, patient_data: Dict[str, Any]) -> str:
        """
        Analyze clinical correlation between symptoms and lab findings
        
        Args:
            icd10_code: ICD-10 code
            patient_data: Patient data
            
        Returns:
            Clinical correlation interpretation
        """
        correlations = []
        
        # DBD Pattern
        if icd10_code in ['A90', 'A91']:
            trombosit = patient_data.get('trombosit', 0)
            hematocrit = patient_data.get('hematocrit', 0)
            leukosit = patient_data.get('leukosit', 0)
            temp = patient_data.get('temperature', 0)
            
            if trombosit < 100000 and hematocrit > 45 and leukosit < 5000 and temp > 38.5:
                correlations.append("Pola klasik DBD: Trombositopenia + Hemokonsentrasi + Leukopenia + Demam tinggi")
        
        # TB Pattern
        elif icd10_code in ['A15.0', 'A15.9', 'A16.0', 'A16.9']:
            afb = patient_data.get('afb_result', '')
            temp = patient_data.get('temperature', 0)
            hb = patient_data.get('hemoglobin', 0)
            
            if afb == 'Positive' and temp > 37.5 and hb < 12:
                correlations.append("TB aktif: BTA positif + Demam lama + Anemia")
        
        # ISPA Pattern
        elif icd10_code in ['J00', 'J06.9', 'J18.9']:
            leukosit = patient_data.get('leukosit', 0)
            temp = patient_data.get('temperature', 0)
            
            if leukosit > 10000 and temp > 37.5:
                correlations.append("ISPA: Leukositosis + Demam")
        
        # Diabetes Pattern
        elif icd10_code in ['E11.9', 'E11.65', 'E11.2']:
            glucose = patient_data.get('glucose', 0)
            urine_glucose = patient_data.get('urine_glucose', '')
            
            if glucose > 180 and urine_glucose == 'Positive':
                correlations.append("Diabetes tidak terkontrol: Hiperglikemia + Glukosuria")
        
        # Hypertension Pattern
        elif icd10_code in ['I10', 'I11']:
            sbp = patient_data.get('systolic_bp', 0)
            dbp = patient_data.get('diastolic_bp', 0)
            leukosit = patient_data.get('leukosit', 0)
            
            if sbp >= 140 and dbp >= 90 and 6000 <= leukosit <= 10000:
                correlations.append("Hipertensi esensial: TD tinggi + Lab normal")
        
        # Sepsis Pattern
        elif icd10_code == 'A41.9':
            sbp = patient_data.get('systolic_bp', 0)
            temp = patient_data.get('temperature', 0)
            leukosit = patient_data.get('leukosit', 0)
            
            if sbp < 90 and temp > 38.5 and (leukosit > 15000 or leukosit < 4000):
                correlations.append("Sepsis: Hipotensi + Demam + Leukosit abnormal")
        
        # COVID-19 Pattern
        elif icd10_code == 'U07.1':
            spo2 = patient_data.get('spo2', 0)
            temp = patient_data.get('temperature', 0)
            
            if spo2 < 94 and temp > 37.5:
                correlations.append("COVID-19 dengan hipoksia: SpO2 rendah + Demam")
        
        # HIV Pattern
        elif icd10_code in ['B20', 'Z21']:
            leukosit = patient_data.get('leukosit', 0)
            hb = patient_data.get('hemoglobin', 0)
            
            if leukosit < 4000 and hb < 12:
                correlations.append("Indikasi HIV/AIDS: Leukopenia + Anemia (konfirmasi serologi wajib)")
        
        # CKD Pattern
        elif icd10_code in ['N18.3', 'N18.4', 'N18.5', 'N18.9']:
            kreatinin = patient_data.get('kreatinin', 0)
            ureum = patient_data.get('ureum', 0)
            hb = patient_data.get('hemoglobin', 0)
            
            if kreatinin > 1.5 and ureum > 40 and hb < 12:
                correlations.append("CKD: Gagal ginjal + Anemia normositik")
        
        # Heart Failure Pattern
        elif icd10_code in ['I50.9', 'I50.1']:
            sbp = patient_data.get('systolic_bp', 0)
            hr = patient_data.get('heart_rate', 0)
            
            if sbp < 100 and hr > 100:
                correlations.append("Gagal jantung: Hipotensi + Takhikardia")
        
        if not correlations:
            return "Korelasi klinis: Gejala dan lab sesuai dengan diagnosis"
        
        return " | ".join(correlations)
    
    def get_drug_recommendations(self, diagnosis_icd10: str, severity: str) -> List[str]:
        """
        Get drug category recommendations based on diagnosis and severity
        (Without doses - as per requirements)
        Extended for all 25 diseases
        
        Args:
            diagnosis_icd10: ICD-10 code
            severity: Severity level
            
        Returns:
            List of recommended drug categories (without doses)
        """
        # Extended drug mapping for all diseases
        drug_mapping = {
            # 5 Penyakit Utama
            'A90': ['Antipyretic', 'Analgesic', 'Fluid Replacement', 'Supportive Care'],
            'A91': ['Antipyretic', 'Fluid Replacement', 'Platelet Transfusion', 'ICU Care'],
            'A15.0': ['OAT (Anti-TB)', 'Pyridoxine', 'Supportive Care'],
            'A15.9': ['OAT (Anti-TB)', 'Pyridoxine', 'Supportive Care'],
            'A16.0': ['OAT (Anti-TB)', 'Pyridoxine', 'Supportive Care'],
            'A16.9': ['OAT (Anti-TB)', 'Pyridoxine', 'Supportive Care'],
            'J00': ['Antipyretic', 'Decongestant', 'Antihistamine'],
            'J06.9': ['Antibiotic', 'Antipyretic', 'Mucolytic'],
            'J18.9': ['Antibiotic', 'Antipyretic', 'Mucolytic', 'Oxygen'],
            'E11.9': ['Biguanide', 'Sulfonylurea', 'DPP-4 Inhibitor'],
            'E11.65': ['Biguanide', 'Insulin', 'DPP-4 Inhibitor'],
            'E11.2': ['Biguanide', 'SGLT-2 Inhibitor', 'ACE Inhibitor'],
            'I10': ['ACE Inhibitor', 'ARB', 'Calcium Channel Blocker', 'Diuretic'],
            'I11': ['ACE Inhibitor', 'Beta Blocker', 'Diuretic'],
            
            # Penyakit Menular
            'B20': ['ARV (Antiretroviral)', 'Supportive Care', 'Prophylaxis'],
            'Z21': ['ARV (Antiretroviral)', 'Prophylaxis'],
            'B16': ['Antiviral', 'Supportive Care', 'Hepatoprotector'],
            'B18.1': ['Antiviral', 'Hepatoprotector'],
            'B18.2': ['Antiviral', 'Hepatoprotector'],
            'A01.0': ['Antibiotic (Chloramphenicol/Ceftriaxone)', 'Antipyretic'],
            'A41.9': ['Broad-spectrum Antibiotic', 'Vasopressor', 'Fluid Resuscitation'],
            'U07.1': ['Antiviral', 'Antipyretic', 'Oxygen', 'Corticosteroid'],
            'N39.0': ['Antibiotic', 'Urinary Antiseptic'],
            'J18.0': ['Antibiotic', 'Antipyretic', 'Mucolytic'],
            'B50': ['Antimalarial', 'Antipyretic'],
            'B51': ['Antimalarial', 'Antipyretic'],
            'B54': ['Antimalarial', 'Antipyretic'],
            
            # Penyakit Tidak Menular
            'N18.3': ['ACE Inhibitor', 'Erythropoietin', 'Phosphate Binder'],
            'N18.4': ['ACE Inhibitor', 'Erythropoietin', 'Phosphate Binder'],
            'N18.5': ['Dialysis', 'Erythropoietin', 'Phosphate Binder'],
            'N18.9': ['ACE Inhibitor', 'Erythropoietin'],
            'I50.9': ['ACE Inhibitor', 'Beta Blocker', 'Diuretic', 'Digoxin'],
            'I50.1': ['ACE Inhibitor', 'Beta Blocker', 'Diuretic'],
            'I63.9': ['Antiplatelet', 'Statin', 'Antihypertensive'],
            'J45.9': ['Bronchodilator', 'Corticosteroid', 'Inhaled Corticosteroid'],
            'J44.9': ['Bronchodilator', 'Corticosteroid', 'Antibiotic'],
            'J44.0': ['Bronchodilator', 'Corticosteroid', 'Antibiotic'],
            'D64.9': ['Iron Supplement', 'Folic Acid', 'B12'],
            'D50.9': ['Iron Supplement', 'Folic Acid'],
            'E78.5': ['Statin', 'Fibrate'],
            'E66.9': ['Lifestyle Modification', 'Orlistat'],
            'K29.70': ['Proton Pump Inhibitor', 'Antacid', 'H2 Blocker'],
            'K30': ['Proton Pump Inhibitor', 'Antacid'],
            'M35.9': ['Corticosteroid', 'Immunosuppressant']
        }
        
        drug_categories = drug_mapping.get(diagnosis_icd10, ['Supportive Care'])
        
        # Adjust based on severity
        if severity == 'Kritis' or severity == 'Berat':
            drug_categories = ['Supportive Care', 'Monitoring'] + drug_categories
        
        return drug_categories
    
    def get_intervention_recommendations(self, severity: str, risk: str, diagnosis_icd10: str = None) -> List[str]:
        """
        Get intervention recommendations based on severity, risk, and diagnosis
        
        Args:
            severity: Severity level
            risk: Risk level
            diagnosis_icd10: ICD-10 code (optional)
            
        Returns:
            List of recommended interventions
        """
        interventions = []
        
        # Base interventions by severity
        if severity == 'Kritis':
            interventions = ['Rawat Inap ICU', 'Konsultasi Spesialis', 'Monitoring Ketat']
        elif severity == 'Berat':
            interventions = ['Rawat Inap', 'Pemeriksaan Lanjutan', 'Konsultasi Spesialis']
        elif severity == 'Sedang':
            interventions = ['Observasi', 'Pemeriksaan Lanjutan']
        else:  # Ringan
            interventions = ['Observasi']
        
        # Disease-specific interventions
        if diagnosis_icd10:
            if diagnosis_icd10 in ['A15.0', 'A15.9', 'A16.0', 'A16.9']:
                interventions.append('Isolasi TB')
                interventions.append('Konsultasi Spesialis Paru')
            
            elif diagnosis_icd10 in ['A90', 'A91']:
                interventions.append('Monitor Trombosit & Hematokrit')
                if severity in ['Berat', 'Kritis']:
                    interventions.append('Persiapan Transfusi')
            
            elif diagnosis_icd10 in ['B20', 'Z21']:
                interventions.append('Konsultasi Spesialis Infeksi')
                interventions.append('Tes Serologi HIV')
            
            elif diagnosis_icd10 == 'U07.1':
                interventions.append('Isolasi COVID-19')
                if severity in ['Berat', 'Kritis']:
                    interventions.append('Oksigenasi')
            
            elif diagnosis_icd10 == 'A41.9':
                interventions.append('ICU Care')
                interventions.append('Kultur Darah')
            
            elif diagnosis_icd10 in ['N18.4', 'N18.5']:
                interventions.append('Konsultasi Nefrologi')
                interventions.append('Evaluasi Dialisis')
            
            elif diagnosis_icd10 == 'I63.9':
                interventions.append('CT Scan Kepala')
                interventions.append('Konsultasi Neurologi')
        
        if risk == 'Tinggi':
            interventions.append('Rujukan')
        
        return interventions
    
    def get_relevant_differential_diagnosis(self, diagnosis_icd10: str) -> List[Tuple[str, str]]:
        """
        Get relevant differential diagnoses based on primary diagnosis
        
        Args:
            diagnosis_icd10: Primary ICD-10 code
            
        Returns:
            List of (diagnosis_name, icd10_code) tuples
        """
        # Disease-specific differential diagnoses
        differentials = {
            'A90': [('Severe dengue', 'A91'), ('Malaria', 'B54'), ('Typhoid fever', 'A01.0')],
            'A91': [('Dengue Hemorrhagic Fever', 'A90'), ('Sepsis', 'A41.9'), ('Malaria', 'B54')],
            'A15.9': [('Pneumonia', 'J18.9'), ('COPD', 'J44.9'), ('Lung cancer', 'J18.9')],
            'J06.9': [('Pneumonia', 'J18.9'), ('Common cold', 'J00'), ('Acute bronchitis', 'J20.9')],
            'E11.9': [('Type 2 DM with hyperglycemia', 'E11.65'), ('Hypertension', 'I10'), ('CKD', 'N18.9')],
            'I10': [('Hypertensive heart disease', 'I11'), ('Diabetes Type 2', 'E11.9'), ('CKD', 'N18.9')],
            'A41.9': [('Typhoid fever', 'A01.0'), ('Severe dengue', 'A91'), ('COVID-19', 'U07.1')],
            'U07.1': [('Pneumonia', 'J18.9'), ('Sepsis', 'A41.9'), ('Acute Upper Respiratory Infection', 'J06.9')],
            'B20': [('Asymptomatic HIV infection', 'Z21'), ('Tuberculosis', 'A15.9'), ('Pneumonia', 'J18.9')],
            'N18.9': [('Diabetes Type 2', 'E11.9'), ('Hypertension', 'I10'), ('Heart failure', 'I50.9')],
            'I50.9': [('Hypertensive heart disease', 'I11'), ('CKD', 'N18.9'), ('COPD', 'J44.9')],
            'I63.9': [('Hypertension', 'I10'), ('Heart failure', 'I50.9'), ('Diabetes Type 2', 'E11.9')]
        }
        
        return differentials.get(diagnosis_icd10, [])
