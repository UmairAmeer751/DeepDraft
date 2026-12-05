from __future__ import annotations

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.api.routes_publish import get_publisher
from app.main import app
from app.models.generation import GenerationRun
from app.repositories import generation_repo
from app.services.publishing.mock_publisher import MockPublisher


def _seed_post(client: TestClient, db_session: Session) -> int:
    brand_res = client.post(
        "/api/brands",
        json={
            "name": "Chai Junction",
            "industry": "Food & beverage",
            "audience": "Students in Lahore",
            "tone": ["warm"],
            "language_preference": "en",
            "guidelines": "",
            "prohibited_phrases": [],
            "example_posts": [],
        },
    )
    assert brand_res.status_code == 201
    brand_id = int(brand_res.json()["id"])

    camp_res = client.post(
        "/api/campaigns",
        json={
            "brand_id": brand_id,
            "topic": "Winter launch",
            "key_message": "Hot chai",
            "objective": "awareness",
            "audience": "Students",
            "cta": "Visit today",
            "platforms": ["x"],
            "language_mode": "en",
        },
    )
    assert camp_res.status_code == 201
    campaign_id = int(camp_res.json()["id"])

    run = GenerationRun(
        campaign_id=campaign_id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )
    db_session.add(run)
    db_session.commit()
    db_session.refresh(run)

    posts = generation_repo.add_posts(
        db_session,
        run.id,
        [
            {
                "platform": "x",
                "language_mode": "en",
                "text": "Hot chai this winter!",
                "hashtags": ["#Chai"],
                "char_count": 27,
                "format_checks": [],
                "score": None,
            }
        ],
    )
    return posts[0].id


def test_set_publish_status_helper(client: TestClient, db_session: Session) -> None:
    post_id = _seed_post(client, db_session)

    updated = generation_repo.set_publish_status(db_session, post_id, "simulated")
    assert updated is not None
    assert updated.publish_status == "simulated"
    assert updated.edited is False

    assert generation_repo.set_publish_status(db_session, 999999, "simulated") is None

    with pytest.raises(ValueError, match="Unsupported publish_status"):
        generation_repo.set_publish_status(db_session, post_id, "published")


def test_publish_simulates_persists_and_is_idempotent(
    client: TestClient, db_session: Session
) -> None:
    fresh_publisher = MockPublisher()
    app.dependency_overrides[get_publisher] = lambda: fresh_publisher
    post_id = _seed_post(client, db_session)

    r1 = client.post(f"/api/posts/{post_id}/publish")
    assert r1.status_code == 200
    d1 = r1.json()
    assert d1["status"] == "simulated"
    assert d1["provider"] == "mock"
    assert "simulated" in d1["message"].lower()

    post = generation_repo.get_post(db_session, post_id)
    assert post is not None
    assert post.publish_status == "simulated"
    assert post.edited is False

    # Second call uses cached result (idempotent)
    r2 = client.post(f"/api/posts/{post_id}/publish")
    assert r2.status_code == 200
    assert r2.json() == d1


def test_publish_already_simulated_in_db_without_cache(
    client: TestClient, db_session: Session
) -> None:
    post_id = _seed_post(client, db_session)
    generation_repo.set_publish_status(db_session, post_id, "simulated")

    empty_cache_publisher = MockPublisher()
    app.dependency_overrides[get_publisher] = lambda: empty_cache_publisher

    res = client.post(f"/api/posts/{post_id}/publish")
    assert res.status_code == 200
    body = res.json()
    assert body["status"] == "simulated"
    assert body["provider"] == "mock"
    assert "already simulated" in body["message"].lower()


def test_publish_unknown_post_returns_404(client: TestClient) -> None:
    res = client.post("/api/posts/999999/publish")
    assert res.status_code == 404
    assert res.json()["detail"]["code"] == "not_found"
