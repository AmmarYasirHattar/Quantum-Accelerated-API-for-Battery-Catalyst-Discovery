"""Endpoint tests for prediction and authentication flows."""

from fastapi.testclient import TestClient

from main import app

client = TestClient(app)
VALID_API_KEY = "dev-key-123"


def test_predict_success_with_valid_smiles_and_api_key() -> None:
    """A valid key and valid payload should return a prediction response."""
    response = client.post(
        "/v1/predict",
        headers={"X-API-Key": VALID_API_KEY},
        json={"smiles": "C1=CC=CC=C1", "target_property": "bandgap"},
    )

    assert response.status_code == 200
    payload = response.json()
    assert isinstance(payload["prediction_value"], float)
    assert 0.0 <= payload["confidence_score"] <= 1.0
    assert isinstance(payload["compute_time_ms"], int)


def test_predict_fails_with_invalid_api_key() -> None:
    """Requests with an invalid key should be rejected as unauthorized."""
    response = client.post(
        "/v1/predict",
        headers={"X-API-Key": "invalid-key"},
        json={"smiles": "CCO", "target_property": "catalytic_activity"},
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid or missing API key."


def test_predict_fails_with_malformed_payload() -> None:
    """Requests missing both smiles and cif_data should fail validation."""
    response = client.post(
        "/v1/predict",
        headers={"X-API-Key": VALID_API_KEY},
        json={"target_property": "bandgap"},
    )

    assert response.status_code == 422
