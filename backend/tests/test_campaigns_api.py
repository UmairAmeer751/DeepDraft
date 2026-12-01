from __future__ import annotations

from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy import inspect as sa_inspect
from sqlalchemy.orm import Session

from app.models.generation import Campaign, GeneratedPost, GenerationRun
from app.repositories import campaign_repo


def _create_brand(
    client: TestClient,
    name: str = "Chai Junction",
    example_posts: list[dict[str, str]] | None = None,
) -> int:
    payload: dict[str, object] = {
        "name": name,
        "industry": "Food & beverage",
        "audience": "Students in Lahore",
        "tone": ["warm", "playful"],
        "language_preference": "roman_ur",
        "guidelines": "Short sentences.",
        "prohibited_phrases": ["cheapest"],
        "example_posts": example_posts
        if example_posts is not None
        else [{"platform": "instagram", "text": "Barish aur chai!"}],
    }
    response = client.post("/api/brands", json=payload)
    assert response.status_code == 201
    return int(response.json()["id"])


def _sample_campaign_payload(brand_id: int, **overrides: object) -> dict[str, object]:
    payload: dict[str, object] = {
        "brand_id": brand_id,
        "topic": "Winter menu launch",
        "key_message": "New winter drinks from 1 Dec",
        "objective": "awareness",
        "audience": "University students",
        "cta": "Visit any branch this weekend",
        "platforms": ["linkedin", "instagram", "x"],
        "language_mode": "en",
    }
    payload.update(overrides)
    return payload


def test_create_campaign_returns_201_and_empty_runs(client: TestClient) -> None:
    brand_id = _create_brand(client, name="Chai Junction")
    payload = _sample_campaign_payload(brand_id)

    response = client.post("/api/campaigns", json=payload)

    assert response.status_code == 201
    data = response.json()
    assert isinstance(data["id"], int)
    assert data["brand_id"] == brand_id
    assert data["brand_name"] == "Chai Junction"
    assert data["topic"] == payload["topic"]
    assert data["key_message"] == payload["key_message"]
    assert data["objective"] == "awareness"
    assert data["audience"] == "University students"
    assert data["cta"] == "Visit any branch this weekend"
    assert data["platforms"] == ["linkedin", "instagram", "x"]
    assert data["language_mode"] == "en"
    assert "created_at" in data
    assert data["latest_run"] is None
    assert data["runs"] == []


def test_create_campaign_missing_brand_returns_404(client: TestClient) -> None:
    response = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(999999),
    )
    assert response.status_code == 404
    assert response.json() == {
        "detail": {"code": "not_found", "message": "Brand 999999 not found"}
    }


def test_create_campaign_validation_errors_return_422(client: TestClient) -> None:
    brand_id = _create_brand(client)

    bad_lang = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(brand_id, language_mode="fr"),
    )
    assert bad_lang.status_code == 422

    empty_platforms = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(brand_id, platforms=[]),
    )
    assert empty_platforms.status_code == 422

    dup_platforms = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(brand_id, platforms=["x", "x"]),
    )
    assert dup_platforms.status_code == 422

    bad_objective = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(brand_id, objective="virality"),
    )
    assert bad_objective.status_code == 422


def test_create_campaign_500_char_topic_roundtrips_unchanged(client: TestClient) -> None:
    brand_id = _create_brand(client)
    long_topic = "T" * 500

    created = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(brand_id, topic=long_topic),
    )
    assert created.status_code == 201
    campaign_id = created.json()["id"]
    assert created.json()["topic"] == long_topic

    fetched = client.get(f"/api/campaigns/{campaign_id}")
    assert fetched.status_code == 200
    assert fetched.json()["topic"] == long_topic


def test_create_campaign_omitted_audience_and_cta_return_empty_strings(
    client: TestClient,
    db_session: Session,
) -> None:
    brand_id = _create_brand(client)
    payload = _sample_campaign_payload(brand_id)
    del payload["audience"]
    del payload["cta"]

    created = client.post("/api/campaigns", json=payload)
    assert created.status_code == 201
    assert created.json()["audience"] == ""
    assert created.json()["cta"] == ""

    fetched = client.get(f"/api/campaigns/{created.json()['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["audience"] == ""
    assert fetched.json()["cta"] == ""

    null_fields_campaign = Campaign(
        brand_id=brand_id,
        topic="Null fields topic",
        objective="sales",
        audience=None,
        key_message="Buy today",
        cta=None,
        platforms=["x"],
        language_mode="en",
    )
    db_session.add(null_fields_campaign)
    db_session.commit()

    fetched_null = client.get(f"/api/campaigns/{null_fields_campaign.id}")
    assert fetched_null.status_code == 200
    assert fetched_null.json()["audience"] == ""
    assert fetched_null.json()["cta"] == ""


def test_list_campaigns_and_filter_by_brand_id(
    client: TestClient,
    db_session: Session,
) -> None:
    brand_a = _create_brand(client, name="Brand Alpha")
    brand_b = _create_brand(client, name="Brand Beta")

    c1 = client.post("/api/campaigns", json=_sample_campaign_payload(brand_a, topic="Topic A1"))
    c2 = client.post("/api/campaigns", json=_sample_campaign_payload(brand_b, topic="Topic B1"))
    c3 = client.post("/api/campaigns", json=_sample_campaign_payload(brand_a, topic="Topic A2"))
    assert c1.status_code == 201
    assert c2.status_code == 201
    assert c3.status_code == 201

    c1_id = c1.json()["id"]
    c2_id = c2.json()["id"]
    c3_id = c3.json()["id"]

    t0 = datetime(2026, 12, 1, 10, 0, tzinfo=timezone.utc)
    db_session.add_all(
        [
            GenerationRun(
                campaign_id=c1_id,
                language_mode="en",
                provider="gemini",
                model="gemini-test",
                prompt_version="generate_v1",
                status="failed",
                error_code="rate_limited",
                error_message="429",
                created_at=t0,
            ),
            GenerationRun(
                campaign_id=c1_id,
                language_mode="en",
                provider="gemini",
                model="gemini-test",
                prompt_version="generate_v1",
                status="success",
                created_at=t0 + timedelta(minutes=5),
            ),
        ]
    )
    db_session.commit()

    all_resp = client.get("/api/campaigns")
    assert all_resp.status_code == 200
    all_items = all_resp.json()
    ids = [item["id"] for item in all_items]
    assert ids == sorted(ids, reverse=True)
    assert ids.index(c3_id) < ids.index(c2_id) < ids.index(c1_id)

    by_id = {item["id"]: item for item in all_items}
    assert by_id[c1_id]["brand_name"] == "Brand Alpha"
    assert by_id[c1_id]["latest_run_status"] == "success"
    assert by_id[c2_id]["brand_name"] == "Brand Beta"
    assert by_id[c2_id]["latest_run_status"] is None
    assert set(by_id[c1_id].keys()) == {
        "id",
        "brand_id",
        "brand_name",
        "topic",
        "language_mode",
        "latest_run_status",
        "created_at",
    }

    filtered_resp = client.get(f"/api/campaigns?brand_id={brand_a}")
    assert filtered_resp.status_code == 200
    filtered_ids = [item["id"] for item in filtered_resp.json()]
    assert filtered_ids == [c3_id, c1_id]


def test_get_campaign_detail_runs_posts_urdu_error_and_run_id(
    client: TestClient,
    db_session: Session,
) -> None:
    brand_id = _create_brand(client, name="Urdu Brand")
    other_brand_id = _create_brand(client, name="Other Brand")

    created = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(brand_id, language_mode="ur"),
    )
    other_created = client.post(
        "/api/campaigns",
        json=_sample_campaign_payload(other_brand_id, topic="Other campaign"),
    )
    assert created.status_code == 201
    assert other_created.status_code == 201
    campaign_id = created.json()["id"]
    other_campaign_id = other_created.json()["id"]

    t0 = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    success_run = GenerationRun(
        campaign_id=campaign_id,
        language_mode="ur",
        provider="gemini",
        model="gemini-test",
        prompt_version="generate_v1",
        status="success",
        error_code=None,
        error_message=None,
        latency_ms=1250,
        created_at=t0,
    )
    failed_run = GenerationRun(
        campaign_id=campaign_id,
        language_mode="ur",
        provider="gemini",
        model="gemini-test",
        prompt_version="generate_v1",
        status="failed",
        error_code="rate_limited",
        error_message="Provider quota exceeded",
        latency_ms=300,
        created_at=t0 + timedelta(minutes=2),
    )
    other_run = GenerationRun(
        campaign_id=other_campaign_id,
        language_mode="en",
        provider="gemini",
        model="gemini-test",
        prompt_version="generate_v1",
        status="success",
        created_at=t0,
    )
    db_session.add_all([success_run, failed_run, other_run])
    db_session.flush()

    urdu_post_text = "سردیوں کا نیا مینو اب تمام برانچز پر دستیاب ہے — آج ہی تشریف لائیں!"
    urdu_post = GeneratedPost(
        run_id=success_run.id,
        platform="instagram",
        language_mode="ur",
        text=urdu_post_text,
        hashtags=["#چائے", "#WinterMenu"],
        char_count=len(urdu_post_text),
        format_checks=[{"rule": "not_empty", "passed": True, "detail": "ok"}],
        score={
            "total": 82.5,
            "status": "experimental",
            "dimensions": [
                {
                    "name": "language_mode_match",
                    "score": 15.0,
                    "max": 15.0,
                    "explanation": "Detected Urdu script",
                }
            ],
        },
        edited=False,
        publish_status="draft",
    )
    db_session.add(urdu_post)
    db_session.commit()

    # Default GET returns the latest (failed) run with error object
    detail_latest = client.get(f"/api/campaigns/{campaign_id}")
    assert detail_latest.status_code == 200
    latest_data = detail_latest.json()
    assert [r["id"] for r in latest_data["runs"]] == [success_run.id, failed_run.id]
    assert latest_data["latest_run"]["id"] == failed_run.id
    assert latest_data["latest_run"]["status"] == "failed"
    assert latest_data["latest_run"]["error"] == {
        "code": "rate_limited",
        "message": "Provider quota exceeded",
    }
    assert latest_data["latest_run"]["posts"] == []

    # ?run_id= returns the success run with error=null and Urdu post round-tripped
    detail_selected = client.get(f"/api/campaigns/{campaign_id}?run_id={success_run.id}")
    assert detail_selected.status_code == 200
    selected_data = detail_selected.json()
    assert selected_data["latest_run"]["id"] == success_run.id
    assert selected_data["latest_run"]["error"] is None
    assert len(selected_data["latest_run"]["posts"]) == 1
    post_out = selected_data["latest_run"]["posts"][0]
    assert post_out["text"] == urdu_post_text
    assert post_out["hashtags"] == ["#چائے", "#WinterMenu"]
    assert post_out["format_checks"] == [{"rule": "not_empty", "passed": True, "detail": "ok"}]
    assert post_out["score"]["total"] == 82.5

    # Invalid run_id or cross-campaign run_id -> 404
    wrong_run = client.get(f"/api/campaigns/{campaign_id}?run_id={other_run.id}")
    assert wrong_run.status_code == 404
    assert wrong_run.json()["detail"]["code"] == "not_found"

    missing_run = client.get(f"/api/campaigns/{campaign_id}?run_id=999999")
    assert missing_run.status_code == 404
    assert missing_run.json()["detail"]["code"] == "not_found"

    missing_campaign = client.get("/api/campaigns/999999")
    assert missing_campaign.status_code == 404
    assert missing_campaign.json() == {
        "detail": {"code": "not_found", "message": "Campaign 999999 not found"}
    }


def test_repo_get_campaign_with_brand_eager_loads_brand_and_examples(
    client: TestClient,
    db_session: Session,
) -> None:
    brand_id = _create_brand(
        client,
        name="Eager Brand",
        example_posts=[
            {"platform": "linkedin", "text": "Example one"},
            {"platform": "x", "text": "Example two"},
        ],
    )
    created = client.post("/api/campaigns", json=_sample_campaign_payload(brand_id))
    assert created.status_code == 201
    campaign_id = created.json()["id"]

    db_session.expire_all()
    loaded = campaign_repo.get_campaign_with_brand(db_session, campaign_id)
    assert loaded is not None
    assert "brand" not in sa_inspect(loaded).unloaded
    assert "examples" not in sa_inspect(loaded.brand).unloaded
    assert loaded.brand.name == "Eager Brand"
    assert [ex.text for ex in loaded.brand.examples] == ["Example one", "Example two"]

    assert campaign_repo.get_campaign_with_brand(db_session, 999999) is None
