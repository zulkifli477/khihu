from __future__ import annotations

from typing import Dict

from fastapi import APIRouter


router = APIRouter(prefix="/imaging", tags=["imaging"])


@router.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "module": "imaging_readiness"}
