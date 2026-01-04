from __future__ import annotations

import os
from typing import Any, Dict, Optional


def get_model_path() -> str:
    return os.getenv("ALCORTEX_MODEL_PATH", "models/checkpoints/medical_ai_best.h5")


def get_config_path() -> str:
    return os.getenv("ALCORTEX_CONFIG_PATH", "config/model_config.yaml")


def flatten_patient_payload(payload: Dict[str, Any]) -> Dict[str, Any]:
    demografi = payload.get("demografi") or {}
    tanda_vital = payload.get("tanda_vital") or {}

    flat: Dict[str, Any] = {}

    if isinstance(demografi, dict):
        flat["age"] = demografi.get("usia", demografi.get("age"))
        flat["gender"] = demografi.get("jenis_kelamin", demografi.get("gender"))
        flat["blood_type"] = demografi.get("golongan_darah", demografi.get("blood_type"))

    if isinstance(tanda_vital, dict):
        flat["systolic_bp"] = tanda_vital.get("tekanan_darah_sistolik", tanda_vital.get("systolic_bp"))
        flat["diastolic_bp"] = tanda_vital.get("tekanan_darah_diastolik", tanda_vital.get("diastolic_bp"))
        flat["heart_rate"] = tanda_vital.get("nadi", tanda_vital.get("heart_rate"))
        flat["respiratory_rate"] = tanda_vital.get("respirasi", tanda_vital.get("respiratory_rate"))
        flat["temperature"] = tanda_vital.get("suhu", tanda_vital.get("temperature"))
        flat["spo2"] = tanda_vital.get("spo2", tanda_vital.get("SpO2", tanda_vital.get("oxygen_saturation")))

    flat["medical_history"] = payload.get("riwayat_penyakit")
    flat["medications"] = payload.get("riwayat_obat_alergi")

    keluhan = payload.get("keluhan")
    if keluhan is not None:
        flat["keluhan"] = keluhan

    if isinstance(keluhan, list):
        symptom_aliases = {
            'fever': {'demam', 'fever', 'panas'},
            'cough': {'batuk', 'cough'},
            'dyspnea': {'sesak', 'dyspnea', 'shortness of breath', 'sob'},
            'chest_pain': {'nyeri dada', 'chest pain'},
            'headache': {'sakit kepala', 'headache', 'pusing'},
            'nausea': {'mual', 'nausea'},
            'vomiting': {'muntah', 'vomiting'},
            'diarrhea': {'diare', 'diarrhea'},
            'abdominal_pain': {'nyeri perut', 'abdominal pain'},
            'fatigue': {'lemas', 'fatigue', 'kelelahan'},
            'weakness': {'kelemahan', 'weakness'},
            'weight_loss': {'penurunan berat badan', 'weight loss'},
            'night_sweats': {'keringat malam', 'night sweats'},
        }

        for item in keluhan:
            if not isinstance(item, str):
                continue
            normalized = item.strip().lower()
            for key, aliases in symptom_aliases.items():
                if normalized == key or normalized in aliases:
                    flat[key] = True

    gaya_hidup = payload.get("gaya_hidup")
    if gaya_hidup is not None:
        flat["gaya_hidup"] = gaya_hidup

    rokok = payload.get("rokok")
    if rokok is not None:
        flat["rokok"] = rokok

    alkohol = payload.get("alkohol")
    if alkohol is not None:
        flat["alkohol"] = alkohol

    golongan_darah = payload.get("golongan_darah")
    if golongan_darah is not None:
        flat["golongan_darah"] = golongan_darah

    for section in ("lab_darah", "lab_urine", "lab_sputum"):
        section_data = payload.get(section)
        if isinstance(section_data, dict):
            flat.update(section_data)

    if isinstance(payload.get("imaging"), dict):
        flat["imaging_data"] = payload.get("imaging")

    return {k: v for k, v in flat.items() if v is not None}


def build_imaging_data(imaging: Optional[Dict[str, Any]]) -> Optional[Dict[str, Any]]:
    if not imaging or not isinstance(imaging, dict):
        return None

    imaging_data: Dict[str, Any] = {}
    if imaging.get("file_path"):
        imaging_data["file_path"] = imaging.get("file_path")
    if imaging.get("metadata"):
        imaging_data["metadata"] = imaging.get("metadata")
    if imaging.get("image_array") is not None:
        imaging_data["image_array"] = imaging.get("image_array")

    return imaging_data or None
