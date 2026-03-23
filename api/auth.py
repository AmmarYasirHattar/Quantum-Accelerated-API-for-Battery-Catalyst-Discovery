"""Authentication dependencies for securing API endpoints."""

from fastapi import HTTPException, Security, status
from fastapi.security import APIKeyHeader

API_KEY_HEADER = APIKeyHeader(name="X-API-Key", auto_error=False)
VALID_API_KEYS = {
    "dev-key-123",
    "research-key-456",
    "admin-key-789",
}


async def require_api_key(api_key: str | None = Security(API_KEY_HEADER)) -> str:
    """Validate the caller-provided API key from the request header."""
    if api_key is None or api_key not in VALID_API_KEYS:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing API key.",
        )
    return api_key
