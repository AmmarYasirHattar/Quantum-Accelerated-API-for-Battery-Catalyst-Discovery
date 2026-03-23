# Deployment Guide

## Local Development

See [README.md](README.md) for local setup.

## Container Deployment

### Docker Compose (Recommended for development/testing)

```bash
docker compose up --build -d
```

Service listens on `http://127.0.0.1:8000`.

### Docker (Manual)

```bash
docker build -t quantum-api:latest .
docker run -p 8000:8000 quantum-api:latest
```

## Production Considerations

### 1. Replace Hardcoded API Keys

**Current:** Keys are hardcoded in `api/auth.py`.

**Production:** Use environment variables or secrets manager:

```python
# api/auth.py pseudocode
import os
VALID_API_KEYS = os.getenv("API_KEYS", "").split(",")
```

Then set via environment:

```bash
export API_KEYS="key1,key2,key3"
```

### 2. Configure CORS (if needed)

Add CORS middleware in `main.py`:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://your-frontend-domain.com"],
    allow_credentials=True,
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)
```

### 3. TLS/HTTPS

Use a reverse proxy (nginx, Cloudflare, etc.) to terminate TLS and forward to the API on `localhost:8000`.

### 4. Request Logging & Monitoring

Add middleware for structured logging:

```python
import logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
```

For production observability, integrate with:
- DataDog
- New Relic
- Prometheus + Grafana
- ELK Stack

### 5. Rate Limiting

Consider adding rate limiting middleware to prevent abuse:

```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
```

### 6. Database Persistence

SQLAlchemy is included in `requirements.txt` but not yet integrated. To add persistent inference caching:

1. Update `main.py` to initialize a database session.
2. Add models in `models/` for caching prediction results.
3. Update `api/routes.py` to check cache before inference.

### 7. Load Testing

Use `locust` or `k6` to validate production capacity:

```bash
pip install locust
locust -f locustfile.py --host=http://127.0.0.1:8000
```

### 8. ML Model Serving Optimization

Current inference pipeline is mock. To replace with production models:

1. Serialize trained models (e.g., `.pt` for Torch).
2. Load in `InferenceEngine.__init__()`.
3. Consider GPU acceleration or quantization for latency reduction.
4. Profile compute time and adjust container/orchestration resources.

### 9. Container Orchestration

For scalability beyond single Docker:

- **Kubernetes**: Use Helm charts for deployment.
- **AWS ECS/Fargate**: Container-as-a-service with auto-scaling.
- **Google Cloud Run**: Serverless container platform.

### 10. Health Checks & Graceful Shutdown

Kubernetes/orchestrators rely on health endpoints:

```yaml
# Example Kubernetes probe
readinessProbe:
  httpGet:
    path: /health
    port: 8000
  initialDelaySeconds: 5
  periodSeconds: 10
```

## Environment Variables

See `.env.example` for configurable parameters.

## CI/CD Integration

GitHub Actions workflow at `.github/workflows/ci.yml` runs on every push:

- Unit tests
- Container build
- Smoke tests

To integrate with additional platforms:

1. **GitLab CI**: Add `.gitlab-ci.yml`
2. **Jenkins**: Create Jenkinsfile
3. **CircleCI**: Add `.circleci/config.yml`

## Scaling

### Horizontal Scaling (Multiple Instances)

Use a load balancer (nginx, HAProxy, cloud LB) to distribute traffic:

```
Client → LB → API Instance 1
           → API Instance 2
           → API Instance 3
```

### Vertical Scaling (More Resources)

Increase container CPU/memory:

```bash
docker run -p 8000:8000 \
  --cpus 2.0 \
  --memory 4g \
  quantum-api:latest
```

Or in Kubernetes:

```yaml
resources:
  requests:
    cpu: 500m
    memory: 512Mi
  limits:
    cpu: 2000m
    memory: 4Gi
```

## Troubleshooting

### Container Won't Start

Check logs:

```bash
docker compose logs quantum-api
```

### API Returns 500 on Some Requests

Verify inference engine hasn't crashed due to invalid input. Add detailed error logging in `api/routes.py`.

### Slow Prediction Times

Profile the `InferenceEngine.predict_property()` method. Consider:
- GPU acceleration
- Model quantization
- Batch processing
