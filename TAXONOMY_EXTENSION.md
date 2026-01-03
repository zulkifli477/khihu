# Disease Taxonomy Extension - Medical AI CDSS

## 📋 Overview

Extension layer untuk merepresentasikan **~26,000 penyakit** secara struktural melalui hierarki taxonomy dan ICD-10 range-based inference.

## 🏗️ Arsitektur Hierarki

```
CATEGORY
 └── BODY SYSTEM
      └── DISEASE GROUP
           └── ICD-10 RANGE
                └── ICD-10 SPECIFIC (conditional, jika confidence tinggi)
```

## 📂 File Extension

### 1. `config/disease_taxonomy_extended.yaml`

Hierarki penyakit dengan struktur:
- **Category**: Infectious / Non-Infectious / General
- **System**: Body system (Respiratory, Cardiovascular, dll)
- **Group**: Disease group dengan ICD-10 range
- **Anchor Diseases**: Penyakit yang sudah didefinisikan sebelumnya (25 penyakit)

**Fitur:**
- ✅ Kompatibel dengan 25 penyakit fokus yang sudah ada
- ✅ Mapping anchor diseases ke groups
- ✅ Pattern-based inference rules
- ✅ Safety flags untuk penyakit sensitif

### 2. `config/icd10_range_registry.yaml`

Registry ICD-10 ranges dengan:
- **Range**: ICD-10 range (e.g., "A00-A09")
- **Description**: Deskripsi klinis high-level
- **Infectious/Non-infectious**: Flag
- **Typical Lab Pattern**: Pola lab umum untuk range tersebut
- **Examples**: Contoh penyakit dalam range

**Cakupan:**
- Semua major ICD-10 chapters (A00-Z99)
- Special codes (U00-U99 untuk COVID-19)
- Confidence levels untuk inference

### 3. `src/utils/disease_group_mapper.py`

Mapper functions untuk:
- `classify_to_group()`: Klasifikasi gejala + lab + vital ke disease groups
- `infer_icd10_range()`: Infer ICD-10 range dari group dengan confidence
- `downgrade_to_safe_group_if_sensitive()`: Downgrade ke group level untuk penyakit sensitif

## 🔄 Workflow Inference

### Step 1: Pattern Extraction
Extract clinical patterns dari:
- Symptoms (fever, cough, dyspnea, dll)
- Lab values (leukosit, trombosit, glucose, dll)
- Vital signs (BP, HR, SpO2, temperature)

### Step 2: Group Classification
Match patterns ke disease groups menggunakan:
- Pattern-based rules dari taxonomy
- Clinical correlation patterns
- Lab pattern matching

### Step 3: ICD-10 Range Inference
Infer ICD-10 range dari group dengan:
- Confidence scoring (high/medium/low/sensitive)
- Range description lookup
- Safety downgrade untuk penyakit sensitif

### Step 4: Safety Check
Untuk penyakit sensitif (HIV, kanker):
- Downgrade ke group level
- Tidak memberikan ICD-10 spesifik
- Tambahkan safety note

## 🎯 Kompatibilitas

### Dengan Fokus Penyakit (25 penyakit)

Semua 25 penyakit yang sudah didefinisikan berfungsi sebagai **anchor diseases**:
- DBD (A90, A91) → Infectious.Respiratory Infections.Dengue & Flavivirus
- TB (A15.x, A16.x) → Infectious.Respiratory Infections.Tuberculosis
- ISPA (J00, J06.9, J18.9) → Infectious.Respiratory Infections.*
- Diabetes (E11.x) → Non-Infectious.Endocrine & Metabolic.Diabetes Mellitus Type 2
- Hipertensi (I10, I11) → Non-Infectious.Cardiovascular.Hypertension

### Dengan Safety Layer

Extension kompatibel dengan:
- ✅ Safety rules yang sudah ada
- ✅ Red flag detection
- ✅ Clinical correlation analysis
- ✅ Drug recommendations

## 🔐 Safety Features

### Penyakit Sensitif

Penyakit yang hanya diinfer sampai **group level**:
- **HIV/AIDS** (B20-B24, Z21)
  - Safety note: "Indicative only - serology confirmation required"
  
- **Malignant Neoplasms** (C00-C97)
  - Safety note: "Indicative only - histopathology confirmation required"
  
- **Neoplasms of Uncertain Behavior** (D37-D48)
  - Safety note: "Indicative only - requires confirmation"

### Confidence Levels

1. **High**: Specific ICD-10 code dengan strong clinical correlation
2. **Medium**: ICD-10 range dengan moderate clinical correlation
3. **Low**: Broad category atau group level only
4. **Sensitive**: Group level only - requires confirmation

## 📊 Contoh Penggunaan

### Example 1: DBD Pattern

```python
from src.utils.disease_group_mapper import DiseaseGroupMapper

mapper = DiseaseGroupMapper()

symptoms = {'fever': True}
lab = {'trombosit': 75000, 'hematocrit': 48, 'leukosit': 3500}
vital = {'temperature': 39.2}

groups = mapper.classify_to_group(symptoms, lab, vital)
# Returns: [{
#   'category': 'Infectious',
#   'system': 'Respiratory Infections',
#   'group': 'Dengue & Flavivirus',
#   'icd10_range': 'A90-A92',
#   'confidence': 0.7
# }]

range_info = mapper.infer_icd10_range(groups[0], 0.7)
# Returns: {
#   'range': 'A90-A92',
#   'confidence': 'medium',
#   'description': 'Arthropod-borne viral fevers including dengue',
#   'typical_lab_pattern': 'Thrombocytopenia, hemoconcentration, leukopenia'
# }
```

### Example 2: HIV Pattern (Sensitive)

```python
symptoms = {'weight_loss': True}
lab = {'leukosit': 3500, 'hemoglobin': 10.5}
vital = {}

groups = mapper.classify_to_group(symptoms, lab, vital)
# Returns group with HIV/AIDS

safe_group = mapper.downgrade_to_safe_group_if_sensitive(groups[0])
# Returns: {
#   'level': 'group',
#   'specific_code': None,
#   'safety_note': 'Indicative only - serology confirmation required',
#   'recommendation': 'Further investigation and confirmation required'
# }
```

## 🧠 Pattern Matching

### Supported Patterns

1. **Fever + Leukocytosis + Respiratory Symptoms**
   → Lower/Upper Respiratory Tract Infections

2. **Thrombocytopenia + Hemoconcentration + Fever**
   → Dengue & Flavivirus

3. **AFB Positive + Chronic Fever + Weight Loss**
   → Tuberculosis

4. **Hyperglycemia + Glucosuria**
   → Diabetes Mellitus Type 2

5. **Hypertension + Normal Labs**
   → Hypertension

6. **Elevated Creatinine + Elevated Urea + Anemia**
   → Chronic Kidney Disease

7. **Hypotension + Tachycardia + Fever**
   → Sepsis & Septicemia

8. **Hypoxia + Fever + Respiratory Symptoms**
   → COVID-19 / Pneumonia

9. **Leukopenia + Anemia + Weight Loss**
   → HIV/AIDS (sensitive)

10. **Elevated Liver Enzymes + Jaundice**
    → Viral Hepatitis

Dan banyak lagi...

## 📈 Scalability

### Representasi ~26,000 Penyakit

Melalui:
- **~200 ICD-10 ranges** (major ranges)
- **~100 disease groups** (organized by system)
- **~20 body systems** (organized by category)
- **3 main categories** (Infectious, Non-Infectious, General)

### Extensibility

Mudah ditambahkan:
- Disease groups baru
- ICD-10 ranges baru
- Pattern rules baru
- Anchor diseases baru

## ⚠️ Catatan Penting

1. **Extension Only**: Tidak mengubah file yang sudah ada
2. **Compatible**: Kompatibel dengan semua komponen yang sudah ada
3. **Safe**: Safety layer untuk penyakit sensitif
4. **Scalable**: Dapat merepresentasikan ribuan penyakit
5. **Maintainable**: Struktur hierarki yang jelas

---

**Extension ini memungkinkan Medical AI CDSS untuk:**
- ✅ Menganalisis penyakit di luar 25 fokus penyakit
- ✅ Memberikan inference pada level group untuk penyakit yang tidak spesifik
- ✅ Tetap aman dengan downgrade untuk penyakit sensitif
- ✅ Scalable untuk ~26,000 penyakit melalui range-based approach

