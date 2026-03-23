"""Application entrypoint for the Quantum-Accelerated materials inference API."""

from fastapi import FastAPI

from api.routes import router as inference_router

app = FastAPI(
    title="Quantum-Accelerated API for Battery & Catalyst Discovery",
    version="0.1.0",
)

app.include_router(inference_router)


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    """Return a simple health response for readiness/liveness checks."""
    return {"status": "ok"}
