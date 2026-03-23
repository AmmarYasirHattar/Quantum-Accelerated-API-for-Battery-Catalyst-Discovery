"""API routes for material property inference."""

from time import perf_counter

from fastapi import APIRouter, HTTPException, Security, status

from api.auth import require_api_key
from api.schemas import MaterialInferenceRequest, MaterialInferenceResponse
from services.qml_engine import InferenceEngine

router = APIRouter(prefix="/v1", tags=["inference"])
engine = InferenceEngine()


@router.post(
    "/predict",
    response_model=MaterialInferenceResponse,
    status_code=status.HTTP_200_OK,
)
async def predict_material_property(
    payload: MaterialInferenceRequest,
    _: str = Security(require_api_key),
) -> MaterialInferenceResponse:
    """Run the mock hybrid QML inference pipeline and return prediction metadata."""
    start = perf_counter()

    try:
        prediction = engine.predict_property(
            smiles=payload.smiles,
            cif_data=payload.cif_data,
            target_property=payload.target_property,
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(exc)) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Inference engine failed unexpectedly.",
        ) from exc

    elapsed_ms = int((perf_counter() - start) * 1000)
    confidence = engine.estimate_confidence(prediction)

    return MaterialInferenceResponse(
        prediction_value=prediction,
        confidence_score=confidence,
        compute_time_ms=elapsed_ms,
    )
