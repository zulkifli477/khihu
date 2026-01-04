# Clinical Reasoning Engine - Architecture & Implementation

## 📋 Overview

Clinical Reasoning Engine adalah modul terpisah yang memformalkan proses reasoning klinis. Engine ini mengubah data klinis mentah menjadi diagnosis logis berbasis kedokteran menggunakan **rule-based reasoning** (bukan ML).

## 🎯 Prinsip Dasar

### Rule-Based & Transparent

- ✅ **BUKAN ML-based reasoning**
- ✅ **Tidak autonomous** - hanya decision support
- ✅ **Transparan & dapat diaudit**
- ✅ **Clinical decision support only**

### Integration Points

- Output engine **WAJIB** dikirim ke:
  - Safety Layer (final override)
  - Imaging Reasoning Module
  - Governance Layer

## 🏗️ Arsitektur

```
Patient Data
    ↓
Step 1: Evidence Aggregation
    ├─ Collect symptoms, lab, vital signs
    ├─ Identify abnormal values
    └─ Flag red flags
    ↓
Step 2: Pattern Matching
    ├─ Match with disease patterns
    └─ Calculate clinical fit scores
    ↓
Step 3: Differential Diagnosis Generation
    ├─ Generate candidate diagnoses
    └─ Sort by clinical probability
    ↓
Step 4: Diagnostic Prioritization
    ├─ Select primary diagnosis
    └─ Select 3 differential diagnoses
    ↓
Step 5: Confidence Estimation
    ├─ Calculate data completeness
    ├─ Assess evidence quality
    └─ Estimate confidence
    ↓
Final Output
    ├─ Diagnosis utama
    ├─ Diagnosis banding (3)
    ├─ Interpretasi klinis
    ├─ Severity & Risk
    ├─ Confidence
    ├─ Intervensi
    ├─ Saran tindakan
    ├─ Rekomendasi obat
    └─ Safety warnings
```

## 📂 Komponen

### 1. Evidence Aggregator (`evidence_aggregator.py`)

**Step 1: Evidence Aggregation**

- Mengumpulkan semua gejala & hasil lab
- Menandai nilai abnormal
- Mengidentifikasi red flags

**Output:**
```python
{
    'demographics': {...},
    'symptoms': {...},
    'vital_signs': {...},
    'lab_results': {...},
    'medical_history': {...},
    'lifestyle': {...},
    'abnormal_values': [...],
    'red_flags': [...]
}
```

### 2. Pattern Matcher (`pattern_matcher.py`)

**Step 2: Pattern Matching**

- Mencocokkan evidence dengan pola penyakit
- Menghitung kesesuaian klinis (fit score)
- Mempertimbangkan:
  - Gejala (40% weight)
  - Lab patterns (30% weight)
  - Vital signs (20% weight)
  - Risk factors (10% weight)

**Output:**
```python
[
    {
        'icd10_code': 'A90',
        'disease_name': 'Dengue Hemorrhagic Fever',
        'fit_score': 0.85,
        'matched_symptoms': [...],
        'matched_labs': [...],
        'matched_vitals': [...]
    },
    ...
]
```

### 3. Differential Generator (`differential_generator.py`)

**Step 3 & 4: Differential Diagnosis**

- Menyusun kandidat diagnosis
- Mengurutkan berdasarkan probabilitas klinis
- Memilih diagnosis utama (highest fit score)
- Memilih 3 diagnosis banding (different categories preferred)

**Output:**
```python
{
    'diagnosis_utama': {
        'nama': '...',
        'icd10': '...',
        'fit_score': 0.85,
        'matched_evidence': {...}
    },
    'diagnosis_banding': [
        {...}, {...}, {...}
    ]
}
```

### 4. Confidence Estimator (`confidence_estimator.py`)

**Step 5: Confidence Estimation**

- Menghitung data completeness (30% weight)
- Menilai kualitas evidence (40% weight)
- Menghitung pattern match strength (30% weight)
- Menerapkan modifiers

**Output:**
```python
{
    'confidence': 0.75,
    'confidence_percent': 75.0,
    'confidence_label': 'MODERATE',
    'data_completeness': 0.85,
    'missing_data': [...]
}
```

### 5. Clinical Reasoning Engine (`clinical_reasoning_engine.py`)

**Main Engine**

- Mengorchestrasi semua steps
- Menghasilkan interpretasi klinis
- Menentukan severity & risk level
- Menghasilkan intervensi, saran tindakan, rekomendasi obat
- Menghasilkan safety warnings

## 🔄 Proses Reasoning

### Step 1: Evidence Aggregation

```python
from src.reasoning.evidence_aggregator import EvidenceAggregator

aggregator = EvidenceAggregator()
evidence = aggregator.aggregate(patient_data)
```

**Identifies:**
- Abnormal lab values (Hb, leukosit, trombosit, glucose, etc.)
- Abnormal vital signs (BP, temperature, SpO2)
- Red flags (critical conditions)

### Step 2: Pattern Matching

```python
from src.reasoning.pattern_matcher import PatternMatcher

matcher = PatternMatcher()
matched_patterns = matcher.match_patterns(evidence)
```

**Calculates fit scores based on:**
- Symptom matches (40%)
- Lab pattern matches (30%)
- Vital sign matches (20%)
- Risk factor matches (10%)

### Step 3 & 4: Differential Generation

```python
from src.reasoning.differential_generator import DifferentialGenerator

generator = DifferentialGenerator()
differentials = generator.generate_differentials(matched_patterns, evidence)
```

**Selects:**
- Primary diagnosis (highest fit score)
- 3 differential diagnoses (different categories preferred)

### Step 5: Confidence Estimation

```python
from src.reasoning.confidence_estimator import ConfidenceEstimator

estimator = ConfidenceEstimator()
confidence = estimator.estimate_confidence(evidence, primary_diagnosis, matched_patterns)
```

**Factors:**
- Data completeness (30%)
- Evidence quality (40%)
- Match strength (30%)

## 📤 Output Format

```json
{
  "diagnosis_utama": {
    "nama": "Dengue Hemorrhagic Fever",
    "icd10": "A90",
    "category": "Infectious"
  },
  "diagnosis_banding": [
    {
      "nama": "Pneumonia",
      "icd10": "J18.9",
      "category": "Infectious"
    },
    ...
  ],
  "interpretasi": "Berdasarkan analisis data klinis...",
  "severity": "BERAT",
  "risk_level": "HIGH",
  "confidence": 0.75,
  "confidence_percent": 75.0,
  "confidence_label": "MODERATE",
  "intervensi": "Rujukan ke dokter spesialis | Monitoring ketat",
  "saran_tindakan": [
    {
      "type": "Pemeriksaan Lanjutan",
      "priority": "HIGH",
      "description": "..."
    }
  ],
  "rekomendasi_obat": [
    {
      "kategori": "Antipyretic",
      "catatan": "Konsultasi dokter untuk dosis dan resep yang tepat"
    }
  ],
  "safety_warning": [
    {
      "type": "DISCLAIMER",
      "message": "AI ini hanya alat bantu klinis, bukan pengganti dokter.",
      "severity": "INFO",
      "always_display": true
    }
  ],
  "reasoning_metadata": {
    "processed_at": "2024-01-15T10:30:00",
    "evidence_summary": {...},
    "pattern_matching": {...}
  }
}
```

## 🧠 Clinical Context Enrichment

Engine mempertimbangkan faktor sebagai **modifier** diagnosis & severity:

### Lifestyle Factors

- **Merokok**: tidak / pasif / aktif / pecandu
  - Modifier: Meningkatkan risiko penyakit pernapasan, kardiovaskular
- **Alkohol**: tidak / pasif / aktif / pecandu
  - Modifier: Meningkatkan risiko penyakit hati, metabolik

### Demographics

- **Golongan darah**: Tidak menentukan diagnosis, digunakan untuk konteks
- **Jenis kelamin**: Mempengaruhi reference ranges (Hb, dll)
- **Usia**: Mempengaruhi reference ranges dan risk factors

**Prinsip:**
- Faktor ini **TIDAK menentukan** diagnosis sendiri
- Digunakan untuk **memperkuat atau menurunkan** probabilitas

## 📊 Interpretasi Klinis

AI menghasilkan interpretasi dalam bahasa medis sederhana:

- Menjelaskan hubungan:
  - Gejala
  - Hasil lab
  - Faktor risiko
- **Tidak menggunakan** istilah absolut
- **Tidak menyimpulkan** pasti

**Contoh:**
```
"Berdasarkan analisis data klinis, temuan utama mengarah pada kemungkinan 
Dengue Hemorrhagic Fever. Gejala yang ditemukan (demam, trombositopenia) 
konsisten dengan kondisi ini. Hasil laboratorium menunjukkan trombosit 
rendah yang mendukung kemungkinan diagnosis. Interpretasi ini bersifat 
sementara dan memerlukan konfirmasi oleh dokter yang kompeten."
```

## 🩺 Saran Tindakan Lanjutan

Berdasarkan diagnosis, AI memberikan:

- **Pemeriksaan lanjutan** yang relevan
- **Monitoring** yang disarankan
- **Rujukan** jika diperlukan

**Format:**
```json
{
  "type": "Pemeriksaan Lanjutan",
  "priority": "HIGH",
  "description": "Pemeriksaan penunjang tambahan diperlukan untuk konfirmasi diagnosis"
}
```

## 💊 Saran Obat & Terapi

**AI BOLEH:**
- Menyebutkan **golongan obat**
- Menyebutkan **jenis terapi non-farmakologis**

**AI DILARANG:**
- Memberikan **dosis**
- Memberikan **resep**
- Memberikan **instruksi pengobatan mandiri**

**Format:**
```json
{
  "kategori": "Antipyretic",
  "catatan": "Konsultasi dokter untuk dosis dan resep yang tepat"
}
```

## 📊 Confidence & Severity

### Confidence

- **0-100%** berdasarkan:
  - Data completeness
  - Evidence quality
  - Pattern match strength

**Labels:**
- **HIGH**: ≥ 80%
- **MODERATE**: 60-79%
- **LOW**: 40-59%
- **VERY_LOW**: < 40%

### Severity

- **RINGAN**: Minimal abnormal values, no red flags
- **SEDANG**: Some abnormal values, moderate symptoms
- **BERAT**: Multiple abnormal values, severe symptoms
- **KRITIS**: Red flags present, critical condition

**Note:** Severity dapat dioverride oleh Safety Layer

## 🚨 Safety Warnings

Output **WAJIB** selalu menyertakan:

- **Disclaimer medis**
- **Batasan kemampuan AI**
- **Anjuran konsultasi dokter**
- **Red flag warnings** (jika ada)

## 🔗 Integrasi

### Dengan Safety Layer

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

### Dengan Imaging Module

```python
# Include imaging findings in reasoning
reasoning_result = reasoning_engine.reason(
    patient_data,
    imaging_findings=imaging_findings
)
```

## ✅ Checklist

- [x] Evidence Aggregation
- [x] Pattern Matching
- [x] Differential Diagnosis Generation
- [x] Diagnostic Prioritization
- [x] Confidence Estimation
- [x] Clinical Interpretation
- [x] Severity & Risk Determination
- [x] Intervention Recommendations
- [x] Action Suggestions
- [x] Medication Recommendations (category only)
- [x] Safety Warnings
- [x] Integration with Safety Layer

---

**Clinical Reasoning Engine memformalkan proses reasoning klinis menjadi engine terpisah yang transparan, dapat diaudit, dan terintegrasi dengan semua komponen sistem.**

