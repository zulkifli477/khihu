# Medical AI CDSS (Clinical Decision Support System)

Sistem AI khusus medis berbasis Transformer yang berjalan secara **LOCAL/OFFLINE** untuk analisis medis awal. Sistem ini dirancang sebagai alat bantu klinis, bukan pengganti penilaian medis profesional.

## ⚠️ DISCLAIMER MEDIS

**AI ini hanya alat bantu klinis, bukan pengganti dokter.**

Sistem ini adalah Clinical Decision Support System (CDSS) untuk **ANALISIS MEDIS AWAL** dan **BUKAN DIAGNOSA FINAL**. Diagnosis akhir harus ditentukan oleh dokter yang kompeten.

## 🎯 Fitur Utama

- ✅ **Berjalan 100% OFFLINE/LOCAL** - Tidak menggunakan API eksternal
- ✅ **Multi-task Learning** - Prediksi diagnosis, severity, risk level secara simultan
- ✅ **Structured Input/Output** - Input dan output terstruktur untuk data medis
- ✅ **Safety Checks** - Red flag detection dan safety warnings
- ✅ **Transformer Architecture** - Arsitektur berbasis Transformer encoder
- ✅ **ICD-10 Integration** - Mapping ke kode ICD-10

## 📋 Struktur Proyek

```
medical-ai/
├── README.md
├── requirements.txt
├── config/
│   ├── model_config.yaml          # Konfigurasi model
│   ├── icd10_mapping.yaml         # Mapping ICD-10 codes
│   └── safety_rules.yaml          # Safety rules & red flags
├── data/
│   ├── raw/
│   │   └── medical_dummy_dataset.csv
│   ├── processed/
│   │   ├── train.csv
│   │   └── valid.csv
│   └── tokenizer/
├── src/
│   ├── main.py
│   ├── preprocessing/
│   │   ├── data_loader.py
│   │   ├── tokenizer.py
│   │   └── feature_engineering.py
│   ├── model/
│   │   ├── transformer_model.py
│   │   ├── heads.py
│   │   └── loss.py
│   ├── training/
│   │   ├── trainer.py
│   │   └── metrics.py
│   ├── inference/
│   │   └── predictor.py
│   ├── safety/
│   │   ├── rule_engine.py
│   │   └── safety_checks.py
│   └── utils/
│       ├── logger.py
│       └── helpers.py
├── models/
│   ├── checkpoints/
│   └── tokenizer/
├── scripts/
│   ├── train.py
│   ├── evaluate.py
│   └── infer.py
└── tests/
```

## 🚀 Instalasi

### 1. Clone Repository

```bash
git clone <repository-url>
cd medical-ai
```

### 2. Install Dependencies

```bash
pip install -r requirements.txt
```

### 3. Verifikasi Instalasi

Pastikan TensorFlow terinstall dengan benar:

```bash
python -c "import tensorflow as tf; print(tf.__version__)"
```

## 📊 Input Data Medis

Sistem menerima input terstruktur dengan field berikut:

### 1. Data Demografi
- `age`: Usia (tahun)
- `gender`: Jenis kelamin (Male/Female)
- `blood_type`: Golongan darah (A+, A-, B+, B-, AB+, AB-, O+, O-)

### 2. Riwayat Medis
- `medical_history`: Riwayat penyakit terdahulu
- `surgery_history`: Riwayat operasi
- `family_history`: Riwayat keluarga

### 3. Riwayat Obat & Alergi
- `medications`: Obat rutin
- `allergies`: Riwayat alergi

### 4. Gaya Hidup
- `lifestyle_activity`: Aktivitas fisik (Very low/Low/Normal/High)
- `lifestyle_diet`: Pola makan
- `lifestyle_sleep`: Pola tidur

### 5. Rokok & Alkohol
- `smoking_status`: Non-smoker/Former smoker/Active smoker/Passive smoker
- `alcohol_status`: None/Occasional/Regular/Heavy

### 6. Tanda Vital (Vital Signs)
- `systolic_bp`: Tekanan darah sistolik (mmHg)
- `diastolic_bp`: Tekanan darah diastolik (mmHg)
- `heart_rate`: Nadi (bpm)
- `respiratory_rate`: Respirasi (per menit)
- `temperature`: Suhu tubuh (°C)
- `spo2`: Saturasi O2 (%)

### 7. Laboratorium Darah
- `hemoglobin`: Hemoglobin (g/dL)
- `hematocrit`: Hematokrit (%)
- `leukosit`: Leukosit (sel/μL)
- `trombosit`: Trombosit (sel/μL)
- `glucose`: Glukosa (mg/dL)
- `sgot`: SGOT (U/L)
- `sgpt`: SGPT (U/L)
- `ureum`: Ureum (mg/dL)
- `kreatinin`: Kreatinin (mg/dL)

### 8. Laboratorium Urine
- `urine_color`: Warna urine
- `urine_specific_gravity`: Berat jenis
- `urine_protein`: Protein (Negative/Trace/Positive/2+/3+)
- `urine_glucose`: Glukosa (Negative/Trace/Positive)
- `urine_keton`: Keton
- `urine_erythrocyte`: Eritrosit
- `urine_leukocyte`: Leukosit

### 9. Laboratorium Sputum
- `sputum_color`: Warna sputum
- `sputum_consistency`: Konsistensi
- `afb_result`: Hasil AFB/BTA (Negative/Positive)

## 🩺 Output Medis

Sistem menghasilkan output terstruktur:

### 1. Diagnosis Utama
- Kode ICD-10
- Nama penyakit
- Confidence score

### 2. Diagnosis Banding (3 diagnosis)
- Diagnosis banding 1-3 dengan ICD-10
- Confidence score masing-masing

### 3. Interpretasi Klinis
- Ringkasan analisis medis
- Korelasi gejala + lab

### 4. Tingkat Keparahan (Severity)
- Ringan / Sedang / Berat / Kritis
- Confidence score

### 5. Tingkat Risiko
- Rendah / Sedang / Tinggi
- Confidence score

### 6. Confidence Score
- Persentase keyakinan model (%)

### 7. Intervensi Awal
- Observasi
- Pemeriksaan lanjutan
- Rujukan
- Rawat inap
- Konsultasi spesialis

### 8. Rekomendasi Obat
- Nama obat/kategori terapi
- **⚠️ TANPA DOSIS** (konsultasi dokter wajib)

### 9. Safety Warning
- Red flag detection
- Kondisi darurat
- Disclaimer medis resmi

## 🧠 Arsitektur Model

### Transformer Architecture

Model menggunakan arsitektur Transformer encoder dengan:

- **Embedding Layer**: Text embedding + positional embedding
- **Transformer Encoder Blocks**: Multi-head self-attention
- **Feature Fusion**: Menggabungkan text dan tabular features
- **Multi-task Heads**: Output heads untuk berbagai task

### Multi-task Learning

Model melakukan prediksi simultan untuk:
1. Diagnosis utama (ICD-10 classification)
2. Diagnosis banding 1-3 (ICD-10 classification)
3. Severity level (4 classes)
4. Risk level (3 classes)

## 📝 Cara Menggunakan

### 1. Training Model

```bash
python scripts/train.py
```

Script ini akan:
- Load dan preprocess data dari `data/raw/medical_dummy_dataset.csv`
- Split data menjadi train/validation
- Build vocabulary dan tokenizer
- Train model dengan konfigurasi di `config/model_config.yaml`
- Save model ke `models/checkpoints/medical_ai_best.h5`

### 2. Evaluasi Model

```bash
python scripts/evaluate.py
```

Script ini akan:
- Load model yang sudah ditraining
- Evaluasi pada validation set
- Menampilkan accuracy metrics

### 3. Inference (Prediksi)

```bash
python scripts/infer.py
```

Atau menggunakan Python API:

```python
from src.inference.predictor import MedicalPredictor

# Load predictor
predictor = MedicalPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    config_path="config/model_config.yaml"
)

# Prepare patient data
patient_data = {
    'age': 45,
    'gender': 'Male',
    'blood_type': 'A+',
    'medical_history': 'Hypertension',
    # ... (semua field yang diperlukan)
    'systolic_bp': 140,
    'diastolic_bp': 90,
    # ... (dan seterusnya)
}

# Predict
result = predictor.predict(patient_data)

# Access results
print(f"Diagnosis: {result['diagnosis_primary']['name']}")
print(f"Severity: {result['severity']['level']}")
print(f"Risk: {result['risk']['level']}")
print(f"Drug Recommendations: {result['drug_recommendations']}")
```

## ⚙️ Konfigurasi

### Model Configuration (`config/model_config.yaml`)

Edit file ini untuk mengubah:
- Arsitektur model (embedding_dim, num_heads, num_layers, dll)
- Training parameters (batch_size, learning_rate, num_epochs)
- Output dimensions

### ICD-10 Mapping (`config/icd10_mapping.yaml`)

Tambahkan kode ICD-10 baru di file ini.

### Safety Rules (`config/safety_rules.yaml`)

Edit file ini untuk:
- Menambahkan red flags baru
- Mengubah kondisi safety checks
- Update disclaimer text

## 🔒 Keamanan & Privasi

- ✅ **100% OFFLINE** - Tidak ada data yang dikirim keluar sistem
- ✅ **NO API CALLS** - Tidak menggunakan API eksternal
- ✅ **Local Processing** - Semua processing dilakukan lokal
- ✅ **Data Privacy** - Data tetap di lokal machine

## 📈 Dataset

Dataset dummy yang disediakan (`data/raw/medical_dummy_dataset.csv`) berisi 30+ sampel dengan berbagai kondisi medis. Untuk penggunaan production, ganti dengan dataset medis yang sesuai dan telah mendapat persetujuan etik.

## 🧪 Testing

```bash
# Run tests (jika tersedia)
python -m pytest tests/
```

## 📚 Contoh Output

```
============================================================
PREDICTION RESULTS
============================================================

📋 DIAGNOSIS UTAMA:
   Code: I10
   Name: Essential (primary) hypertension
   Confidence: 85.3%

🔍 DIAGNOSIS BANDING:
   1. J44.0: COPD with acute lower respiratory infection (72.1%)
   2. E11.9: Type 2 diabetes mellitus (68.5%)
   3. J20.9: Acute bronchitis (45.2%)

⚠️ TINGKAT KEPARAHAN:
   Level: Sedang
   Confidence: 78.9%

🎯 TINGKAT RISIKO:
   Level: Sedang
   Confidence: 75.4%

📊 CONFIDENCE SCORE: 79.9%

💊 REKOMENDASI OBAT (Kategori - TANPA DOSIS):
   - ACE Inhibitor
   - ARB
   - Calcium Channel Blocker
   - Diuretic

🏥 INTERVENSI AWAL:
   - Observasi
   - Pemeriksaan Lanjutan

📝 INTERPRETASI KLINIS:
   Diagnosis utama: Essential (primary) hypertension (I10) dengan confidence 85.3%.
   Tingkat keparahan: Sedang. Tingkat risiko: Sedang.

============================================================
DISCLAIMER MEDIS:
============================================================
PERINGATAN MEDIS:

Sistem AI ini adalah alat bantu klinis (Clinical Decision Support System) 
dan BUKAN pengganti penilaian medis profesional.

- Hasil ini hanya untuk analisis awal dan referensi
- Diagnosis akhir harus ditentukan oleh dokter yang kompeten
- Dalam keadaan darurat, segera hubungi layanan medis darurat
- Tidak ada dosis obat yang diberikan - konsultasi dokter wajib
- AI ini tidak bertanggung jawab atas keputusan klinis

⚠️ AI ini hanya alat bantu klinis, bukan pengganti dokter.
============================================================
```

## 🤝 Kontribusi

Untuk kontribusi, pastikan:
1. Tidak menggunakan API eksternal
2. Semua processing harus lokal
3. Maintain privacy dan security
4. Update dokumentasi

## 📄 Lisensi

[Tambahkan informasi lisensi di sini]

## 👥 Authors

Medical AI Engineering Team

## 🙏 Acknowledgments

- TensorFlow & Keras untuk deep learning framework
- HuggingFace Transformers (untuk referensi arsitektur, digunakan lokal)
- Komunitas medis untuk feedback dan validasi

---

**⚠️ INGAT: AI ini hanya alat bantu klinis, bukan pengganti dokter. Selalu konsultasikan dengan profesional medis untuk diagnosis dan pengobatan.**

