"""
Tests for safety rules
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.safety.safety_checks import SafetyChecker

def test_safety_checker():
    """Test safety checker"""
    checker = SafetyChecker()
    
    # Test red flag detection
    patient_data = {
        'systolic_bp': 85,  # Low BP
        'heart_rate': 45,   # Bradycardia
        'spo2': 90,         # Low SpO2
        'temperature': 39.0  # High temperature
    }
    
    warnings = checker.check_red_flags(patient_data)
    
    assert len(warnings) > 0, "Should detect red flags"
    print(f"Detected {len(warnings)} red flags")
    
    for warning in warnings:
        print(f"- {warning['message']} ({warning['severity']})")
    
    print("Safety checker test passed!")

if __name__ == "__main__":
    test_safety_checker()

