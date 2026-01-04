from __future__ import annotations

from typing import Dict

from fastapi import APIRouter


router = APIRouter(prefix="/reasoning", tags=["reasoning"])


@router.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "module": "clinical_reasoning"}
