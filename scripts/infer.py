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
        
        print(f"\n📋 DIAGNOSIS UTAMA:")
        print(f"   Code: {result['diagnosis_primary']['code']}")
        print(f"   Name: {result['diagnosis_primary']['name']}")
        print(f"   Confidence: {result['diagnosis_primary']['confidence']:.1%}")
        
        print(f"\n🔍 DIAGNOSIS BANDING:")
        for i, banding in enumerate(result['diagnosis_banding'], 1):
            print(f"   {i}. {banding['code']}: {banding['name']} ({banding['confidence']:.1%})")
        
        print(f"\n⚠️ TINGKAT KEPARAHAN:")
        print(f"   Level: {result['severity']['level']}")
        print(f"   Confidence: {result['severity']['confidence']:.1%}")
        
        print(f"\n🎯 TINGKAT RISIKO:")
        print(f"   Level: {result['risk']['level']}")
        print(f"   Confidence: {result['risk']['confidence']:.1%}")
        
        print(f"\n📊 CONFIDENCE SCORE: {result['confidence_score']:.1%}")
        
        print(f"\n💊 REKOMENDASI OBAT (Kategori - TANPA DOSIS):")
        for drug in result['drug_recommendations']:
            print(f"   - {drug}")
        
        print(f"\n🏥 INTERVENSI AWAL:")
        for intervention in result['intervention_recommendations']:
            print(f"   - {intervention}")
        
        print(f"\n📝 INTERPRETASI KLINIS:")
        print(f"   {result['interpretasi_klinis']}")
        
        if result.get('safety_warnings'):
            print(f"\n🚨 SAFETY WARNINGS:")
            for warning in result['safety_warnings']:
                print(f"   ⚠️ [{warning['severity']}] {warning['message']}")
        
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

