# Quantum-Accelerated API for Battery & Catalyst Discovery

Headless FastAPI backend that accepts molecular structure inputs (`SMILES` or `CIF`) and returns mock material property predictions from a hybrid Quantum-Classical ML pipeline.

## Features

- FastAPI inference endpoint: `POST /v1/predict`
- API key authentication via `X-API-Key`
- Pydantic request/response validation
- Mock hybrid inference pipeline with Torch + PennyLane support
- Graceful fallback path when heavy ML libraries are unavailable
- Unit tests and container smoke tests with `pytest`
- Docker and Docker Compose support
- GitHub Actions CI for unit + container smoke checks

## Tech Stack

- Python 3.10+ (validated on 3.13)
- FastAPI
- Uvicorn
- PyTorch
- PennyLane
- SQLAlchemy
- pytest
- Docker

## Project Structure

```text
api/
  auth.py
  routes.py
  schemas.py
models/
services/
  qml_engine.py
tests/
  test_api.py
  test_container_smoke.py
main.py
requirements.txt
Dockerfile
docker-compose.yml
```

## Local Development

### 1. Install dependencies

```bash
/usr/bin/python -m pip install -r requirements.txt
```

If your host uses Python 3.13 and regular `torch` install pulls huge CUDA wheels, use CPU-only Torch:

```bash
/usr/bin/python -m pip install --index-url https://download.pytorch.org/whl/cpu torch==2.10.0
/usr/bin/python -m pip install "pennylane>=0.40,<0.44"
```

### 2. Run API locally

```bash
/usr/bin/python -m uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

### 3. Health check

```bash
curl -sS http://127.0.0.1:8000/health
```

Expected:

```json
{"status":"ok"}
```

## Authentication

Protected endpoints require `X-API-Key` header.

Default valid keys in `api/auth.py`:

- `dev-key-123`
- `research-key-456`
- `admin-key-789`

## API Usage

### Predict material property

```bash
curl -sS -X POST http://127.0.0.1:8000/v1/predict \
  -H "Content-Type: application/json" \
  -H "X-API-Key: dev-key-123" \
  -d '{"smiles":"C1=CC=CC=C1","target_property":"bandgap"}'
```

Example response:

```json
{
  "prediction_value": 3.4053,
  "confidence_score": 0.6408,
  "compute_time_ms": 17
}
```

## Testing

### Unit/API tests

```bash
/usr/bin/python -m pytest -q tests/test_api.py
```

### Container smoke tests (requires running service)

```bash
/usr/bin/python -m pytest -q -m container_smoke tests/test_container_smoke.py
```

### Run all tests

```bash
/usr/bin/python -m pytest -q
```

## Docker

### Build and run

```bash
docker compose up --build -d
```

### Smoke test container

```bash
curl -sS http://127.0.0.1:8000/health
```

### Stop

```bash
docker compose down -v
```

## CI

Workflow: `.github/workflows/ci.yml`

Jobs:

- `unit-tests`: runs `tests/test_api.py`
- `container-smoke`: builds container and runs `tests/test_container_smoke.py`

## Troubleshooting

### Docker Hub DNS timeout during build

If Docker daemon cannot resolve Docker Hub while host can, configure daemon DNS:

```bash
sudo mkdir -p /etc/docker
sudo tee /etc/docker/daemon.json >/dev/null <<'EOF'
{
  "dns": ["1.1.1.1", "8.8.8.8"]
}
EOF
sudo systemctl daemon-reload
sudo systemctl restart docker
```
