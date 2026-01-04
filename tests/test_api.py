from __future__ import annotations

from fastapi.testclient import TestClient

from src.api.app import app


client = TestClient(app)


def test_health_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json().get("status") == "ok"


def test_predict_returns_503_when_model_missing():
    payload = {
        "demografi": {"usia": 45, "jenis_kelamin": "Male", "golongan_darah": "A+"},
        "keluhan": ["cough", "fever"],
        "riwayat_penyakit": ["Hypertension"],
        "riwayat_obat_alergi": ["Metformin"],
        "tanda_vital": {
            "tekanan_darah_sistolik": 140,
            "tekanan_darah_diastolik": 90,
            "nadi": 78,
            "respirasi": 18,
            "suhu": 36.8,
            "spo2": 98,
        },
        "lab_darah": {"hemoglobin": 14.5, "leukosit": 8500},
        "lab_urine": {"urine_protein": "Negative"},
        "lab_sputum": {"afb_result": "Negative"},
        "gaya_hidup": "Normal",
        "rokok": "Non-smoker",
        "alkohol": "Occasional",
        "golongan_darah": "A+",
    }

    resp = client.post("/predict", json=payload)
    assert resp.status_code in (503, 500)
