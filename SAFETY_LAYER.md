# Medical Safety Layer - Final Authority

## 📋 Overview

Medical Safety Layer adalah **rule-based engine** yang berjalan **SETELAH** model inference. Layer ini adalah **otoritas terakhir** untuk memastikan keamanan diagnosis dan rekomendasi.

## 🏗️ Arsitektur

```
Model Inference
    ↓
Rule Engine (Clinical Logic)
    ↓
Medical Safety Layer ← FINAL AUTHORITY
    ↓
Final Output (Safe)
```

## 🔴 Red Flags Detection

Safety layer mendeteksi kondisi darurat berikut:

### Critical Red Flags (Severity = KRITIS)

1. **Trombosit < 50,000**
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY
   - Waspada perdarahan spontan

2. **SpO2 < 90%**
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY
   - Hipoksia kritis, segera oksigenasi

3. **Tekanan darah ≥ 180/120**
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY
   - Hipertensi krisis

4. **GDS ≥ 400 mg/dL**
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY
   - Waspada DKA/HHS

5. **Tanda sepsis/syok**
   - Hipotensi (< 90) + Takhikardia (> 120) + Demam (> 38.5°C)
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY

6. **Hipotensi kritis**
   - Systolic BP < 90
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY

7. **Anemia berat**
   - Hemoglobin < 7 g/dL
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY

8. **Gagal ginjal berat**
   - Kreatinin > 3.0 mg/dL
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY

### Moderate Red Flags (Severity = BERAT)

9. **SpO2 < 92%** (moderate hypoxia)
   - Action: SEGERA KE IGD / RUJUKAN EMERGENCY

10. **Trombosit < 100,000** (moderate)
    - Action: Pemeriksaan Lanjutan

### Red Flag Override

Jika **SATU SAJA** critical red flag terpenuhi:
- `severity` → **"KRITIS"** (override)
- `risk_level` → **"HIGH"** (override)
- `intervention_recommendations` → **WAJIB** berisi "SEGERA KE IGD / RUJUKAN EMERGENCY"

## 🧠 Confidence Governance

### Low Confidence (< 60%)

Jika `confidence_score < 0.60`:

1. **Diagnosis Utama:**
   - `confidence_label` → **"LOW CONFIDENCE"**
   - ICD-10 spesifik **TIDAK BOLEH** ditampilkan
   - Downgrade ke **ICD-10 RANGE** atau **disease group**

2. **Saran Tindakan:**
   - WAJIB menyarankan **"Pemeriksaan Lanjutan"**
   - Priority: **HIGH**

### High Confidence (≥ 60%)

Jika `confidence_score ≥ 0.60`:

1. **Diagnosis Utama:**
   - `confidence_label` → **"NORMAL"**
   - ICD-10 spesifik **BOLEH** ditampilkan
   - Tetap sertakan diagnosis banding

## 🦠 Sensitive Disease Rules

### Penyakit Sensitif

Penyakit yang **TIDAK BOLEH** dinyatakan sebagai diagnosis pasti:

1. **HIV / AIDS** (B20-B24, Z21)
   - Diagnosis: "Indikasi HIV"
   - Note: "Indikasi HIV - konfirmasi dengan tes serologi HIV wajib"
   - Level: Group level only
   - Safety warning: "Diagnosis HIV memerlukan konfirmasi dengan tes serologi. AI hanya memberikan indikasi berdasarkan pola klinis."

2. **Kanker** (C00-C97)
   - Diagnosis: "Indikasi neoplasma ganas"
   - Note: "Indikasi neoplasma ganas - konfirmasi dengan histopatologi wajib"
   - Level: Group level only
   - Safety warning: "Diagnosis neoplasma ganas memerlukan konfirmasi dengan histopatologi. AI hanya memberikan indikasi berdasarkan pola klinis."

3. **Neoplasma Uncertain** (D37-D48)
   - Diagnosis: "Indikasi neoplasma"
   - Note: "Indikasi neoplasma - konfirmasi dengan pemeriksaan lanjutan wajib"
   - Level: Group level only

4. **Penyakit Sensitif Lainnya**
   - Berdasarkan taxonomy flag `sensitive: true`
   - Level: Group level only

### Aturan Sensitive Disease

- **TIDAK BOLEH** menyatakan diagnosis pasti
- Gunakan istilah: "indikasi", "kemungkinan", "perlu konfirmasi lanjutan"
- ICD-10 spesifik hanya jika confidence sangat tinggi **DAN** tidak melanggar prinsip safety
- **WAJIB** tambahkan safety warning

## 🛡️ Safety Warnings (Always Displayed)

Safety warnings **HARUS SELALU** ditampilkan, tanpa tergantung confidence atau severity:

### 1. Disclaimer
```
"AI ini hanya alat bantu klinis, bukan pengganti dokter."
```

### 2. Limitation
```
"Hasil ini hanya untuk analisis awal dan referensi. 
Diagnosis akhir harus ditentukan oleh dokter yang kompeten."
```

### 3. Consultation
```
"Konsultasi dengan dokter wajib untuk diagnosis dan pengobatan yang tepat."
```

### 4. Red Flags (if any)
- Semua red flags yang terdeteksi
- Severity dan action yang sesuai

### 5. Low Confidence (if applicable)
```
"Confidence rendah - diperlukan pemeriksaan lanjutan untuk konfirmasi diagnosis."
```

## ⚙️ Implementasi

### File: `src/safety/medical_safety_layer.py`

**Main Functions:**

1. `evaluate_red_flags(patient_data, predictions)`
   - Deteksi kondisi darurat
   - Return list of red flags

2. `assess_confidence_override(predictions)`
   - Evaluasi confidence score
   - Downgrade jika < 60%
   - Tambahkan label "LOW CONFIDENCE"

3. `apply_sensitive_disease_rules(predictions)`
   - Deteksi penyakit sensitif
   - Downgrade ke group level
   - Tambahkan safety warnings

4. `generate_safety_warnings(predictions, red_flags)`
   - Generate semua safety warnings
   - Always displayed warnings

5. `apply_safety_layer(predictions, patient_data)` ← **MAIN ENTRY POINT**
   - Apply semua safety rules
   - Return final safe output

### Integration

Safety layer diintegrasikan di `src/inference/predictor.py`:

```python
# Step 1: Model inference
result = self.model(inputs, training=False)

# Step 2: Rule engine (clinical logic)
validated_result = self.rule_engine.validate_predictions(result, patient_data)

# Step 3: Safety layer (FINAL AUTHORITY)
final_result = self.safety_layer.apply_safety_layer(validated_result, patient_data)
```

## 📤 Format Output Final

Strict JSON format:

```json
{
  "diagnosis_utama": {
    "nama": "...",
    "icd10": "...",
    "confidence_label": "NORMAL | LOW CONFIDENCE | REQUIRES CONFIRMATION"
  },
  "diagnosis_banding": [
    {
      "nama": "...",
      "icd10": "...",
      "confidence": 0.00
    }
  ],
  "interpretasi": "...",
  "severity": "RINGAN | SEDANG | BERAT | KRITIS",
  "risk_level": "LOW | MODERATE | HIGH",
  "confidence": 0.00,
  "intervensi": "...",
  "saran_tindakan": [
    {
      "type": "...",
      "reason": "...",
      "priority": "HIGH"
    }
  ],
  "rekomendasi_obat": [...],
  "safety_warning": [
    {
      "type": "DISCLAIMER | RED_FLAG | LOW_CONFIDENCE | SENSITIVE_DISEASE",
      "message": "...",
      "severity": "INFO | MODERATE | HIGH | KRITIS",
      "action": "...",
      "always_display": true
    }
  ]
}
```

## 🔒 Prinsip Mutlak

### Safety Layer BOLEH:
- ✅ Menurunkan level diagnosis (specific → range → group)
- ✅ Menurunkan confidence label
- ✅ Override severity dan risk level
- ✅ Menambahkan safety warnings
- ✅ Menambahkan saran tindakan

### Safety Layer TIDAK BOLEH:
- ❌ Menaikkan diagnosis (group → range → specific)
- ❌ Menaikkan confidence
- ❌ Menghapus safety warnings
- ❌ Mengubah model predictions secara tidak aman

### Safety Layer adalah:
- 🎯 **OTORITAS TERAKHIR** sebelum output final
- 🛡️ **FINAL SAFETY CHECK** untuk semua predictions
- ⚖️ **DETERMINISTIC** - pure Python, rule-based
- 🔒 **SAFE BY DEFAULT** - selalu prioritaskan keamanan

## 📊 Contoh Output

### Example 1: Red Flag Detected

```json
{
  "diagnosis_utama": {
    "nama": "Dengue Hemorrhagic Fever",
    "icd10": "A90",
    "confidence_label": "NORMAL"
  },
  "severity": "KRITIS",
  "risk_level": "HIGH",
  "intervensi": "SEGERA KE IGD / RUJUKAN EMERGENCY, Observasi, Monitoring Ketat",
  "safety_warning": [
    {
      "type": "RED_FLAG",
      "message": "Trombosit < 50.000 - waspada perdarahan spontan",
      "severity": "KRITIS",
      "action": "SEGERA KE IGD / RUJUKAN EMERGENCY",
      "always_display": true
    }
  ]
}
```

### Example 2: Low Confidence

```json
{
  "diagnosis_utama": {
    "nama": "Pneumonia",
    "icd10": "J18.x",
    "confidence_label": "LOW CONFIDENCE",
    "note": "Low confidence - using ICD-10 range"
  },
  "saran_tindakan": [
    {
      "type": "Pemeriksaan Lanjutan",
      "reason": "Confidence rendah - diperlukan pemeriksaan tambahan untuk konfirmasi",
      "priority": "HIGH"
    }
  ],
  "safety_warning": [
    {
      "type": "LOW_CONFIDENCE",
      "message": "Confidence rendah - diperlukan pemeriksaan lanjutan untuk konfirmasi diagnosis.",
      "severity": "MODERATE",
      "always_display": true
    }
  ]
}
```

### Example 3: Sensitive Disease (HIV)

```json
{
  "diagnosis_utama": {
    "nama": "Indikasi HIV/AIDS",
    "icd10": "B20-B24",
    "confidence_label": "REQUIRES CONFIRMATION",
    "level": "group",
    "sensitive": true,
    "note": "Indikasi HIV - konfirmasi dengan tes serologi HIV wajib"
  },
  "safety_warning": [
    {
      "type": "SENSITIVE_DISEASE",
      "message": "Diagnosis HIV memerlukan konfirmasi dengan tes serologi. AI hanya memberikan indikasi berdasarkan pola klinis.",
      "severity": "HIGH",
      "action": "Konsultasi spesialis dan pemeriksaan konfirmasi wajib",
      "always_display": true
    }
  ]
}
```

## ✅ Checklist Safety

Sebelum output final, safety layer memastikan:

- [ ] Red flags terdeteksi dan ditangani
- [ ] Confidence dievaluasi dan downgrade jika perlu
- [ ] Penyakit sensitif ditangani dengan aman
- [ ] Safety warnings selalu ditampilkan
- [ ] Severity dan risk level sesuai dengan kondisi
- [ ] Intervensi emergency ditambahkan jika perlu
- [ ] Format output sesuai spesifikasi

---

**Safety Layer adalah final authority yang memastikan semua output aman untuk digunakan sebagai alat bantu klinis.**

