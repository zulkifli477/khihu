# Lab Integration Architecture - Design Document

## 🎯 Tujuan

Lab Integration Layer memungkinkan Medical AI CDSS menerima data dari mesin laboratorium medis secara:
- **AMAN**: Validasi ketat sebelum inference
- **TERSTRUKTUR**: Format standar yang konsisten
- **AUDITABLE**: Traceability lengkap untuk semua data

## 🏗️ Arsitektur Layer

```
┌─────────────────────────────────────┐
│     Lab Device (External)          │
│  (HL7, ASTM, FHIR, CSV/JSON)       │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Lab Interface Layer               │
│   - Protocol Adapters               │
│   - Auto-detection                  │
│   - Standardization                 │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Lab Normalization Engine           │
│   - Unit Conversion                 │
│   - Analyte Mapping                 │
│   - Missing Data Handling           │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Reference Range Engine             │
│   - Age/Gender Specific              │
│   - Condition Adjustments            │
│   - Interpretation                  │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Lab-Triggered Inference Mode       │
│   - Validation                       │
│   - Data Conversion                  │
│   - Inference Trigger                │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Medical AI Predictor               │
│   (Existing - No Changes)            │
└──────────────┬──────────────────────┘
               │
               ▼
┌─────────────────────────────────────┐
│   Safety Layer                       │
│   (Final Authority)                  │
└──────────────┬──────────────────────┘
               │
               ▼
         Final Output
```

## 📊 Data Contract

### Standardized Lab Data Format

```json
{
  "sample_metadata": {
    "sample_id": "string (required)",
    "timestamp": "ISO 8601 (required)",
    "device_id": "string (required)",
    "protocol": "string (required)",
    "qc_status": "PASS | FAIL | WARNING (required)"
  },
  "results": [
    {
      "analyte": "string (standardized, required)",
      "value": "number (required)",
      "unit": "string (standardized, required)",
      "reference_range": "string (optional)",
      "status": "string (optional)",
      "raw_value": "string (original value)"
    }
  ],
  "parsing_metadata": {
    "protocol": "string",
    "adapter": "string",
    "parsed_at": "ISO 8601"
  },
  "normalization_metadata": {
    "normalized_at": "ISO 8601",
    "normalizer_version": "string"
  },
  "data_quality": {
    "completeness": "float (0-1)",
    "total_results": "integer",
    "missing_analytes": ["string"]
  }
}
```

## 🔌 Protocol Adapters

### HL7 Adapter

**Input Format:**
```
MSH|^~\&|DEVICE|LAB|HIS|20240115103000||ORU^R01|123|P|2.5
OBR|1||LAB123456|||20240115100000
OBX|1|NM|Hemoglobin^HGB||14.5|g/dL|12.0-16.0|F|||F
```

**Features:**
- Parses MSH, PID, OBR, OBX segments
- Extracts sample ID, timestamp, device ID
- Handles multiple results

### ASTM Adapter

**Input Format:**
```
H|\^&|||...
P|1||PATIENT_ID||...
O|1|LAB123456|||20240115100000
R|1|^^^Hemoglobin|14.5|g/dL|12.0-16.0|F
L|1|N
```

**Features:**
- Parses H, P, O, R, L records
- Fixed-width format handling
- Sequence tracking

### FHIR Adapter

**Input Format:**
```json
{
  "resourceType": "DiagnosticReport",
  "id": "LAB123456",
  "effectiveDateTime": "2024-01-15T10:00:00Z",
  "performer": [{"display": "DEVICE_001"}],
  "contained": [
    {
      "resourceType": "Observation",
      "code": {"coding": [{"display": "Hemoglobin"}]},
      "valueQuantity": {"value": 14.5, "unit": "g/dL"}
    }
  ]
}
```

**Features:**
- FHIR R4 DiagnosticReport parsing
- Contained Observation resources
- Reference range extraction

### CSV/JSON Adapter

**Input Format (JSON):**
```json
{
  "sample_id": "LAB123",
  "timestamp": "2024-01-15T10:00:00",
  "device_id": "DEVICE_002",
  "results": [
    {"analyte": "Glucose", "value": 120, "unit": "mg/dL"}
  ]
}
```

**Features:**
- Flexible JSON structure
- CSV parsing
- Auto-detection

## 🔄 Normalization Process

### Step 1: Unit Conversion

**Example:**
- Input: `{"value": 5.5, "unit": "mmol/L", "analyte": "glucose"}`
- Output: `{"value": 99.0, "unit": "mg/dL", "analyte": "glucose"}`

### Step 2: Analyte Mapping

**Example:**
- Input: `{"analyte": "HGB", "value": 14.5}`
- Output: `{"analyte": "hemoglobin", "value": 14.5}`

### Step 3: Missing Data Detection

**Example:**
```json
{
  "data_quality": {
    "completeness": 0.75,
    "missing_analytes": ["sgot", "sgpt"]
  }
}
```

## 📈 Reference Range Engine

### Age & Gender Specific

**Example: Hemoglobin**
- Adult Male (18+): 13.5-17.5 g/dL
- Adult Female (18+): 12.0-15.5 g/dL
- Child (6-12 years): 11.5-15.5 g/dL

### Condition Adjustments

**Example: Pregnancy**
- Hemoglobin: -1.0 g/dL adjustment
- Hematocrit: -3.0% adjustment

## 🔐 Validation Rules

### Pre-Inference Validation

**MUST PASS:**
1. ✅ Sample metadata complete (sample_id, timestamp, device_id)
2. ✅ QC status = PASS
3. ✅ At least one valid result
4. ✅ Data completeness ≥ 50%
5. ✅ All required analytes present (if specified)

**If ANY rule fails:**
- ❌ Inference **CANCELLED**
- ❌ Error message returned
- ❌ No AI prediction

## 📝 Traceability

### Sample Metadata
- `sample_id`: Unique sample identifier
- `timestamp`: Collection/processing time
- `device_id`: Lab device identifier
- `protocol`: Protocol used (HL7, ASTM, etc.)
- `qc_status`: Quality control status

### Processing Metadata
- `parsing_metadata`: When and how data was parsed
- `normalization_metadata`: When and how data was normalized
- `data_quality`: Completeness and quality metrics

### Audit Trail
All lab data includes:
- Original raw data reference
- Processing timestamps
- Adapter used
- Normalization steps
- Validation results

## 🚀 Usage Example

```python
from src.inference_modes.lab_triggered_mode import LabTriggeredInferenceMode

# Initialize
mode = LabTriggeredInferenceMode("models/checkpoints/medical_ai_best.h5")

# Process lab data
result = mode.process_lab_data(
    raw_lab_data=hl7_message,
    protocol="HL7",  # Optional, auto-detects
    patient_demographics={
        "age": 45,
        "gender": "Male"
    }
)

# Check for errors
if "error" in result:
    print(f"Error: {result['error']}")
    print(f"Message: {result['message']}")
    print("Inference cancelled")
else:
    # Success - use result
    print(f"Diagnosis: {result['diagnosis_utama']['nama']}")
    print(f"Lab Sample ID: {result['lab_traceability']['sample_metadata']['sample_id']}")
```

## ✅ Integration Checklist

- [x] Lab Interface Layer dengan 4 adapters
- [x] Lab Normalization Engine
- [x] Reference Range Engine
- [x] Lab-Triggered Inference Mode
- [x] Sample Metadata & Traceability
- [x] Validation & Error Handling
- [x] Documentation

---

**Lab Integration Layer siap untuk integrasi dengan mesin laboratorium medis di masa depan.**

