# Level 5 Clinical Governance - Architecture & Implementation

## 📋 Overview

Level 5 Clinical Governance Layer memungkinkan Medical AI CDSS menjadi **Regulatory-Ready Clinical Decision Support System** yang memenuhi standar global untuk Medical AI governance.

## 🎯 Tujuan

Menjadikan sistem sebagai:
- **"REGULATORY-READY CLINICAL DECISION SUPPORT SYSTEM"**
- Siap disejajarkan dengan FDA SaMD, CE MDR, ISO 13485, ISO 14971
- **BELUM sertifikasi**, hanya **STRUKTUR SIAP**

## 🏛️ Governance Layer Components

### 1. Decision Traceability Engine (`decision_trace.py`)

**Fungsi:**
- Mencatat semua input klinis
- Mencatat lab data
- Mencatat imaging support
- Mencatat rules yang aktif
- Mencatat safety overrides
- Setiap output **HARUS bisa ditelusuri**

**Output:**
```json
{
  "trace_id": "uuid",
  "created_at": "ISO timestamp",
  "input_data": {...},
  "processing_steps": [...],
  "active_rules": [...],
  "safety_overrides": [...],
  "output": {...},
  "status": "COMPLETED"
}
```

### 2. Explainability Layer (`explainability.py`)

**Fungsi:**
- Menjelaskan alasan diagnosis utama
- Menjelaskan alasan diagnosis banding
- Mengidentifikasi faktor pendukung
- Mengidentifikasi faktor penolak
- **TANPA reasoning internal model** (rule-based only)

**Output:**
```json
{
  "primary_diagnosis_explanation": {
    "reason": "...",
    "explanation": "...",
    "fit_score": 0.85,
    "matched_evidence_count": 5
  },
  "differential_explanations": [...],
  "supporting_factors": [...],
  "contradicting_factors": [...],
  "confidence_basis": [...]
}
```

### 3. Confidence Calibration Engine (`confidence_calibrator.py`)

**Fungsi:**
- Confidence **TIDAK statis**
- Dipengaruhi oleh:
  - Kelengkapan data
  - Konflik data
  - Hasil imaging
  - Rule safety

**Calibration Factors:**
- Data completeness: -0.2 (if <50%), -0.1 (if <70%)
- Data conflicts: -0.15
- Imaging support: +0.1 (HIGH), +0.05 (MODERATE)
- Safety overrides: -0.1
- Red flags: -0.15
- Similar differentials: -0.1

### 4. Audit Logger (`audit_logger.py`)

**Fungsi:**
- Log semua keputusan klinis
- Maintain audit trail lengkap
- Regulatory compliance requirement

**Log Format:**
- Decision ID
- Timestamp
- Input data (sanitized)
- Reasoning output
- Safety layer results
- Metadata

## 🔐 Compliance Layer Components

### 1. Risk Registry (`risk_registry.py`)

**Registered Risks (ISO 14971):**
- **RISK_001**: False Positive Diagnosis
- **RISK_002**: False Negative Diagnosis
- **RISK_003**: Over-reliance on AI
- **RISK_004**: Data Quality Issues
- **RISK_005**: Out-of-domain Cases

**Mitigations:**
- Safety layer override
- Confidence calibration
- Differential diagnosis
- Always require doctor confirmation
- Clear disclaimers

### 2. Usage Constraints (`usage_constraints.py`)

**Clinical Control Principles:**
- ✅ Menyatakan "Clinical Decision Support Only"
- ✅ Menolak kasus di luar domain
- ✅ Menurunkan confidence jika data tidak cukup
- ✅ Mengunci output jika safety rule aktif

**Domain Limits:**
- Supported diseases: ~25,000
- Supported ICD-10 ranges: A00-B99, E00-E90, I00-I99, J00-J99, N00-N99, etc.
- Supported modalities: X-ray, CT, Lab, Clinical

## 📤 Output Final (Extended)

```json
{
  "diagnosis_utama": {...},
  "diagnosis_banding": [...],
  "interpretasi": "...",
  "severity": "...",
  "confidence": 0.75,
  "confidence_percent": 75.0,
  "confidence_label": "MODERATE",
  "confidence_basis": [
    {
      "factor": "Data Completeness",
      "adjustment": -0.1,
      "reason": "Data completeness sedang (65%)"
    }
  ],
  "decision_trace_id": "uuid",
  "decision_trace": {
    "trace_id": "uuid",
    "created_at": "ISO timestamp",
    "status": "COMPLETED",
    "processing_steps_count": 5,
    "active_rules_count": 3,
    "safety_overrides_count": 0,
    "data_completeness": 0.85
  },
  "explainability": {
    "primary_diagnosis_explanation": {...},
    "differential_explanations": [...],
    "supporting_factors": [...],
    "contradicting_factors": [...],
    "confidence_basis": [...]
  },
  "explainability_summary": "...",
  "risk_assessment": [
    {
      "risk_id": "RISK_003",
      "risk": {...},
      "applicable": true,
      "reason": "..."
    }
  ],
  "clinical_control": {
    "decision_support_only": true,
    "autonomous_decision": false,
    "doctor_confirmation_required": true,
    "output_locked": false
  },
  "regulatory_notice": "Clinical Decision Support Only - Not for autonomous medical decision",
  "safety_warning": [...]
}
```

## 🔒 Prinsip Mutlak Level 5

### Tidak Ada Autonomous Medical Decision

- ✅ AI hanya **decision support**
- ✅ Semua keputusan **WAJIB** konfirmasi dokter
- ✅ Tidak ada autonomous diagnosis
- ✅ Tidak ada autonomous treatment

### Safety Layer Tetap Final Authority

- ✅ Safety layer **TETAP** otoritas terakhir
- ✅ Governance layer **TIDAK** mengubah safety decisions
- ✅ Safety overrides **TETAP** berlaku

### Semua Output Dapat Diaudit

- ✅ Setiap decision memiliki **trace ID**
- ✅ Semua input dicatat
- ✅ Semua processing steps dicatat
- ✅ Semua rules yang aktif dicatat
- ✅ Audit log lengkap

### Semua Keputusan Dapat Dijelaskan

- ✅ Alasan diagnosis utama dijelaskan
- ✅ Alasan diagnosis banding dijelaskan
- ✅ Faktor pendukung diidentifikasi
- ✅ Faktor penolak diidentifikasi
- ✅ Basis confidence dijelaskan

## 📜 Regulatory Alignment

### FDA SaMD (Software as a Medical Device)

**Struktur Siap:**
- ✅ Risk management (ISO 14971)
- ✅ Clinical evaluation
- ✅ Software lifecycle processes
- ✅ Quality management (ISO 13485)

### CE MDR (Medical Device Regulation)

**Struktur Siap:**
- ✅ Clinical evaluation
- ✅ Risk management
- ✅ Post-market surveillance
- ✅ Technical documentation

### ISO 13485 (Quality Management)

**Struktur Siap:**
- ✅ Quality management system
- ✅ Design controls
- ✅ Risk management
- ✅ Validation and verification

### ISO 14971 (Risk Management)

**Struktur Siap:**
- ✅ Risk registry
- ✅ Risk assessment
- ✅ Risk mitigation
- ✅ Risk monitoring

## 🔄 Integration Flow

```
Patient Data
    ↓
GovernedPredictor
    ↓
1. Create Decision Trace
    ↓
2. Base Prediction (MedicalPredictor)
    ↓
3. Domain Validation
    ↓
4. Confidence Calibration
    ↓
5. Explainability Generation
    ↓
6. Risk Assessment
    ↓
7. Clinical Control Enforcement
    ↓
8. Finalize Trace
    ↓
9. Audit Logging
    ↓
Final Output (with Governance Metadata)
```

## ✅ Checklist

- [x] Decision Traceability Engine
- [x] Explainability Layer
- [x] Confidence Calibration Engine
- [x] Audit Logger
- [x] Risk Registry
- [x] Usage Constraints
- [x] GovernedPredictor Integration
- [x] Regulatory Notice
- [x] Clinical Control Enforcement
- [x] Output Format (Extended)

## 🚀 Usage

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

---

**Level 5 Clinical Governance Layer telah diimplementasikan. Sistem sekarang siap untuk regulatory alignment dengan FDA SaMD, CE MDR, ISO 13485, dan ISO 14971.**

