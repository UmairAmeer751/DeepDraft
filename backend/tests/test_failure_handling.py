from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError

from app.api.routes_generation import get_llm_provider
from app.core.config import settings
from app.core.db import get_db
from app.main import app
from app.services.llm.factory import get_provider


def _create_brand_and_campaign(client: TestClient) -> tuple[int, int]:
    brand_resp = client.post(
        "/api/brands",
        json={
            "name": "Fail Cafe (fictional demo)",
            "industry": "Food",
            "audience": "Students",
            "language_preference": "en",
        },
    )
    assert brand_resp.status_code in (200, 201)
    brand_id = brand_resp.json()["id"]

    campaign_resp = client.post(
        "/api/campaigns",
        json={
            "brand_id": brand_id,
            "topic": "T",
            "objective": "awareness",
            "key_message": "New drinks",
            "platforms": ["x"],
            "language_mode": "en",
        },
    )
    assert campaign_resp.status_code in (200, 201)
    campaign_id = campaign_resp.json()["id"]
    return brand_id, campaign_id


def test_missing_api_key_returns_502_auth_failed_and_persists_run(client, monkeypatch):
    _, campaign_id = _create_brand_and_campaign(client)
    monkeypatch.setattr(settings, "LLM_PROVIDER", "gemini")
    monkeypatch.setattr(settings, "LLM_API_KEY", "")
    monkeypatch.setattr(settings, "LLM_MODEL", "m")

    resp = client.post(f"/api/campaigns/{campaign_id}/generate")
    assert resp.status_code == 502
    assert resp.json()["detail"]["code"] == "auth_failed"

    campaign_resp = client.get(f"/api/campaigns/{campaign_id}")
    assert campaign_resp.status_code == 200
    assert campaign_resp.json()["runs"][0]["status"] == "failed"


def test_unknown_provider_returns_502_unavailable(client, monkeypatch):
    _, campaign_id = _create_brand_and_campaign(client)
    monkeypatch.setattr(settings, "LLM_PROVIDER", "banana")

    resp = client.post(f"/api/campaigns/{campaign_id}/generate")
    assert resp.status_code == 502
    assert resp.json()["detail"]["code"] == "unavailable"


def test_unexpected_provider_exception_is_sanitized_and_persisted(client):
    _, campaign_id = _create_brand_and_campaign(client)

    class _BoomProvider:
        name = "mock"
        model = "boom"

        def generate(self, prompt: str, response_schema: dict | None = None) -> str:
            raise RuntimeError("secret-token-123")

    app.dependency_overrides[get_llm_provider] = lambda: _BoomProvider()
    try:
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")
    finally:
        app.dependency_overrides.pop(get_llm_provider, None)

    assert resp.status_code == 502
    detail = resp.json()["detail"]
    assert detail["code"] == "unavailable"
    assert "secret-token-123" not in detail["message"]

    campaign_resp = client.get(f"/api/campaigns/{campaign_id}")
    assert campaign_resp.status_code == 200
    assert campaign_resp.json()["runs"][0]["status"] == "failed"


def test_brand_without_examples_uses_zero_style_similarity(client, monkeypatch):
    _, campaign_id = _create_brand_and_campaign(client)
    monkeypatch.setattr(settings, "LLM_PROVIDER", "mock")

    app.dependency_overrides[get_llm_provider] = lambda: get_provider()
    try:
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")
    finally:
        app.dependency_overrides.pop(get_llm_provider, None)

    assert resp.status_code == 200
    posts = resp.json()["posts"]
    assert len(posts) == 1
    dims = {d["name"]: d for d in posts[0]["score"]["dimensions"]}
    assert dims["style_similarity"]["score"] == 0
    assert dims["style_similarity"]["explanation"] == "No brand examples to compare"


def test_unhandled_and_operational_errors_return_structured_json():
    error_client = TestClient(app, raise_server_exceptions=False)

    def _raise_runtime():
        raise RuntimeError("boom")

    def _raise_operational():
        raise OperationalError("SELECT 1", {}, Exception("down"))

    try:
        app.dependency_overrides[get_db] = _raise_runtime
        resp_500 = error_client.get("/api/brands")
        assert resp_500.status_code == 500
        assert resp_500.json()["detail"]["code"] == "internal_error"

        app.dependency_overrides[get_db] = _raise_operational
        resp_503 = error_client.get("/api/brands")
        assert resp_503.status_code == 503
        assert resp_503.json()["detail"]["code"] == "database_unavailable"
    finally:
        app.dependency_overrides.clear()
