# API Documentation

## Base URL

- Local: `http://127.0.0.1:8000`
- Container: `http://quantum-accelerated-api:8000` (within compose network)

## Authentication

All protected endpoints require the `X-API-Key` header with a valid API key.

**Default Keys (Development Only):**
- `dev-key-123`
- `research-key-456`
- `admin-key-789`

For production, replace hardcoded keys in `api/auth.py` with environment-based secrets management.

## Endpoints

### Health Check

```
GET /health
```

Returns service status.

**Response:**

```json
{
  "status": "ok"
}
```

### Material Property Prediction

```
POST /v1/predict
```

Accepts molecular structure input and returns material property prediction.

**Headers:**

```
X-API-Key: <valid-api-key>
Content-Type: application/json
```

**Request Body:**

```json
{
  "smiles": "C1=CC=CC=C1",
  "cif_data": null,
  "target_property": "bandgap"
}
```

- `smiles` (string, optional): SMILES representation of molecule.
- `cif_data` (string, optional): Raw CIF crystallographic data.
- `target_property` (string, required): One of:
  - `bandgap`
  - `catalytic_activity`
  - `formation_energy`
  - `stability_index`

**Note:** Exactly one of `smiles` or `cif_data` must be provided.

**Response (200 OK):**

```json
{
  "prediction_value": 3.4053,
  "confidence_score": 0.6408,
  "compute_time_ms": 17
}
```

- `prediction_value` (float): Predicted material property.
- `confidence_score` (float): Confidence in prediction (0.0–1.0).
- `compute_time_ms` (int): Server-side compute time in milliseconds.

**Error Responses:**

- `400 Bad Request`: Invalid SMILES, missing structure, or other validation error.
- `401 Unauthorized`: Missing or invalid API key.
- `422 Unprocessable Content`: Malformed JSON payload.
- `500 Internal Server Error`: Unexpected inference failure.

## Interactive Documentation

When running locally, visit:

```
http://127.0.0.1:8000/docs
```

for interactive Swagger UI and endpoint testing.
