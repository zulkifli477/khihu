# Lab Integration Layer - Architecture & Implementation

## 📋 Overview

Lab Integration Layer memungkinkan Medical AI CDSS menerima data dari mesin laboratorium medis secara **AMAN, TERSTRUKTUR, dan AUDITABLE**. Layer ini **TIDAK mengubah model AI** yang sudah ada.

## 🏗️ Arsitektur

```
Lab Device
    ↓
Lab Interface Layer (Adapter)
    ↓
Lab Normalization Engine
    ↓
Reference Range Engine
    ↓
Lab-Triggered Inference Mode
    ↓
Medical AI Predictor
    ↓
Safety Layer (Final Authority)
    ↓
Final Output (with Lab Traceability)
```

## 📂 Struktur Komponen

### 1. Lab Interface Layer (`src/lab_interface/`)

**Adapter-based architecture** untuk berbagai protokol lab:

- **HL7Adapter**: HL7 v2.x messages
- **ASTMAdapter**: ASTM E1394 messages
- **FHIRAdapter**: FHIR R4 DiagnosticReport
- **CSVJSONAdapter**: Simple CSV/JSON formats
- **LabInterfaceManager**: Manages adapters and auto-detection

**Features:**
- Auto-protocol detection
- Standardized output format
- Validation
- Sample metadata extraction

### 2. Lab Normalization Engine (`src/lab_normalization/`)

**Normalizes lab data:**

- **UnitConverter**: Unit conversion (mg/dL ↔ mmol/L, etc.)
- **AnalyteMapper**: Maps various analyte names to standard names
- **LabDataNormalizer**: Main normalization engine
- **ReferenceRangeEngine**: Age/gender/condition-specific reference ranges

**Features:**
- Unit standardization
- Analyte name standardization
- Missing data handling
- Reference range interpretation

### 3. Lab-Triggered Inference Mode (`src/inference_modes/`)

**Non-interactive, deterministic inference:**

- **LabTriggeredInferenceMode**: Processes lab data and triggers inference
- Safety-first validation
- Lab traceability
- Automatic conversion to patient data format

### 4. Configuration (`config/`)

- **lab_reference_ranges.yaml**: Reference ranges by age, gender, conditions

## 🔄 Data Flow

### Step 1: Lab Device Interface

```python
from src.lab_interface.interface_manager import LabInterfaceManager

manager = LabInterfaceManager()

# Auto-detect protocol or specify
parsed_lab = manager.parse(raw_lab_data, protocol="HL7")
```

**Output:**
```json
{
  "sample_metadata": {
    "sample_id": "LAB123456",
    "timestamp": "2024-01-15T10:30:00",
    "device_id": "DEVICE_001",
    "protocol": "HL7",
    "qc_status": "PASS"
  },
  "results": [
    {
      "analyte": "Hemoglobin",
      "value": "14.5",
      "unit": "g/dL",
      "reference_range": "12.0-16.0",
      "status": "F"
    }
  ]
}
```

### Step 2: Normalization

```python
from src.lab_normalization.normalizer import LabDataNormalizer

normalizer = LabDataNormalizer()
normalized_lab = normalizer.normalize(parsed_lab)
```

**Normalization includes:**
- Unit conversion to standard units
- Analyte name mapping to standard names
- Missing data detection
- Data quality assessment

### Step 3: Reference Range Interpretation

```python
from src.lab_normalization.reference_range_engine import ReferenceRangeEngine

ref_engine = ReferenceRangeEngine()
interpretation = ref_engine.interpret_value(
    value=14.5,
    analyte="hemoglobin",
    age=45,
    gender="Male"
)
```

**Output:**
```json
{
  "value": 14.5,
  "reference_range": [13.5, 17.5],
  "unit": "g/dL",
  "interpretation": "NORMAL",
  "normal": true
}
```

### Step 4: Lab-Triggered Inference

```python
from src.inference_modes.lab_triggered_mode import LabTriggeredInferenceMode

mode = LabTriggeredInferenceMode(model_path="models/checkpoints/medical_ai_best.h5")

result = mode.process_lab_data(
    raw_lab_data=raw_data,
    protocol="HL7",
    patient_demographics={
        "age": 45,
        "gender": "Male"
    }
)
```

## 🔐 Safety & Validation

### Data Validation

**Before inference, lab data MUST:**
- ✅ Have valid sample metadata (sample_id, timestamp, device_id)
- ✅ Have QC status = PASS
- ✅ Have at least one valid result
- ✅ Have data completeness ≥ 50%

**If validation fails:**
- ❌ Inference is **CANCELLED**
- ❌ Error message returned
- ❌ No AI prediction generated

### Traceability

**All lab data is traceable:**
- Sample ID
- Timestamp (collection/processing)
- Device ID
- Protocol used
- Normalization metadata
- Data quality metrics

## 📊 Supported Protocols

### HL7 v2.x
- Format: Text message with segments (MSH, PID, OBR, OBX)
- Auto-detection: Starts with "MSH|"
- Example: `MSH|^~\&|DEVICE|LAB|...`

### ASTM E1394
- Format: Fixed-width records (H, P, O, R, L)
- Auto-detection: Starts with "H|" or "H\\"
- Example: `H|\\^&|||...`

### FHIR R4
- Format: JSON DiagnosticReport resource
- Auto-detection: `resourceType == "DiagnosticReport"`
- Example: `{"resourceType": "DiagnosticReport", ...}`

### CSV/JSON
- Format: Simple CSV or JSON
- Auto-detection: CSV (comma/tab) or JSON structure
- Example: `{"sample_id": "123", "results": [...]}`

## 🧪 Unit Conversion

### Supported Conversions

- **Glucose**: mg/dL ↔ mmol/L
- **Hemoglobin**: g/dL ↔ g/L ↔ mmol/L
- **Creatinine**: mg/dL ↔ μmol/L ↔ mmol/L
- **Urea**: mg/dL ↔ mmol/L
- **SGOT/SGPT**: U/L ↔ IU/L ↔ μkat/L
- **Temperature**: °C ↔ °F
- **Blood Pressure**: mmHg ↔ kPa

### Standard Units

All values normalized to:
- Glucose: mg/dL
- Hemoglobin: g/dL
- Creatinine: mg/dL
- Urea: mg/dL
- SGOT/SGPT: U/L
- Temperature: °C
- Blood Pressure: mmHg

## 📈 Reference Ranges

### Age & Gender Specific

Reference ranges adjusted for:
- **Age**: 0-1 month, 1-6 months, 6-12 years, 12-18 years, 18+ years
- **Gender**: Male/Female (for applicable analytes)
- **Conditions**: Pregnancy, altitude, etc.

### Example

```yaml
hemoglobin:
  age_gender_specific:
    - age_range: [18, 999]
      male: [13.5, 17.5]
      female: [12.0, 15.5]
```

## 🔄 Lab-Triggered Inference Workflow

1. **Receive** raw lab data from device
2. **Parse** using appropriate adapter
3. **Normalize** (units, analytes, missing data)
4. **Validate** (QC status, completeness)
5. **Convert** to patient data format
6. **Trigger** AI inference
7. **Add** lab traceability
8. **Return** complete result

## 📤 Output Format

```json
{
  "diagnosis_utama": {...},
  "diagnosis_banding": [...],
  "severity": "SEDANG",
  "risk_level": "MODERATE",
  "safety_warning": [...],
  "lab_traceability": {
    "sample_metadata": {
      "sample_id": "LAB123456",
      "timestamp": "2024-01-15T10:30:00",
      "device_id": "DEVICE_001",
      "protocol": "HL7",
      "qc_status": "PASS"
    },
    "parsing_metadata": {
      "protocol": "HL7",
      "adapter": "HL7",
      "parsed_at": "2024-01-15T10:31:00"
    },
    "normalization_metadata": {
      "normalized_at": "2024-01-15T10:31:05",
      "normalizer_version": "1.0"
    },
    "data_quality": {
      "completeness": 0.95,
      "total_results": 20,
      "missing_analytes": []
    }
  },
  "lab_results_summary": {
    "total_results": 20,
    "analytes": ["hemoglobin", "hematocrit", "leukosit", ...],
    "normalized": true
  }
}
```

## ⚠️ Error Handling

### Lab Data Parse Error
```json
{
  "error": "LAB_DATA_PARSE_ERROR",
  "message": "Invalid HL7 message format",
  "inference_cancelled": true
}
```

### Lab Data Validation Error
```json
{
  "error": "LAB_DATA_VALIDATION_ERROR",
  "message": "QC status is FAIL, not PASS",
  "inference_cancelled": true
}
```

### Inference Cancelled
- If lab data invalid → inference **CANCELLED**
- If QC status not PASS → inference **CANCELLED**
- If data completeness < 50% → inference **CANCELLED**

## 🔒 Prinsip Mutlak

1. **Safety Layer tetap otoritas terakhir**
   - Safety layer tetap dieksekusi setelah inference
   - Lab data tidak melewati safety checks

2. **Data tidak valid → inference dibatalkan**
   - Tidak ada inference jika data lab tidak valid
   - Error message jelas dan actionable

3. **Semua data harus traceable**
   - Sample ID, timestamp, device ID wajib
   - Metadata parsing dan normalization disimpan
   - Audit trail lengkap

4. **AI Core tidak tahu vendor alat**
   - Adapter layer mengisolasi vendor-specific details
   - AI hanya menerima standardized format

## 📝 Contoh Penggunaan

### Example 1: HL7 Message

```python
from src.inference_modes.lab_triggered_mode import LabTriggeredInferenceMode

mode = LabTriggeredInferenceMode("models/checkpoints/medical_ai_best.h5")

hl7_message = """MSH|^~\&|DEVICE|LAB|HIS|20240115103000||ORU^R01|123|P|2.5
OBR|1||LAB123456|||20240115100000
OBX|1|NM|Hemoglobin^HGB||14.5|g/dL|12.0-16.0|F|||F
OBX|2|NM|Hematocrit^HCT||42|%|36-48|F|||F
OBX|3|NM|WBC^Leukosit||8500|/μL|4000-11000|F|||F"""

result = mode.process_lab_data(
    raw_lab_data=hl7_message,
    patient_demographics={"age": 45, "gender": "Male"}
)
```

### Example 2: JSON Format

```python
json_data = {
    "sample_id": "LAB789",
    "timestamp": "2024-01-15T10:00:00",
    "device_id": "DEVICE_002",
    "results": [
        {"analyte": "Glucose", "value": 180, "unit": "mg/dL"},
        {"analyte": "Creatinine", "value": 1.2, "unit": "mg/dL"}
    ]
}

result = mode.process_lab_data(
    raw_lab_data=json_data,
    protocol="CSV_JSON",
    patient_demographics={"age": 55, "gender": "Female"}
)
```

## ✅ Checklist Integration

Sebelum inference:
- [ ] Lab data parsed successfully
- [ ] Lab data normalized
- [ ] Lab data validated (QC = PASS)
- [ ] Data completeness ≥ 50%
- [ ] Sample metadata complete
- [ ] Results converted to patient data format

Setelah inference:
- [ ] Lab traceability added
- [ ] Safety layer applied
- [ ] Final output formatted correctly

---

**Lab Integration Layer memungkinkan Medical AI CDSS menerima data dari berbagai mesin laboratorium dengan aman dan terstruktur, siap untuk integrasi di masa depan.**

