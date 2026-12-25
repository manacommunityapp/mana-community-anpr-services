from hmac import compare_digest
from typing import Annotated
from fastapi import Header, HTTPException, status
from app.config import get_settings


def require_anpr_auth(
    authorization: Annotated[str | None, Header()] = None,
    x_api_key: Annotated[str | None, Header()] = None,
) -> None:
    """Enforces API key or bearer auth on ANPR endpoints."""
    settings = get_settings()
    configured = (getattr(settings, "service_api_key", "") or "").strip()
    is_prod = settings.app_env.lower() in {"prod", "production", "staging"}

    if is_prod and not configured:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="ANPR service API key is not configured.",
        )

    if not configured:
        return

    token = ""
    if x_api_key:
        token = x_api_key.strip()
    elif authorization and authorization.lower().startswith("bearer "):
        token = authorization[7:].strip()

    if not token or not compare_digest(token, configured):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or missing ANPR credentials.",
        )
