"""
Inference script for Medical AI CDSS
"""
import sys
import os
import json

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.inference.predictor import MedicalPredictor
from src.utils.logger import setup_logger

def create_sample_patient():
    """Create a sample patient data for testing"""
    return {
        'age': 45,
        'gender': 'Male',
        'blood_type': 'A+',
        'medical_history': 'Hypertension',
        'surgery_history': 'Appendectomy',
        'family_history': 'Diabetes',
        'medications': 'Metformin Amlodipine',
        'allergies': 'Penicillin',
        'lifestyle_activity': 'Normal',
        'lifestyle_diet': 'Regular',
        'lifestyle_sleep': '7-8 hours',
        'smoking_status': 'Non-smoker',
        'alcohol_status': 'Occasional',
        'systolic_bp': 140,
        'diastolic_bp': 90,
        'heart_rate': 78,
        'respiratory_rate': 18,
        'temperature': 36.8,
        'spo2': 98,
        'hemoglobin': 14.5,
        'hematocrit': 42,
        'leukosit': 8500,
        'trombosit': 250000,
        'glucose': 120,
        'sgot': 25,
        'sgpt': 30,
        'ureum': 35,
        'kreatinin': 1.2,
        'urine_color': 'Yellow',
        'urine_specific_gravity': 1.015,
        'urine_protein': 'Negative',
        'urine_glucose': 'Negative',
        'urine_keton': 'Negative',
        'urine_erythrocyte': '0-2',
        'urine_leukocyte': '0-2',
        'sputum_color': None,
        'sputum_consistency': None,
        'afb_result': 'Negative'
    }

def main():
    """Main inference function"""
    logger = setup_logger("Inference")
    
    logger.info("=" * 60)
    logger.info("Medical AI CDSS - Inference Pipeline")
    logger.info("=" * 60)
    
    # Configuration
    config_path = "config/model_config.yaml"
    model_path = "models/checkpoints/medical_ai_best.h5"
    
    # Check if model exists
    if not os.path.exists(model_path):
        logger.warning(f"Model not found at {model_path}")
        logger.warning("Please train the model first using: python scripts/train.py")
        return
    
    # Load predictor
    logger.info(f"Loading model from {model_path}...")
    predictor = MedicalPredictor(model_path, config_path)
    
    # Create sample patient data
    patient_data = create_sample_patient()
    
    logger.info("\nPatient Data:")
    logger.info(f"Age: {patient_data['age']}, Gender: {patient_data['gender']}")
    logger.info(f"Medical History: {patient_data['medical_history']}")
    logger.info(f"Vital Signs: BP {patient_data['systolic_bp']}/{patient_data['diastolic_bp']}, "
               f"HR {patient_data['heart_rate']}, Temp {patient_data['temperature']}°C")
    
    # Make prediction
    logger.info("\n" + "=" * 60)
    logger.info("Generating predictions...")
    logger.info("=" * 60)
    
    try:
        result = predictor.predict(patient_data)
        
        # Print results
        print("\n" + "=" * 60)
        print("PREDICTION RESULTS")
        print("=" * 60)
        
        diagnosis_utama = result.get('diagnosis_utama')
        if not diagnosis_utama and isinstance(result.get('diagnosis_primary'), dict):
            dp = result.get('diagnosis_primary', {})
            diagnosis_utama = {
                'icd10': dp.get('code', ''),
                'nama': dp.get('name', ''),
                'confidence_label': dp.get('confidence_label', 'NORMAL')
            }

        print(f"\n📋 DIAGNOSIS UTAMA:")
        if isinstance(diagnosis_utama, dict):
            print(f"   Code: {diagnosis_utama.get('icd10', '')}")
            print(f"   Name: {diagnosis_utama.get('nama', '')}")
            if diagnosis_utama.get('confidence_label'):
                print(f"   Confidence Label: {diagnosis_utama.get('confidence_label')}")
        
        print(f"\n🔍 DIAGNOSIS BANDING:")
        for i, banding in enumerate(result.get('diagnosis_banding', []) or [], 1):
            if isinstance(banding, dict):
                code = banding.get('icd10', banding.get('code', ''))
                name = banding.get('nama', banding.get('name', ''))
                conf = banding.get('confidence', 0.0)
                try:
                    conf_str = f"{float(conf):.1%}"
                except Exception:
                    conf_str = str(conf)
                print(f"   {i}. {code}: {name} ({conf_str})")
        
        print(f"\n⚠️ TINGKAT KEPARAHAN:")
        severity = result.get('severity')
        if isinstance(severity, dict):
            print(f"   Level: {severity.get('level', '')}")
            if 'confidence' in severity:
                try:
                    print(f"   Confidence: {float(severity.get('confidence', 0.0)):.1%}")
                except Exception:
                    pass
        else:
            print(f"   Level: {severity}")
        
        print(f"\n🎯 TINGKAT RISIKO:")
        risk_level = result.get('risk_level')
        if not risk_level and isinstance(result.get('risk'), dict):
            risk_level = result.get('risk', {}).get('level')
        print(f"   Level: {risk_level}")
        
        confidence = result.get('confidence', result.get('confidence_score', 0.0))
        try:
            print(f"\n📊 CONFIDENCE SCORE: {float(confidence):.1%}")
        except Exception:
            print(f"\n📊 CONFIDENCE SCORE: {confidence}")
        
        print(f"\n💊 REKOMENDASI OBAT (Kategori - TANPA DOSIS):")
        rekomendasi_obat = result.get('rekomendasi_obat', result.get('drug_recommendations', []))
        for drug in (rekomendasi_obat or []):
            print(f"   - {drug}")
        
        print(f"\n🏥 INTERVENSI AWAL:")
        intervensi = result.get('intervensi')
        if intervensi:
            print(f"   - {intervensi}")
        else:
            for intervention in (result.get('intervention_recommendations') or []):
                print(f"   - {intervention}")
        
        print(f"\n📝 INTERPRETASI KLINIS:")
        print(f"   {result.get('interpretasi', result.get('interpretasi_klinis', ''))}")
        
        safety_warnings = result.get('safety_warning', result.get('safety_warnings'))
        if safety_warnings:
            print(f"\n🚨 SAFETY WARNINGS:")
            for warning in safety_warnings:
                if isinstance(warning, dict):
                    sev = warning.get('severity', '')
                    msg = warning.get('message', '')
                    print(f"   ⚠️ [{sev}] {msg}")
        
        if result.get('disclaimer'):
            print(f"\n" + "=" * 60)
            print("DISCLAIMER MEDIS:")
            print("=" * 60)
            print(result['disclaimer'])
            print("=" * 60)
        
        # Save to JSON
        output_file = "prediction_result.json"
        with open(output_file, 'w', encoding='utf-8') as f:
            json.dump(result, f, indent=2, ensure_ascii=False, default=str)
        logger.info(f"\nResults saved to {output_file}")
        
    except Exception as e:
        logger.error(f"Error during prediction: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

