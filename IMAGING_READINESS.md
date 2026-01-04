# Imaging Readiness Layer - Architecture & Implementation

## 📋 Overview

Imaging Readiness Layer memungkinkan Medical AI CDSS menerima dan mengolah data imaging medis (X-ray & CT) sebagai **SUPPORTING EVIDENCE** untuk diagnosis klinis. Layer ini **TIDAK mengubah** komponen yang sudah ada.

## 🎯 Prinsip Dasar

### Imaging sebagai Supporting Evidence

- ✅ Imaging **MENGUATKAN** diagnosis klinis
- ✅ Imaging **BUKAN** penentu tunggal diagnosis
- ✅ Imaging **TIDAK** menghasilkan diagnosis radiologi pasti
- ✅ Imaging **TIDAK** menggantikan radiolog/dokter

### Safety Layer Tetap Otoritas Terakhir

- ✅ Semua hasil imaging **WAJIB** melewati safety layer
- ✅ Safety layer override tetap berlaku
- ✅ Imaging **TIDAK** boleh menaikkan severity tanpa rule safety

## 🏗️ Arsitektur

```
Imaging File (DICOM)
    ↓
Imaging Interface Layer
    ├─ DICOM Loader
    ├─ Metadata Parser
    └─ Study Registry
    ↓
Imaging Preprocessing
    ├─ Normalization
    ├─ Windowing (CT)
    └─ Orientation
    ↓
Imaging Models (Feature Extractors)
    ├─ X-ray Feature Extractor
    └─ CT Feature Extractor
    ↓
Imaging Reasoning
    ├─ Imaging-Clinical Mapper
    └─ Support Scorer
    ↓
Multimodal Integration
    ├─ Clinical Prediction (Base)
    └─ Imaging Support
    ↓
Safety Layer (Final Authority)
    ↓
Final Output
```

## 📂 Komponen

### 1. Imaging Interface Layer (`src/imaging_interface/`)

**DICOMLoader:**
- Loads DICOM files
- Extracts metadata (StudyInstanceUID, Modality, etc.)
- Detects imaging type (XRAY, CT, etc.)
- Checks contrast enhancement

**ImagingMetadataParser:**
- Standardizes metadata
- Parses dates, ages
- Extracts clinical context

**ImagingStudyRegistry:**
- Registers imaging studies
- Maintains traceability
- Tracks inference results

### 2. Imaging Preprocessing (`src/imaging_preprocessing/`)

**ImagingNormalizer:**
- Normalizes orientation
- Resizes to target size (224x224)
- Normalizes intensity [0, 1]

**CTWindowing:**
- Applies window/level for CT
- Presets: lung, mediastinum, bone, brain, abdomen
- Multi-window support

**ImagingAugmentation:**
- Optional augmentation (for training)
- Disabled by default for inference

### 3. Imaging Models (`src/imaging_models/`)

**XRayFeatureExtractor:**
- CNN-based feature extraction
- Input: 224x224 normalized X-ray
- Output: 256-dim feature vector
- **NOT diagnosis**

**CTFeatureExtractor:**
- CNN-based feature extraction
- Handles single slice or volume
- Input: 224x224 normalized CT slice
- Output: 256-dim feature vector
- **NOT diagnosis**

### 4. Imaging Reasoning (`src/imaging_reasoning/`)

**ImagingClinicalMapper:**
- Maps imaging features to findings
- Correlates with symptoms, lab, vital signs
- Maps to disease groups
- Generates imaging notes

**ImagingSupportScorer:**
- Scores imaging support level (LOW/MODERATE/HIGH)
- Checks correlation with clinical diagnosis
- Generates support statements

### 5. Multimodal Integration (`src/inference/`)

**MultimodalPredictor:**
- Extends MedicalPredictor
- Integrates imaging with clinical data
- Combines predictions with imaging support

## 🔄 Data Flow

### Step 1: Load Imaging

```python
from src.imaging_interface.dicom_loader import DICOMLoader

loader = DICOMLoader()
dicom_metadata = loader.load_dicom("path/to/image.dcm")
```

### Step 2: Parse Metadata

```python
from src.imaging_interface.metadata_parser import ImagingMetadataParser

parser = ImagingMetadataParser()
standardized_metadata = parser.parse_metadata(dicom_metadata)
```

### Step 3: Preprocess

```python
from src.imaging_preprocessing.normalization import ImagingNormalizer

normalizer = ImagingNormalizer()
normalized_image = normalizer.normalize(image_array, standardized_metadata)
```

### Step 4: Extract Features

```python
from src.imaging_models.xray_feature_extractor import XRayFeatureExtractor

extractor = XRayFeatureExtractor()
features = extractor.extract_features(normalized_image)
```

### Step 5: Map to Clinical Context

```python
from src.imaging_reasoning.imaging_clinical_mapper import ImagingClinicalMapper

mapper = ImagingClinicalMapper()
findings = mapper.map_features_to_findings(
    features,
    imaging_type="XRAY",
    body_part="CHEST"
)
```

### Step 6: Multimodal Prediction

```python
from src.inference.multimodal_predictor import MultimodalPredictor

predictor = MultimodalPredictor("models/checkpoints/medical_ai_best.h5")

result = predictor.predict_with_imaging(
    patient_data=patient_data,
    imaging_data={
        "file_path": "path/to/image.dcm",
        "image_array": image_array,
        "metadata": standardized_metadata
    }
)
```

## 📤 Output Format

### Imaging Support Section

```json
{
  "diagnosis_utama": {...},
  "diagnosis_banding": [...],
  "interpretasi": "...",
  "imaging_support": {
    "available": true,
    "imaging_findings": [
      {
        "finding": "chest_xray_consolidation",
        "description": "Temuan imaging menunjukkan konsolidasi paru",
        "support_level": "MODERATE",
        "correlated_disease_groups": [
          "Infectious.Respiratory Infections.Lower Respiratory Tract Infections"
        ],
        "note": "Temuan imaging konsisten dengan pneumonia atau TB"
      }
    ],
    "imaging_support_level": "MODERATE",
    "correlated_disease_groups": [...],
    "imaging_notes": "Temuan imaging: ...",
    "support_statement": "Temuan imaging mendukung diagnosis klinis.",
    "study_id": "uuid"
  },
  "safety_warning": [
    {
      "type": "IMAGING_DISCLAIMER",
      "message": "Temuan imaging hanya sebagai supporting evidence. Diagnosis akhir memerlukan interpretasi oleh radiolog dan dokter yang kompeten.",
      "severity": "INFO",
      "always_display": true
    }
  ]
}
```

## 🧠 Imaging-Clinical Correlation

### Correlation Patterns

**Chest X-ray Consolidation:**
- Supports: Pneumonia, TB
- Correlates with: Respiratory symptoms, leukocytosis
- Support Level: MODERATE

**CT Ground Glass Opacity:**
- Supports: COVID-19, Pneumonia
- Correlates with: Hypoxia, fever
- Support Level: MODERATE

**CT Mass:**
- Supports: Neoplasms (with LOW confidence)
- Requires: Histopathology confirmation
- Support Level: LOW

### Support Levels

- **HIGH**: Imaging findings strongly support clinical diagnosis
- **MODERATE**: Imaging findings support clinical diagnosis
- **LOW**: Imaging findings provide limited support

## 🔐 Safety & Validation

### Imaging Data Validation

**Before processing:**
- ✅ Valid DICOM file or image array
- ✅ Metadata available
- ✅ Imaging type identifiable
- ✅ Body part identifiable (if applicable)

**If validation fails:**
- ❌ Imaging processing skipped
- ❌ Clinical prediction continues without imaging
- ❌ Warning added to result

### Safety Rules

1. **Imaging tidak boleh menaikkan severity**
   - Safety layer tetap otoritas terakhir
   - Red flags dari lab/vital tetap berlaku

2. **Imaging tidak boleh menghasilkan diagnosis pasti**
   - Hanya supporting evidence
   - Diagnosis tetap dari clinical data

3. **Imaging disclaimer selalu ditampilkan**
   - "Temuan imaging hanya sebagai supporting evidence"
   - "Diagnosis akhir memerlukan interpretasi oleh radiolog"

## 📊 Imaging Types Supported

### X-ray (Thorax)
- **Modality**: CR, DX, XR
- **Body Part**: Chest/Thorax
- **Features**: Consolidation, pleural effusion, pneumothorax
- **Support**: Respiratory infections, TB

### CT Scan
- **Modality**: CT
- **Body Part**: Chest, Abdomen, Head
- **Features**: Ground glass, consolidation, masses
- **Support**: COVID-19, Pneumonia, Neoplasms (with caution)
- **Windowing**: Lung, mediastinum, bone, brain, abdomen

## ⚙️ Configuration

### Optional Dependencies

For full DICOM support:
```bash
pip install pydicom
```

If pydicom not available:
- Basic metadata extraction
- Limited DICOM parsing
- File-based ingestion still works

## 🔒 Prinsip Mutlak

### Imaging Module

**BOLEH:**
- ✅ Extract features from images
- ✅ Correlate with clinical data
- ✅ Provide supporting evidence
- ✅ Enhance clinical interpretation

**TIDAK BOLEH:**
- ❌ Generate autonomous diagnosis
- ❌ Bypass safety layer
- ❌ Increase severity without safety rules
- ❌ Replace radiologist interpretation

### Modularity

- ✅ Imaging module **BISA dimatikan** tanpa merusak sistem
- ✅ Clinical prediction tetap berjalan tanpa imaging
- ✅ Optional dependency (pydicom)

## 📝 Contoh Penggunaan

### Example 1: X-ray Thorax

```python
from src.inference.multimodal_predictor import MultimodalPredictor

predictor = MultimodalPredictor("models/checkpoints/medical_ai_best.h5")

result = predictor.predict_with_imaging(
    patient_data={
        "age": 45,
        "gender": "Male",
        "cough": True,
        "dyspnea": True,
        "temperature": 38.5,
        "leukosit": 15000
    },
    imaging_data={
        "file_path": "chest_xray.dcm",
        "image_array": xray_image_array
    }
)

print(f"Diagnosis: {result['diagnosis_utama']['nama']}")
print(f"Imaging Support: {result['imaging_support']['imaging_support_level']}")
print(f"Imaging Notes: {result['imaging_support']['imaging_notes']}")
```

### Example 2: CT Chest

```python
result = predictor.predict_with_imaging(
    patient_data=patient_data,
    imaging_data={
        "file_path": "ct_chest.dcm",
        "image_array": ct_image_array,
        "metadata": {
            "modality": "CT",
            "body_part_examined": "CHEST",
            "contrast_enhanced": False
        }
    }
)
```

## ✅ Checklist Integration

- [x] Imaging Interface Layer
- [x] Imaging Preprocessing
- [x] Imaging Feature Extractors
- [x] Imaging-Clinical Correlation
- [x] Multimodal Integration
- [x] Safety Layer Compatibility
- [x] Traceability
- [x] Documentation

---

**Imaging Readiness Layer memungkinkan Medical AI CDSS menjadi multimodal system yang mengintegrasikan imaging, lab, dan clinical data secara aman dan terstruktur.**

