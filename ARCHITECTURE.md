# Arsitektur Medical AI CDSS

## 📐 Ringkasan Arsitektur

Sistem Medical AI CDSS menggunakan arsitektur **Transformer Encoder** dengan **Multi-task Learning** untuk melakukan prediksi simultan berbagai aspek klinis.

## 🧠 Komponen Model

### 1. Input Processing

#### Text Branch
- **Tokenizer**: Custom medical tokenizer yang mengkonversi record medis menjadi token sequences
- **Embedding Layer**: Text embedding + positional embedding
- **Transformer Encoder Blocks**: Multi-head self-attention layers
- **Global Pooling**: Average pooling untuk mendapatkan representasi text

#### Tabular Branch
- **Feature Engineering**: Encoding categorical variables, normalization
- **Dense Layer**: Embedding tabular features ke embedding dimension

#### Feature Fusion
- **Concatenation**: Menggabungkan text pooled features + tabular embedded features
- **Fusion Dense Layer**: Layer untuk menggabungkan kedua jenis features
- **Dropout**: Regularization

### 2. Output Heads (Multi-task)

Model menghasilkan 6 output tasks secara simultan:

1. **Diagnosis Utama** (ICD-10 classification)
2. **Diagnosis Banding 1** (ICD-10 classification)
3. **Diagnosis Banding 2** (ICD-10 classification)
4. **Diagnosis Banding 3** (ICD-10 classification)
5. **Severity Level** (4 classes: Ringan, Sedang, Berat, Kritis)
6. **Risk Level** (3 classes: Rendah, Sedang, Tinggi)

### 3. Loss Function

Multi-task loss dengan weighted combination:
- Diagnosis Primary: weight 1.0
- Diagnosis Banding 1: weight 0.8
- Diagnosis Banding 2: weight 0.6
- Diagnosis Banding 3: weight 0.4
- Severity: weight 0.7
- Risk: weight 0.7

## 🔄 Data Flow

```
Patient Data (Dict)
    ↓
[Preprocessing]
    ├─→ Text Tokenization → Sequences
    └─→ Feature Engineering → Tabular Features
    ↓
[Model Input]
    ├─→ Text Sequences (batch_size, seq_length)
    └─→ Tabular Features (batch_size, num_features)
    ↓
[Transformer Model]
    ├─→ Text Embedding → Transformer Blocks → Pooling
    └─→ Tabular Embedding
    ↓
[Fusion]
    └─→ Concatenate → Dense Fusion
    ↓
[Multi-task Heads]
    ├─→ Diagnosis Primary
    ├─→ Diagnosis Banding 1-3
    ├─→ Severity
    └─→ Risk
    ↓
[Post-processing]
    ├─→ Decode Predictions
    ├─→ Safety Checks
    ├─→ Rule Engine (Drug Recommendations)
    └─→ Format Output
```

## 📊 Model Specifications

- **Vocabulary Size**: 5000
- **Max Sequence Length**: 512
- **Embedding Dimension**: 256
- **Number of Heads**: 8
- **Number of Layers**: 4
- **Feed-forward Dimension**: 1024
- **Dropout Rate**: 0.1

## 🔒 Safety & Validation

### Safety Checks
- Red flag detection (critical vital signs)
- Emergency condition detection
- Drug interaction warnings

### Rule Engine
- Drug category recommendations (without doses)
- Intervention recommendations
- Clinical interpretation generation

## 🛠️ Teknologi

- **Framework**: TensorFlow 2.x / Keras
- **Architecture**: Transformer Encoder
- **Training**: Multi-task learning dengan weighted loss
- **Inference**: Batch processing dengan safety checks

## 📈 Training Pipeline

1. Load & preprocess data
2. Build vocabulary & tokenizer
3. Split train/validation
4. Create model
5. Compile with multi-task losses
6. Train with callbacks (checkpoint, early stopping, LR reduction)
7. Save best model

## 🔍 Inference Pipeline

1. Load trained model
2. Preprocess patient data
3. Generate predictions
4. Decode predictions (ICD-10, severity, risk)
5. Apply safety checks
6. Generate recommendations (drugs, interventions)
7. Format output dengan disclaimer

## ⚙️ Konfigurasi

Semua konfigurasi dapat diubah melalui file YAML:
- `config/model_config.yaml`: Model architecture & training params
- `config/icd10_mapping.yaml`: ICD-10 codes & mappings
- `config/safety_rules.yaml`: Safety rules & red flags

---

**Note**: Arsitektur ini dirancang untuk berjalan 100% offline/local tanpa dependency pada API eksternal.

