# Level 5 Clinical Governance - Quick Start

## 🚀 Quick Start

### Basic Usage with Governance

```python
from src.inference.governed_predictor import GovernedPredictor

# Initialize governed predictor
predictor = GovernedPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_governance=True
)

# Predict with governance
result = predictor.predict(patient_data)

# Access governance metadata
print(f"Trace ID: {result['decision_trace_id']}")
print(f"Explainability: {result['explainability_summary']}")
print(f"Regulatory Notice: {result['regulatory_notice']}")
print(f"Risks: {len(result['risk_assessment'])} risks identified")
```

## 📊 Governance Output

```json
{
  "decision_trace_id": "uuid",
  "explainability_summary": "...",
  "confidence_basis": [...],
  "regulatory_notice": "Clinical Decision Support Only",
  "risk_assessment": [...],
  "clinical_control": {
    "decision_support_only": true,
    "autonomous_decision": false,
    "doctor_confirmation_required": true
  }
}
```

## 🔐 Prinsip Level 5

- ✅ **Tidak ada autonomous medical decision**
- ✅ **Safety layer tetap final authority**
- ✅ **Semua output dapat diaudit**
- ✅ **Semua keputusan dapat dijelaskan**

## 📜 Regulatory Alignment

Sistem siap untuk:
- FDA SaMD
- CE MDR
- ISO 13485
- ISO 14971

---

See `LEVEL_5_GOVERNANCE.md` for detailed documentation.

