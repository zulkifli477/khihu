from __future__ import annotations

from typing import Dict

from fastapi import APIRouter


router = APIRouter(prefix="/enrichment", tags=["enrichment"])


@router.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok", "module": "output_enrichment"}
