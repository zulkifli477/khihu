# Clinical Reasoning Engine - Quick Start

## 🚀 Quick Start

### Basic Usage

```python
from src.reasoning.clinical_reasoning_engine import ClinicalReasoningEngine

# Initialize engine
engine = ClinicalReasoningEngine()

# Perform reasoning
result = engine.reason(patient_data)

# Access results
print(f"Diagnosis: {result['diagnosis_utama']['nama']}")
print(f"Confidence: {result['confidence_percent']}%")
print(f"Severity: {result['severity']}")
print(f"Interpretation: {result['interpretasi']}")
```

### With Imaging Findings

```python
result = engine.reason(
    patient_data=patient_data,
    imaging_findings=imaging_findings
)
```

### Integration with Safety Layer

```python
from src.reasoning.clinical_reasoning_engine import ClinicalReasoningEngine
from src.safety.medical_safety_layer import MedicalSafetyLayer

reasoning_engine = ClinicalReasoningEngine()
safety_layer = MedicalSafetyLayer()

# Generate reasoning
reasoning_result = reasoning_engine.reason(patient_data)

# Apply safety layer (final override)
final_result = safety_layer.apply_safety_layer(
    patient_data,
    reasoning_result
)
```

## 📊 Output Structure

```json
{
  "diagnosis_utama": {
    "nama": "...",
    "icd10": "...",
    "category": "..."
  },
  "diagnosis_banding": [...],
  "interpretasi": "...",
  "severity": "RINGAN | SEDANG | BERAT | KRITIS",
  "risk_level": "LOW | MODERATE | HIGH",
  "confidence": 0.75,
  "confidence_percent": 75.0,
  "confidence_label": "MODERATE",
  "intervensi": "...",
  "saran_tindakan": [...],
  "rekomendasi_obat": [...],
  "safety_warning": [...]
}
```

## 🔐 Prinsip

- **Rule-based** (bukan ML)
- **Transparan & dapat diaudit**
- **Clinical decision support only**
- **Safety layer memiliki final override**

---

See `CLINICAL_REASONING_ENGINE.md` for detailed documentation.

