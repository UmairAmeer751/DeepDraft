import json
from contextlib import contextmanager

from app.api.routes_generation import get_llm_provider
from app.main import app
from app.services.llm.mock_provider import MockProvider


class ScriptedProvider:
    name = "mock"
    model = "scripted"

    def __init__(self, responses: list[str]) -> None:
        self._responses = list(responses)
        self.prompts: list[str] = []

    def generate(self, prompt: str, response_schema: dict | None = None) -> str:
        self.prompts.append(prompt)
        return self._responses.pop(0)


@contextmanager
def _override_provider(provider):
    app.dependency_overrides[get_llm_provider] = lambda: provider
    try:
        yield provider
    finally:
        app.dependency_overrides.pop(get_llm_provider, None)


def _create_campaign(client) -> int:
    brand_resp = client.post(
        "/api/brands",
        json={
            "name": "Test Cafe (fictional demo)",
            "industry": "Food",
            "audience": "Students",
            "tone": ["warm"],
            "language_preference": "en",
            "prohibited_phrases": ["cheapest"],
            "example_posts": [{"platform": "x", "text": "Chai time!"}],
        },
    )
    assert brand_resp.status_code in (200, 201)
    brand_id = brand_resp.json()["id"]

    camp_resp = client.post(
        "/api/campaigns",
        json={
            "brand_id": brand_id,
            "topic": "Winter menu",
            "objective": "awareness",
            "key_message": "New winter drinks from 1 Dec",
            "cta": "Visit any branch this weekend",
            "platforms": ["linkedin", "instagram", "x"],
            "language_mode": "en",
        },
    )
    assert camp_resp.status_code in (200, 201)
    return camp_resp.json()["id"]


def test_generate_success_with_mock_provider(client, db_session):
    campaign_id = _create_campaign(client)
    with _override_provider(MockProvider()):
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "success"
    assert data["provider"] == "mock"
    assert data["prompt_version"] == "generate_v1"

    posts = data["posts"]
    assert [p["platform"] for p in posts] == ["linkedin", "instagram", "x"]
    expected_rules = {
        "not_empty",
        "max_chars",
        "hashtag_count",
        "no_prohibited_phrase",
        "cta_present",
    }
    for post in posts:
        assert post["publish_status"] == "draft"
        assert post["score"]["status"] == "experimental" and len(post["score"]["dimensions"]) == 5
        check_rules = {c["rule"] for c in post["format_checks"]}
        assert expected_rules.issubset(check_rules)

    camp_resp = client.get(f"/api/campaigns/{campaign_id}")
    assert camp_resp.status_code == 200
    runs = camp_resp.json()["runs"]
    assert len(runs) == 1
    assert len(camp_resp.json()["latest_run"]["posts"]) == 3


def test_generate_urdu_override(client, db_session):
    campaign_id = _create_campaign(client)
    with _override_provider(MockProvider()):
        resp = client.post(
            f"/api/campaigns/{campaign_id}/generate",
            json={"language_mode": "ur"},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert data["language_mode"] == "ur"
    for post in data["posts"]:
        assert any("\u0600" <= ch <= "\u06ff" for ch in post["text"])


def test_generate_timeout_persists_failed_run(client, db_session):
    campaign_id = _create_campaign(client)
    with _override_provider(MockProvider("timeout")):
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")

    assert resp.status_code == 502
    assert resp.json()["detail"]["code"] == "timeout"

    camp_resp = client.get(f"/api/campaigns/{campaign_id}")
    assert camp_resp.status_code == 200
    runs = camp_resp.json()["runs"]
    assert len(runs) == 1
    assert runs[0]["status"] == "failed"
    assert camp_resp.json()["latest_run"]["error"]["code"] == "timeout"


def test_generate_invalid_response(client, db_session):
    campaign_id = _create_campaign(client)
    with _override_provider(MockProvider("invalid_response")):
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")

    assert resp.status_code == 502
    assert resp.json()["detail"]["code"] == "invalid_response"


def test_generate_not_found_and_validation_error(client, db_session):
    with _override_provider(MockProvider()):
        not_found = client.post("/api/campaigns/999999/generate")
        assert not_found.status_code == 404
        assert not_found.json()["detail"]["code"] == "not_found"

        campaign_id = _create_campaign(client)
        bad_mode = client.post(
            f"/api/campaigns/{campaign_id}/generate",
            json={"language_mode": "fr"},
        )
        assert bad_mode.status_code == 422


def test_generate_retry_fixes_failed_x_post(client, db_session):
    campaign_id = _create_campaign(client)
    first = json.dumps(
        {
            "posts": [
                {
                    "platform": "linkedin",
                    "text": "Warm winter drinks are here. Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                },
                {
                    "platform": "instagram",
                    "text": "Sip into winter! Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                },
                {
                    "platform": "x",
                    "text": "x" * 300,
                    "hashtags": [],
                },
            ]
        }
    )
    second = json.dumps(
        {
            "posts": [
                {
                    "platform": "x",
                    "text": "New winter drinks from 1 Dec! Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                }
            ]
        }
    )
    provider = ScriptedProvider([first, second])
    with _override_provider(provider):
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "success"
    assert len(provider.prompts) == 2
    assert "PLATFORMS: x" in provider.prompts[1]
    assert "max_chars" in provider.prompts[1]


def test_generate_retry_still_fails_marks_partial(client, db_session):
    campaign_id = _create_campaign(client)
    first = json.dumps(
        {
            "posts": [
                {
                    "platform": "linkedin",
                    "text": "Warm winter drinks. Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                },
                {
                    "platform": "instagram",
                    "text": "Sip into winter! Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                },
                {
                    "platform": "x",
                    "text": "x" * 300,
                    "hashtags": [],
                },
            ]
        }
    )
    second = json.dumps(
        {
            "posts": [
                {
                    "platform": "x",
                    "text": "y" * 300,
                    "hashtags": [],
                }
            ]
        }
    )
    with _override_provider(ScriptedProvider([first, second])):
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "partial"
    x_post = next(p for p in data["posts"] if p["platform"] == "x")
    x_checks = {c["rule"]: c for c in x_post["format_checks"]}
    assert x_checks["max_chars"]["passed"] is False


def test_generate_missing_platform_marks_partial(client, db_session):
    campaign_id = _create_campaign(client)
    without_x = json.dumps(
        {
            "posts": [
                {
                    "platform": "linkedin",
                    "text": "Warm winter drinks. Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                },
                {
                    "platform": "instagram",
                    "text": "Sip into winter! Visit any branch this weekend.",
                    "hashtags": ["#WinterMenu"],
                },
            ]
        }
    )
    retry_still_without_x = json.dumps({"posts": []})
    with _override_provider(ScriptedProvider([without_x, retry_still_without_x])):
        resp = client.post(f"/api/campaigns/{campaign_id}/generate")

    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "partial"
    assert len(data["posts"]) == 2
    assert [p["platform"] for p in data["posts"]] == ["linkedin", "instagram"]
