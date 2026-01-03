"""
Script to generate extended medical dataset with specific patterns for 25 diseases
"""
import pandas as pd
import numpy as np
import random

def generate_dengue_case():
    """Generate DBD case with specific lab patterns: Trombosit ↓, Hematokrit ↑, Leukosit ↓"""
    return {
        'age': random.randint(15, 50),
        'gender': random.choice(['Male', 'Female']),
        'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        'medical_history': None,
        'surgery_history': None,
        'family_history': None,
        'medications': None,
        'allergies': None,
        'lifestyle_activity': 'Normal',
        'lifestyle_diet': 'Regular',
        'lifestyle_sleep': '7-8 hours',
        'smoking_status': 'Non-smoker',
        'alcohol_status': 'None',
        'systolic_bp': random.randint(90, 120),
        'diastolic_bp': random.randint(60, 80),
        'heart_rate': random.randint(80, 110),
        'respiratory_rate': random.randint(18, 24),
        'temperature': random.uniform(38.5, 40.0),  # Demam tinggi
        'spo2': random.randint(92, 98),
        'hemoglobin': random.uniform(12.0, 15.0),
        'hematocrit': random.uniform(45, 55),  # ↑
        'leukosit': random.randint(2000, 4000),  # ↓
        'trombosit': random.randint(50000, 100000),  # ↓
        'glucose': random.randint(80, 120),
        'sgot': random.randint(20, 50),
        'sgpt': random.randint(20, 50),
        'ureum': random.randint(20, 40),
        'kreatinin': random.uniform(0.8, 1.2),
        'urine_color': 'Yellow',
        'urine_specific_gravity': 1.015,
        'urine_protein': 'Negative',
        'urine_glucose': 'Negative',
        'urine_keton': 'Negative',
        'urine_erythrocyte': '0-2',
        'urine_leukocyte': '0-2',
        'sputum_color': None,
        'sputum_consistency': None,
        'afb_result': 'Negative',
        'diagnosis_primary': 'Dengue Hemorrhagic Fever',
        'diagnosis_primary_icd10': 'A90',
        'diagnosis_banding_1': 'Severe dengue',
        'diagnosis_banding_1_icd10': 'A91',
        'diagnosis_banding_2': 'Malaria',
        'diagnosis_banding_2_icd10': 'B54',
        'diagnosis_banding_3': 'Typhoid fever',
        'diagnosis_banding_3_icd10': 'A01.0',
        'severity': random.choice(['Sedang', 'Berat']),
        'risk_level': 'Tinggi'
    }

def generate_tb_case():
    """Generate TB case: Sputum BTA +, BB turun, Demam lama"""
    return {
        'age': random.randint(25, 65),
        'gender': random.choice(['Male', 'Female']),
        'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        'medical_history': None,
        'surgery_history': None,
        'family_history': 'TB',
        'medications': None,
        'allergies': None,
        'lifestyle_activity': 'Low',
        'lifestyle_diet': 'Regular',
        'lifestyle_sleep': '6-7 hours',
        'smoking_status': random.choice(['Non-smoker', 'Former smoker', 'Active smoker']),
        'alcohol_status': 'None',
        'systolic_bp': random.randint(100, 130),
        'diastolic_bp': random.randint(70, 85),
        'heart_rate': random.randint(75, 95),
        'respiratory_rate': random.randint(18, 22),
        'temperature': random.uniform(37.5, 38.5),  # Demam lama
        'spo2': random.randint(90, 97),
        'hemoglobin': random.uniform(10.0, 13.0),  # Anemia
        'hematocrit': random.uniform(30, 40),
        'leukosit': random.randint(6000, 12000),
        'trombosit': random.randint(200000, 350000),
        'glucose': random.randint(80, 120),
        'sgot': random.randint(20, 40),
        'sgpt': random.randint(20, 40),
        'ureum': random.randint(25, 45),
        'kreatinin': random.uniform(0.9, 1.3),
        'urine_color': 'Yellow',
        'urine_specific_gravity': 1.015,
        'urine_protein': 'Negative',
        'urine_glucose': 'Negative',
        'urine_keton': 'Negative',
        'urine_erythrocyte': '0-2',
        'urine_leukocyte': '0-2',
        'sputum_color': 'Green',
        'sputum_consistency': 'Purulent',
        'afb_result': 'Positive',  # BTA +
        'diagnosis_primary': 'Pulmonary Tuberculosis',
        'diagnosis_primary_icd10': 'A15.9',
        'diagnosis_banding_1': 'Pneumonia',
        'diagnosis_banding_1_icd10': 'J18.9',
        'diagnosis_banding_2': 'COPD',
        'diagnosis_banding_2_icd10': 'J44.9',
        'diagnosis_banding_3': 'Lung cancer',
        'diagnosis_banding_3_icd10': 'J18.9',
        'severity': random.choice(['Sedang', 'Berat']),
        'risk_level': 'Tinggi'
    }

def generate_ispa_case():
    """Generate ISPA case: Leukosit ↑, Demam, Batuk pilek"""
    return {
        'age': random.randint(5, 60),
        'gender': random.choice(['Male', 'Female']),
        'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        'medical_history': None,
        'surgery_history': None,
        'family_history': None,
        'medications': None,
        'allergies': None,
        'lifestyle_activity': 'Normal',
        'lifestyle_diet': 'Regular',
        'lifestyle_sleep': '7-8 hours',
        'smoking_status': random.choice(['Non-smoker', 'Active smoker']),
        'alcohol_status': 'None',
        'systolic_bp': random.randint(110, 130),
        'diastolic_bp': random.randint(70, 85),
        'heart_rate': random.randint(80, 100),
        'respiratory_rate': random.randint(18, 24),
        'temperature': random.uniform(37.5, 39.0),  # Demam
        'spo2': random.randint(94, 98),
        'hemoglobin': random.uniform(12.0, 15.0),
        'hematocrit': random.uniform(36, 45),
        'leukosit': random.randint(10000, 18000),  # ↑
        'trombosit': random.randint(200000, 400000),
        'glucose': random.randint(80, 120),
        'sgot': random.randint(20, 40),
        'sgpt': random.randint(20, 40),
        'ureum': random.randint(20, 40),
        'kreatinin': random.uniform(0.8, 1.2),
        'urine_color': 'Yellow',
        'urine_specific_gravity': 1.010,
        'urine_protein': 'Negative',
        'urine_glucose': 'Negative',
        'urine_keton': 'Negative',
        'urine_erythrocyte': '0-2',
        'urine_leukocyte': '0-2',
        'sputum_color': 'Yellow',
        'sputum_consistency': 'Mucoid',
        'afb_result': 'Negative',
        'diagnosis_primary': 'Acute Upper Respiratory Infection',
        'diagnosis_primary_icd10': 'J06.9',
        'diagnosis_banding_1': 'Pneumonia',
        'diagnosis_banding_1_icd10': 'J18.9',
        'diagnosis_banding_2': 'Common cold',
        'diagnosis_banding_2_icd10': 'J00',
        'diagnosis_banding_3': 'Acute bronchitis',
        'diagnosis_banding_3_icd10': 'J20.9',
        'severity': random.choice(['Ringan', 'Sedang']),
        'risk_level': random.choice(['Rendah', 'Sedang'])
    }

def generate_diabetes_case():
    """Generate Diabetes case: GDP ↑, GD2PP ↑"""
    return {
        'age': random.randint(40, 70),
        'gender': random.choice(['Male', 'Female']),
        'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        'medical_history': 'Diabetes Type 2',
        'surgery_history': None,
        'family_history': 'Diabetes',
        'medications': 'Metformin',
        'allergies': None,
        'lifestyle_activity': 'Low',
        'lifestyle_diet': 'Diabetic diet',
        'lifestyle_sleep': '6-8 hours',
        'smoking_status': random.choice(['Non-smoker', 'Former smoker']),
        'alcohol_status': 'None',
        'systolic_bp': random.randint(130, 160),
        'diastolic_bp': random.randint(80, 100),
        'heart_rate': random.randint(75, 90),
        'respiratory_rate': random.randint(16, 20),
        'temperature': random.uniform(36.5, 37.2),
        'spo2': random.randint(95, 99),
        'hemoglobin': random.uniform(12.0, 15.0),
        'hematocrit': random.uniform(36, 45),
        'leukosit': random.randint(6000, 11000),
        'trombosit': random.randint(200000, 350000),
        'glucose': random.randint(180, 300),  # ↑
        'sgot': random.randint(20, 50),
        'sgpt': random.randint(20, 50),
        'ureum': random.randint(30, 50),
        'kreatinin': random.uniform(1.0, 1.5),
        'urine_color': 'Yellow',
        'urine_specific_gravity': 1.020,
        'urine_protein': random.choice(['Negative', 'Trace', 'Positive']),
        'urine_glucose': 'Positive',  # ↑
        'urine_keton': random.choice(['Negative', 'Positive']),
        'urine_erythrocyte': '0-2',
        'urine_leukocyte': '0-3',
        'sputum_color': None,
        'sputum_consistency': None,
        'afb_result': 'Negative',
        'diagnosis_primary': 'Type 2 Diabetes Mellitus',
        'diagnosis_primary_icd10': 'E11.9',
        'diagnosis_banding_1': 'Type 2 DM with hyperglycemia',
        'diagnosis_banding_1_icd10': 'E11.65',
        'diagnosis_banding_2': 'Hypertension',
        'diagnosis_banding_2_icd10': 'I10',
        'diagnosis_banding_3': 'CKD',
        'diagnosis_banding_3_icd10': 'N18.9',
        'severity': random.choice(['Sedang', 'Berat']),
        'risk_level': 'Tinggi'
    }

def generate_hypertension_case():
    """Generate Hypertension case: TD ≥ 140/90, Lab normal"""
    return {
        'age': random.randint(40, 75),
        'gender': random.choice(['Male', 'Female']),
        'blood_type': random.choice(['A+', 'A-', 'B+', 'B-', 'AB+', 'AB-', 'O+', 'O-']),
        'medical_history': 'Hypertension',
        'surgery_history': None,
        'family_history': 'Hypertension',
        'medications': random.choice(['Amlodipine', 'Losartan', 'Enalapril']),
        'allergies': None,
        'lifestyle_activity': 'Low',
        'lifestyle_diet': 'Low salt',
        'lifestyle_sleep': '6-8 hours',
        'smoking_status': random.choice(['Non-smoker', 'Former smoker']),
        'alcohol_status': 'Occasional',
        'systolic_bp': random.randint(140, 180),  # ≥ 140
        'diastolic_bp': random.randint(90, 110),  # ≥ 90
        'heart_rate': random.randint(70, 90),
        'respiratory_rate': random.randint(16, 20),
        'temperature': random.uniform(36.5, 37.0),
        'spo2': random.randint(95, 99),
        'hemoglobin': random.uniform(13.0, 16.0),
        'hematocrit': random.uniform(38, 48),
        'leukosit': random.randint(6000, 10000),  # Normal
        'trombosit': random.randint(200000, 400000),  # Normal
        'glucose': random.randint(80, 120),  # Normal
        'sgot': random.randint(15, 40),  # Normal
        'sgpt': random.randint(15, 40),  # Normal
        'ureum': random.randint(20, 45),  # Normal
        'kreatinin': random.uniform(0.8, 1.2),  # Normal
        'urine_color': 'Yellow',
        'urine_specific_gravity': 1.015,
        'urine_protein': random.choice(['Negative', 'Trace']),
        'urine_glucose': 'Negative',
        'urine_keton': 'Negative',
        'urine_erythrocyte': '0-2',
        'urine_leukocyte': '0-2',
        'sputum_color': None,
        'sputum_consistency': None,
        'afb_result': 'Negative',
        'diagnosis_primary': 'Essential Hypertension',
        'diagnosis_primary_icd10': 'I10',
        'diagnosis_banding_1': 'Hypertensive heart disease',
        'diagnosis_banding_1_icd10': 'I11',
        'diagnosis_banding_2': 'Diabetes Type 2',
        'diagnosis_banding_2_icd10': 'E11.9',
        'diagnosis_banding_3': 'CKD',
        'diagnosis_banding_3_icd10': 'N18.9',
        'severity': random.choice(['Ringan', 'Sedang']),
        'risk_level': random.choice(['Sedang', 'Tinggi'])
    }

# Continue with more disease generators...
# (I'll create a comprehensive dataset file instead)

if __name__ == "__main__":
    print("Generating extended medical dataset...")
    # This script can be extended to generate full dataset
    pass

