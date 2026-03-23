# Architecture & Codebase Overview

## High-Level Design

```
Client Request
    ↓
FastAPI Server (main.py)
    ↓
Authentication Middleware (api/auth.py)
    ↓
Request Validation (api/schemas.py)
    ↓
Route Handler (api/routes.py)
    ↓
Inference Engine (services/qml_engine.py)
    ├─ Classical GNN (Torch)
    ├─ Quantum Circuit (PennyLane)
    └─ Mock Fallback (Pure Python)
    ↓
Response Schema (api/schemas.py)
    ↓
JSON Response
```

## Project Structure

```
api/                          # API layer
├── __init__.py
├── auth.py                   # API key validation
├── routes.py                 # FastAPI router for /v1/predict
└── schemas.py                # Pydantic request/response models

services/                      # ML/inference layer
├── __init__.py
└── qml_engine.py             # Hybrid Torch + PennyLane mock pipeline

models/                        # Database models (future use)
├── __init__.py
└── ...

tests/                         # Test suites
├── __init__.py
├── test_api.py               # Unit tests for endpoints
└── test_container_smoke.py   # Integration tests against live service

main.py                        # FastAPI application entrypoint
requirements.txt               # Python dependencies
Dockerfile                     # Container image definition
docker-compose.yml             # Local compose orchestration
pytest.ini                     # Pytest configuration
Makefile                       # Developer automation commands
.github/workflows/ci.yml       # GitHub Actions CI/CD workflow
```

## Key Components

### 1. `main.py` - Application Entrypoint

- Creates FastAPI app instance
- Includes health `/health` endpoint
- Mounts the v1 inference router

### 2. `api/schemas.py` - Request/Response Validation

- `MaterialInferenceRequest`: Accepts SMILES or CIF data + target property
- `MaterialInferenceResponse`: Returns prediction, confidence, compute time
- Uses Pydantic for automatic validation and OpenAPI schema generation

### 3. `api/auth.py` - Authentication Middleware

- `require_api_key`: FastAPI dependency that validates `X-API-Key` header
- Hardcoded key list for MVP (replace with env/secrets in production)
- Returns 401 Unauthorized if key is invalid/missing

### 4. `api/routes.py` - Endpoint Implementation

- `POST /v1/predict`: Main inference endpoint
- Injects `InferenceEngine` dependency
- Handles errors (ValueError → 400, generic → 500)
- Times inference and returns structured response

### 5. `services/qml_engine.py` - Inference Pipeline

Contains three main classes/functions:

#### `ClassicalGNN` (Torch or Fallback)

- If Torch available: PyTorch `nn.Module` with two linear layers
- Else: Pure Python fallback that averages feature subsets
- Takes 8D feature vector → outputs 2D latent embedding

#### `quantum_circuit` (PennyLane or Fallback)

- If PennyLane + Torch available: QNode with angle embedding + entangler layers
- Else: Pure Python fallback using trigonometric functions
- Takes 2D latent → outputs scalar expectation value

#### `InferenceEngine`

- Initializes classical + quantum models
- `predict_property()`: Main inference method
  1. Validates SMILES or CIF input
  2. Converts structure text → 8D numerical feature vector (hash-based)
  3. Passes through classical GNN → 2D latent
  4. Passes through quantum circuit → scalar output
  5. Scales output by property-specific factors
- `estimate_confidence()`: Derives confidence from prediction magnitude

### 6. Tests

#### `test_api.py` - Unit Tests

- Test successful prediction with valid auth
- Test 401 Unauthorized with invalid auth
- Test 422 validation error with malformed payload
- Uses FastAPI `TestClient` for in-process testing

#### `test_container_smoke.py` - Integration Tests

- Same test cases but against live HTTP service
- Requires running container (auto-skips otherwise)
- Uses `httpx` for real HTTP calls
- Tests full request-response pipeline

## Data Flow Example

**User Request:**

```bash
curl -X POST http://127.0.0.1:8000/v1/predict \
  -H "X-API-Key: dev-key-123" \
  -H "Content-Type: application/json" \
  -d '{"smiles":"C1=CC=CC=C1","target_property":"bandgap"}'
```

**Processing Steps:**

1. FastAPI parses JSON → `MaterialInferenceRequest` (Pydantic validates)
2. Route handler calls `require_api_key(...)` → validates header
3. Calls `engine.predict_property(smiles=..., target_property=...)`
4. Engine featurizes SMILES → 8D vector via SHA256 hash
5. Classical GNN processes 8D → 2D latent
6. Quantum circuit processes 2D with PauliZ measurement → scalar
7. Scales by property factor (bandgap: 3.5)
8. Estimates confidence from prediction magnitude
9. Returns `MaterialInferenceResponse` as JSON

**Response:**

```json
{
  "prediction_value": 3.4053,
  "confidence_score": 0.6408,
  "compute_time_ms": 17
}
```

## Dependency Management

- **Core Web**: FastAPI, Starlette, Uvicorn
- **Validation**: Pydantic
- **ML (optional)**: Torch, PennyLane
- **Testing**: pytest, httpx
- **Database (future)**: SQLAlchemy

The codebase gracefully degrades when Torch/PennyLane are unavailable, so the API always runs even in lightweight environments.

## Extension Points

### Add New Properties

Edit `services/qml_engine.py`:

```python
self.property_scale = {
    "my_new_property": 2.5,  # Add here
    ...
}
```

### Add Input Validation

Update `api/schemas.py` to add fields to `MaterialInferenceRequest`.

### Add Endpoints

Create new routes in `api/routes.py` and include in the router.

### Integrate Real Models

Replace mock inference in `InferenceEngine` with:

```python
import torch
model = torch.load("trained_model.pt")
output = model(features)
```

### Add Database

1. Initialize SQLAlchemy session in `main.py`
2. Define models in `models/`
3. Use session in route handlers to persist predictions
