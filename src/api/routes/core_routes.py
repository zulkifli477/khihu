from __future__ import annotations

import os
from typing import Any, Dict, List, Optional

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field

from src.api.utils import build_imaging_data, flatten_patient_payload, get_config_path, get_model_path
from src.inference.governed_predictor import GovernedPredictor
from src.inference.multimodal_predictor import MultimodalPredictor
from src.utils.logger import setup_logger


logger = setup_logger("AlcortexAPI")
router = APIRouter(tags=["core"])


class Demografi(BaseModel):
    usia: int = Field(..., ge=0)
    jenis_kelamin: str
    golongan_darah: Optional[str] = None


class TandaVital(BaseModel):
    tekanan_darah_sistolik: Optional[float] = None
    tekanan_darah_diastolik: Optional[float] = None
    nadi: Optional[float] = None
    respirasi: Optional[float] = None
    suhu: Optional[float] = None
    spo2: Optional[float] = None


class PredictRequest(BaseModel):
    demografi: Demografi
    keluhan: List[Any]
    riwayat_penyakit: Optional[List[Any]] = None
    riwayat_obat_alergi: Optional[List[Any]] = None
    tanda_vital: Optional[TandaVital] = None
    lab_darah: Optional[Dict[str, Any]] = None
    lab_urine: Optional[Dict[str, Any]] = None
    lab_sputum: Optional[Dict[str, Any]] = None
    imaging: Optional[Dict[str, Any]] = None
    gaya_hidup: Optional[Any] = None
    rokok: Optional[Any] = None
    alkohol: Optional[Any] = None
    golongan_darah: Optional[str] = None

    class Config:
        schema_extra = {
            "example": {
                "demografi": {"usia": 45, "jenis_kelamin": "Male", "golongan_darah": "A+"},
                "keluhan": ["cough", "fever"],
                "riwayat_penyakit": ["Hypertension"],
                "riwayat_obat_alergi": ["Metformin", "Penicillin"],
                "tanda_vital": {
                    "tekanan_darah_sistolik": 140,
                    "tekanan_darah_diastolik": 90,
                    "nadi": 78,
                    "respirasi": 18,
                    "suhu": 36.8,
                    "spo2": 98
                },
                "lab_darah": {"hemoglobin": 14.5, "leukosit": 8500},
                "lab_urine": {"urine_protein": "Negative"},
                "lab_sputum": {"afb_result": "Negative"},
                "imaging": {"file_path": "C:/data/study.dcm"},
                "gaya_hidup": "Normal",
                "rokok": "Non-smoker",
                "alkohol": "Occasional",
                "golongan_darah": "A+"
            }
        }


@router.post("/predict")
def predict(request: PredictRequest) -> Dict[str, Any]:
    model_path = get_model_path()
    config_path = get_config_path()

    if not os.path.exists(model_path):
        raise HTTPException(
            status_code=503,
            detail=f"Model not found at {model_path}. Train or set ALCORTEX_MODEL_PATH."
        )

    payload = request.dict()
    patient_data = flatten_patient_payload(payload)

    try:
        predictor = GovernedPredictor(model_path=model_path, config_path=config_path, enable_governance=True)
        result = predictor.predict(patient_data)

        imaging_data = build_imaging_data(payload.get("imaging"))
        if imaging_data:
            multimodal = MultimodalPredictor(model_path=None, config_path=config_path, enable_imaging=True)
            imaging_support = multimodal._process_imaging(imaging_data, patient_data, result)
            result = multimodal._integrate_imaging_support(result, imaging_support)

        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"/predict failed: {e}")
        raise HTTPException(status_code=500, detail="Internal prediction error")
