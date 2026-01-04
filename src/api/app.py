from __future__ import annotations

from typing import Dict

from fastapi import FastAPI

from src.api.routes.core_routes import router as core_router
from src.api.routes.enrichment_routes import router as enrichment_router
from src.api.routes.imaging_routes import router as imaging_router
from src.api.routes.reasoning_routes import router as reasoning_router
from src.api.routes.safety_routes import router as safety_router


app = FastAPI(
    title="Alcortex AXO1O API",
    version="0.1.0",
    description="Offline / Local API layer for Alcortex AXO1O (Governed Hybrid Neuro-Symbolic Medical AI, Level 5).",
)


@app.get("/health")
def health() -> Dict[str, str]:
    return {"status": "ok"}


app.include_router(core_router)
app.include_router(reasoning_router)
app.include_router(enrichment_router)
app.include_router(safety_router)
app.include_router(imaging_router)
