# Clinical Reasoning Engine Integration

## 📋 Overview

ClinicalReasoningEngine telah diintegrasikan ke MedicalPredictor untuk memberikan analisis klinis yang lebih komprehensif dan berbasis rule-based reasoning.

## 🔄 Integration Flow

```
Patient Data
    ↓
ClinicalReasoningEngine.reason() [Optional]
    ├─ Evidence Aggregation
    ├─ Pattern Matching
    ├─ Differential Generation
    ├─ Confidence Estimation
    └─ Clinical Interpretation
    ↓
Model Inference (TensorFlow)
    ├─ Preprocessing
    ├─ Transformer Model
    └─ Decode Predictions
    ↓
Integration Layer
    ├─ Combine Reasoning + Model Results
    ├─ Use Reasoning for Clinical Insights
    └─ Use Model for ICD-10 Mapping
    ↓
Rule Engine Validation
    ↓
Safety Layer (Final Authority)
    ↓
Final Output
```

## ⚙️ Configuration

### Enable/Disable Reasoning

```python
from src.inference.predictor import MedicalPredictor

# With ClinicalReasoningEngine (default)
predictor = MedicalPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_reasoning=True  # Default: True
)

# Without ClinicalReasoningEngine (fallback to rule-based only)
predictor = MedicalPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_reasoning=False
)
```

## 🔗 How Integration Works

### Step 1: Clinical Reasoning (if enabled)

```python
if enable_reasoning:
    reasoning_result = reasoning_engine.reason(patient_data)
    # reasoning_result contains:
    # - diagnosis_utama (nama, icd10, confidence)
    # - diagnosis_banding (3 differentials)
    # - interpretasi (clinical interpretation)
    # - severity, risk_level
    # - confidence_percent
    # - reasoning_metadata
```

### Step 2: Model Inference

```python
# Standard model inference
decoded = self.decode_predictions(predictions_dict)
# decoded contains:
# - diagnosis_primary (code, name, confidence)
# - diagnosis_banding (3 differentials)
# - severity, risk
# - confidence_score
```

### Step 3: Integration

```python
# Combine reasoning + model results
if reasoning_result:
    # Use reasoning for:
    # - ICD-10 code validation
    # - Clinical interpretation enhancement
    # - Confidence calibration
    # - Severity/risk validation
    
    # Use model for:
    # - Primary ICD-10 mapping
    # - Model-based confidence
```

### Step 4: Safety & Validation

```python
# Rule engine validation
validated_result = self.rule_engine.validate_predictions(result, patient_data)

# Safety layer (FINAL AUTHORITY)
final_result = self.safety_layer.apply_safety_layer(validated_result, patient_data)
```

## 📤 Output Format

### With Reasoning Enabled

```json
{
  "diagnosis_primary": {
    "code": "A90",
    "name": "Dengue Hemorrhagic Fever",
    "confidence": 0.85
  },
  "diagnosis_banding": [...],
  "severity": {
    "level": "SEDANG",
    "confidence": 0.80
  },
  "risk": {
    "level": "MODERATE",
    "confidence": 0.75
  },
  "confidence_score": 0.80,
  "interpretasi_klinis": "... (Interpretasi ini telah diperkaya dengan Clinical Reasoning Engine...)",
  "reasoning_metadata": {
    "reasoning_enabled": true,
    "reasoning_confidence": 85.0,
    "reasoning_severity": "SEDANG",
    "reasoning_risk": "MODERATE",
    "evidence_summary": {
      "data_completeness": 0.90,
      "abnormal_values_count": 5,
      "red_flags_count": 0
    }
  },
  "drug_recommendations": [...],
  "intervention_recommendations": [...],
  "safety_warning": [...]
}
```

### Without Reasoning (Fallback)

```json
{
  "diagnosis_primary": {...},
  "diagnosis_banding": [...],
  "severity": {...},
  "risk": {...},
  "confidence_score": 0.75,
  "interpretasi_klinis": "...",
  "reasoning_metadata": {
    "reasoning_enabled": false
  },
  "drug_recommendations": [...],
  "intervention_recommendations": [...],
  "safety_warning": [...]
}
```

## ✅ Benefits

### 1. Enhanced Clinical Analysis

- **Rule-based reasoning** untuk analisis klinis yang transparan
- **Evidence aggregation** untuk identifikasi abnormal values dan red flags
- **Pattern matching** untuk kesesuaian klinis
- **Differential diagnosis** yang lebih akurat

### 2. Confidence Calibration

- Reasoning engine memberikan confidence berdasarkan:
  - Data completeness
  - Evidence quality
  - Pattern match strength
- Model confidence dikalibrasi dengan reasoning confidence

### 3. Clinical Interpretation

- Interpretasi klinis yang lebih komprehensif
- Korelasi gejala + lab + vital signs
- Context enrichment (lifestyle, demographics)

### 4. Backward Compatibility

- **enable_reasoning=False**: Fallback ke mode sebelumnya (rule-based validation only)
- Tidak mengubah output format
- Safety layer tetap final authority

## 🔐 Safety & Validation

### Safety Layer (Final Authority)

- Safety layer **TETAP** otoritas terakhir
- Reasoning result **TIDAK** melewati safety checks
- Red flags dari reasoning **TETAP** dievaluasi oleh safety layer
- Safety overrides **TETAP** berlaku

### Error Handling

```python
try:
    reasoning_result = self.reasoning_engine.reason(patient_data)
except Exception as e:
    # Fallback to model-only inference
    self.logger.warning(f"ClinicalReasoningEngine failed: {e}")
    reasoning_result = None
```

Jika ClinicalReasoningEngine gagal, sistem akan:
- Log warning
- Continue dengan model inference only
- Tidak mengganggu proses inference

## 📊 Comparison

### Before Integration

```
Patient Data → Model Inference → Rule Engine → Safety Layer → Output
```

### After Integration

```
Patient Data → Clinical Reasoning → Model Inference → Integration → Rule Engine → Safety Layer → Output
```

## 🚀 Usage Examples

### Basic Usage

```python
from src.inference.predictor import MedicalPredictor

predictor = MedicalPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_reasoning=True
)

result = predictor.predict(patient_data)

# Check if reasoning was used
if result.get('reasoning_metadata', {}).get('reasoning_enabled'):
    print(f"Reasoning confidence: {result['reasoning_metadata']['reasoning_confidence']}%")
    print(f"Evidence completeness: {result['reasoning_metadata']['evidence_summary']['data_completeness']:.1%}")
```

### With Imaging (MultimodalPredictor)

```python
from src.inference.multimodal_predictor import MultimodalPredictor

predictor = MultimodalPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_imaging=True,
    enable_reasoning=True  # Inherited from MedicalPredictor
)

result = predictor.predict_with_imaging(
    patient_data=patient_data,
    imaging_data=imaging_data
)
```

### With Governance (GovernedPredictor)

```python
from src.inference.governed_predictor import GovernedPredictor

predictor = GovernedPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_governance=True,
    enable_reasoning=True  # Inherited from MedicalPredictor
)

result = predictor.predict(patient_data)
```

## ⚠️ Notes

1. **Optional Integration**: Reasoning dapat diaktifkan/nonaktifkan
2. **Backward Compatible**: Tidak mengubah output format yang sudah ada
3. **Safety First**: Safety layer tetap final authority
4. **Error Resilient**: Jika reasoning gagal, fallback ke model-only
5. **Performance**: Reasoning menambah waktu processing, tetapi memberikan analisis yang lebih komprehensif

## 🔄 Migration Guide

### Existing Code

```python
# Old code (still works)
predictor = MedicalPredictor(model_path="...")
result = predictor.predict(patient_data)
```

### New Code (with reasoning)

```python
# New code (with reasoning enabled)
predictor = MedicalPredictor(
    model_path="...",
    enable_reasoning=True  # Default: True
)
result = predictor.predict(patient_data)
```

**No breaking changes** - existing code tetap berfungsi.

---

**ClinicalReasoningEngine integration memberikan analisis klinis yang lebih komprehensif sambil tetap mempertahankan backward compatibility dan safety layer sebagai final authority.**

