"""Integration smoke tests against a running containerized API service."""

from __future__ import annotations

import os

import httpx
import pytest

BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")
VALID_API_KEY = os.getenv("API_KEY", "dev-key-123")

pytestmark = pytest.mark.container_smoke


@pytest.fixture(scope="module", autouse=True)
def require_live_service() -> None:
    """Skip this suite when the containerized API service is not reachable."""
    try:
        response = httpx.get(f"{BASE_URL}/health", timeout=3.0)
    except httpx.HTTPError as exc:
        pytest.skip(f"Container smoke tests skipped: service is unreachable ({exc})")

    if response.status_code != 200:
        pytest.skip(
            "Container smoke tests skipped: health endpoint did not return 200"
        )


def test_health_endpoint_live_service() -> None:
    """The live service should respond healthy on the health endpoint."""
    response = httpx.get(f"{BASE_URL}/health", timeout=10.0)

    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_predict_endpoint_live_service_success() -> None:
    """A valid API key and payload should produce a prediction."""
    response = httpx.post(
        f"{BASE_URL}/v1/predict",
        headers={"X-API-Key": VALID_API_KEY},
        json={"smiles": "C1=CC=CC=C1", "target_property": "bandgap"},
        timeout=20.0,
    )

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload["prediction_value"], float)
    assert 0.0 <= payload["confidence_score"] <= 1.0
    assert isinstance(payload["compute_time_ms"], int)


def test_predict_endpoint_live_service_invalid_api_key() -> None:
    """Invalid API key should be rejected by the live service."""
    response = httpx.post(
        f"{BASE_URL}/v1/predict",
        headers={"X-API-Key": "invalid-key"},
        json={"smiles": "CCO", "target_property": "catalytic_activity"},
        timeout=20.0,
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API key."


def test_predict_endpoint_live_service_malformed_payload() -> None:
    """Malformed payload should trigger validation error on live service."""
    response = httpx.post(
        f"{BASE_URL}/v1/predict",
        headers={"X-API-Key": VALID_API_KEY},
        json={"target_property": "bandgap"},
        timeout=20.0,
    )

    assert response.status_code == 422
