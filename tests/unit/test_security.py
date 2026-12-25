import pytest
from fastapi import HTTPException

from app.api.security import require_anpr_auth
from app.config import get_settings


def test_anpr_auth_requires_secret_in_prod(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("APP_ENV", "prod")
    monkeypatch.setenv("MANA_BACKEND_WEBHOOK_URL", "http://localhost:8081/webhook")
    monkeypatch.setenv("MANA_BACKEND_API_KEY", "dummy-webhook-key")
    monkeypatch.delenv("SERVICE_API_KEY", raising=False)
    try:
        with pytest.raises(HTTPException) as exc:
            require_anpr_auth()
        assert exc.value.status_code == 503
    finally:
        get_settings.cache_clear()


def test_anpr_auth_enforces_matching_key(monkeypatch):
    get_settings.cache_clear()
    monkeypatch.setenv("APP_ENV", "dev")
    monkeypatch.setenv("MANA_BACKEND_WEBHOOK_URL", "http://localhost:8081/webhook")
    monkeypatch.setenv("MANA_BACKEND_API_KEY", "dummy-webhook-key")
    monkeypatch.setenv("SERVICE_API_KEY", "test-anpr-key")
    try:
        with pytest.raises(HTTPException) as exc:
            require_anpr_auth(x_api_key="wrong")
        assert exc.value.status_code == 401

        require_anpr_auth(x_api_key="test-anpr-key")
        require_anpr_auth(authorization="Bearer test-anpr-key")
    finally:
        get_settings.cache_clear()
