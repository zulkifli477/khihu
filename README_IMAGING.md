# Imaging Readiness - Quick Start

## 🚀 Quick Start

### Basic Usage with Imaging

```python
from src.inference.multimodal_predictor import MultimodalPredictor

# Initialize multimodal predictor
predictor = MultimodalPredictor(
    model_path="models/checkpoints/medical_ai_best.h5",
    enable_imaging=True
)

# Predict with imaging
result = predictor.predict_with_imaging(
    patient_data={
        "age": 45,
        "gender": "Male",
        "cough": True,
        "temperature": 38.5,
        "leukosit": 15000
    },
    imaging_data={
        "file_path": "chest_xray.dcm",  # or provide image_array directly
        "image_array": xray_image_array
    }
)

# Check imaging support
if result['imaging_support']['available']:
    print(f"Imaging Support Level: {result['imaging_support']['imaging_support_level']}")
    print(f"Imaging Notes: {result['imaging_support']['imaging_notes']}")
```

## 📋 Supported Imaging Types

- **X-ray (Thorax)**: CR, DX, XR modalities
- **CT Scan**: Chest, Abdomen, Head
- **Format**: DICOM files or image arrays

## 🔐 Safety

- Imaging hanya **supporting evidence**
- **TIDAK** menghasilkan diagnosis pasti
- **TIDAK** menggantikan radiolog
- Safety layer tetap **otoritas terakhir**

## 📊 Output

Result includes:
- Clinical predictions (from base predictor)
- Imaging findings
- Imaging support level (LOW/MODERATE/HIGH)
- Clinical correlation
- Imaging notes

---

See `IMAGING_READINESS.md` for detailed documentation.

