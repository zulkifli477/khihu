# Disease Specialization - Medical AI CDSS

## 📋 Ringkasan Spesialisasi

Medical AI CDSS telah diperluas untuk fokus pada **25 penyakit** dengan pola gejala dan lab yang spesifik.

## 🎯 5 Penyakit Utama (Fokus Utama)

### 1. Dengue Hemorrhagic Fever (DBD)
**ICD-10:** A90, A91

**Pola Lab Spesifik:**
- Trombosit ↓ (< 100,000)
- Hematokrit ↑ (> 45%)
- Leukosit ↓ (< 5,000)
- Demam tinggi (> 38.5°C)

**Red Flags:**
- Trombosit < 50,000 → Kritis
- Hematokrit > 50% → Waspada syok dengue
- Hipotensi + Trombositopenia → Syok dengue

**Diagnosis Banding:**
- Severe dengue (A91)
- Malaria (B54)
- Typhoid fever (A01.0)

---

### 2. Tuberkulosis Paru (TB)
**ICD-10:** A15.0, A15.9, A16.0, A16.9

**Pola Lab Spesifik:**
- Sputum BTA + (Positive)
- BB turun (penurunan berat badan)
- Demam lama (> 37.5°C berkepanjangan)
- Anemia (Hb < 12 g/dL)

**Red Flags:**
- BTA positif → Isolasi dan terapi OAT
- Demam + BTA positif → TB aktif
- Hemoptisis masif → Darurat

**Diagnosis Banding:**
- Pneumonia (J18.9)
- COPD (J44.9)
- Lung cancer

---

### 3. ISPA (Infeksi Saluran Pernapasan Akut)
**ICD-10:** J00, J06.9, J18.9

**Pola Lab Spesifik:**
- Leukosit ↑ (> 10,000)
- Demam (> 37.5°C)
- Batuk pilek

**Red Flags:**
- Leukosit > 15,000 → Infeksi bakteri
- SpO2 < 92% → Pneumonia berat

**Diagnosis Banding:**
- Pneumonia (J18.9)
- Common cold (J00)
- Acute bronchitis (J20.9)

---

### 4. Diabetes Mellitus Tipe 2
**ICD-10:** E11.9, E11.65, E11.2

**Pola Lab Spesifik:**
- GDP ↑ (> 180 mg/dL)
- GD2PP ↑ (> 200 mg/dL)
- Glukosuria (Positive)
- HbA1c ↑ (jika tersedia)

**Red Flags:**
- Glukosa > 300 → Ketoasidosis diabetik
- Ketonuria + Hiperglikemia → DKA

**Diagnosis Banding:**
- Type 2 DM with hyperglycemia (E11.65)
- Hypertension (I10)
- CKD (N18.9)

---

### 5. Hipertensi
**ICD-10:** I10, I11

**Pola Lab Spesifik:**
- TD ≥ 140/90 mmHg
- Lab normal (leukosit, kreatinin, dll dalam batas normal)

**Red Flags:**
- TD > 180/110 → Hipertensi krisis
- TD tinggi + Takhikardia → Waspada stroke

**Diagnosis Banding:**
- Hypertensive heart disease (I11)
- Diabetes Type 2 (E11.9)
- CKD (N18.9)

---

## 🦠 10 Penyakit Menular (Infectious)

### 6. HIV / AIDS
**ICD-10:** B20, Z21

**Pola:** Leukosit ↓, BB turun, Infeksi oportunistik

### 7. Hepatitis B
**ICD-10:** B16, B18.1

**Pola:** SGOT/SGPT ↑, Bilirubin ↑, Ikterus

### 8. Hepatitis C
**ICD-10:** B18.2

**Pola:** SGOT/SGPT ↑, Bilirubin ↑

### 9. Demam Tifoid
**ICD-10:** A01.0

**Pola:** Demam tinggi, Leukosit normal/rendah

### 10. Sepsis
**ICD-10:** A41.9

**Pola:** Leukosit abnormal, Hipotensi, Demam, Syok

### 11. COVID-19
**ICD-10:** U07.1

**Pola:** Demam, Sesak napas, SpO2 ↓, CRP ↑

### 12. ISK (Infeksi Saluran Kemih)
**ICD-10:** N39.0

**Pola:** Urine leukosit +, Nitrit +, Disuria

### 13. Pneumonia Infeksius
**ICD-10:** J18.0

**Pola:** Leukosit ↑, Demam, Batuk produktif

### 14. Malaria
**ICD-10:** B50, B51, B54

**Pola:** Demam periodik, Anemia, Splenomegali

---

## 🧬 10 Penyakit Tidak Menular (Non-Infectious)

### 15. CKD (Penyakit Ginjal Kronik)
**ICD-10:** N18.3, N18.4, N18.5, N18.9

**Pola:** Kreatinin ↑, Ureum ↑, Anemia normositik

### 16. Gagal Jantung Kongestif
**ICD-10:** I50.9, I50.1

**Pola:** Hipotensi, Takhikardia, Edema

### 17. Stroke Iskemik
**ICD-10:** I63.9

**Pola:** Defisit neurologis fokal, TD ↑

### 18. Asma Bronkial
**ICD-10:** J45.9

**Pola:** Sesak napas episodik, Wheezing

### 19. PPOK (Penyakit Paru Obstruktif Kronik)
**ICD-10:** J44.9, J44.0

**Pola:** Sesak napas kronik, Batuk produktif

### 20. Anemia
**ICD-10:** D64.9, D50.9

**Pola:** Hb ↓, Hematokrit ↓

### 21. Dislipidemia
**ICD-10:** E78.5

**Pola:** Kolesterol/LDL ↑, Trigliserida ↑

### 22. Obesitas
**ICD-10:** E66.9

**Pola:** BMI > 30, Komorbiditas

### 23. Gastritis / Dispepsia
**ICD-10:** K29.70, K30

**Pola:** Nyeri epigastrium, Mual

### 24. Penyakit Autoimun
**ICD-10:** M35.9

**Pola:** Inflamasi sistemik, Autoantibodi

---

## 🧠 Logika Klinis AI

### Korelasi Gejala + Lab

AI menganalisis korelasi antara:
1. **Gejala klinis** (demam, batuk, sesak, dll)
2. **Tanda vital** (TD, nadi, suhu, SpO2)
3. **Laboratorium** (darah lengkap, urine, sputum)
4. **Riwayat medis** (penyakit terdahulu, keluarga)

### Diagnosis Banding Logis

AI menyusun 3 diagnosis banding yang:
- **Relevan** dengan gejala dan lab
- **Aman** (tidak mengecualikan kondisi serius)
- **Logis** (berdasarkan prevalensi dan pola)

### Klasifikasi Penyakit

AI mengklasifikasikan:
- **Infectious vs Non-Infectious**
- **Akut vs Kronis**
- **Ringan vs Berat vs Kritis**

---

## 📊 Dataset

Dataset extended mencakup:
- **50+ sampel** dengan pola spesifik untuk setiap penyakit
- **Pola lab realistis** sesuai karakteristik penyakit
- **Diagnosis banding relevan** untuk setiap kasus

---

## ⚠️ Catatan Penting

1. **HIV:** AI hanya memberikan **indikasi**, konfirmasi dengan tes serologi wajib
2. **TB:** Konfirmasi dengan kultur dan tes sensitivitas obat
3. **DBD:** Monitor ketat trombosit dan hematokrit
4. **Sepsis:** Kondisi darurat, segera rujuk ke ICU
5. **COVID-19:** Isolasi dan monitoring ketat SpO2

---

**Semua penyakit telah diintegrasikan dengan:**
- ✅ ICD-10 mapping yang benar
- ✅ Pola lab spesifik
- ✅ Red flags khusus
- ✅ Drug recommendations (tanpa dosis)
- ✅ Intervention recommendations
- ✅ Clinical correlation analysis

