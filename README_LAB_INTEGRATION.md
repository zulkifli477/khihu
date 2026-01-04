# Lab Integration Layer - Quick Start

## 🚀 Quick Start

### Basic Usage

```python
from src.inference_modes.lab_triggered_mode import LabTriggeredInferenceMode

# Initialize with model
mode = LabTriggeredInferenceMode("models/checkpoints/medical_ai_best.h5")

# Process lab data (auto-detects protocol)
result = mode.process_lab_data(
    raw_lab_data=your_lab_data,
    patient_demographics={"age": 45, "gender": "Male"}
)

# Check result
if "error" in result:
    print(f"Error: {result['error']}")
else:
    print(f"Diagnosis: {result['diagnosis_utama']['nama']}")
```

## 📋 Supported Protocols

- **HL7**: Auto-detected (starts with "MSH|")
- **ASTM**: Auto-detected (starts with "H|")
- **FHIR**: Auto-detected (JSON with "resourceType": "DiagnosticReport")
- **CSV/JSON**: Auto-detected (CSV or simple JSON)

## 🔐 Safety

- Invalid lab data → Inference **CANCELLED**
- QC status ≠ PASS → Inference **CANCELLED**
- Data completeness < 50% → Inference **CANCELLED**

## 📊 Output

Result includes:
- AI predictions (diagnosis, severity, risk, etc.)
- Lab traceability (sample ID, device, timestamp)
- Safety warnings
- Data quality metrics

---

See `LAB_INTEGRATION.md` for detailed documentation.

