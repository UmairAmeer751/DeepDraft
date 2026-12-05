from __future__ import annotations

import json
from datetime import datetime, timedelta, timezone

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.generation import GenerationRun
from app.repositories import generation_repo


def _create_brand_and_campaign(client: TestClient, language_mode: str = "en") -> int:
    brand_res = client.post(
        "/api/brands",
        json={
            "name": "Chai Junction",
            "industry": "Food & beverage",
            "audience": "Students in Lahore",
            "tone": ["warm", "playful"],
            "language_preference": "roman_ur",
            "guidelines": "Short sentences.",
            "prohibited_phrases": ["cheapest"],
            "example_posts": [{"platform": "instagram", "text": "Barish aur chai!"}],
        },
    )
    assert brand_res.status_code == 201
    brand_id = int(brand_res.json()["id"])

    camp_res = client.post(
        "/api/campaigns",
        json={
            "brand_id": brand_id,
            "topic": "Winter menu launch",
            "key_message": "New winter drinks from 1 Dec",
            "objective": "awareness",
            "audience": "University students",
            "cta": "Visit any branch this weekend",
            "platforms": ["linkedin", "x"],
            "language_mode": language_mode,
        },
    )
    assert camp_res.status_code == 201
    return int(camp_res.json()["id"])


def _seed_run_with_posts(
    db_session: Session,
    campaign_id: int,
    *,
    language_mode: str = "en",
    text: str = "Winter is here at Chai Junction.",
    created_at: datetime | None = None,
) -> tuple[int, int]:
    run = GenerationRun(
        campaign_id=campaign_id,
        language_mode=language_mode,
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
        created_at=created_at or datetime.now(timezone.utc),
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
                "language_mode": language_mode,
                "text": text,
                "hashtags": ["#Lahore", "#Chai"],
                "char_count": len(text) + 13,
                "format_checks": [{"rule": "max_chars", "passed": True, "detail": "40/280"}],
                "score": {
                    "total": 80,
                    "status": "experimental",
                    "dimensions": [
                        {
                            "name": "platform_format",
                            "score": 20,
                            "max": 20,
                            "explanation": "All checks passed",
                        }
                    ],
                },
            }
        ],
    )
    return run.id, posts[0].id


def test_export_formats_headers_and_json_match(client: TestClient, db_session: Session) -> None:
    campaign_id = _create_brand_and_campaign(client)
    run_id, _ = _seed_run_with_posts(db_session, campaign_id)

    expected_types = {
        "txt": "text/plain; charset=utf-8",
        "md": "text/markdown; charset=utf-8",
        "json": "application/json; charset=utf-8",
    }
    for fmt, expected_ct in expected_types.items():
        res = client.get(f"/api/campaigns/{campaign_id}/export?format={fmt}")
        assert res.status_code == 200
        assert res.headers["content-type"] == expected_ct
        assert (
            res.headers["content-disposition"]
            == f"attachment; filename=deepdraft_campaign_{campaign_id}.{fmt}"
        )

    json_body = json.loads(
        client.get(f"/api/campaigns/{campaign_id}/export?format=json").content.decode("utf-8")
    )
    assert json_body["brand_name"] == "Chai Junction"
    assert json_body["campaign"]["id"] == campaign_id
    assert json_body["campaign"]["topic"] == "Winter menu launch"
    assert json_body["run"]["id"] == run_id
    assert json_body["run"]["posts"][0]["text"] == "Winter is here at Chai Junction."


def test_export_returns_edited_text_after_update(client: TestClient, db_session: Session) -> None:
    campaign_id = _create_brand_and_campaign(client)
    _, post_id = _seed_run_with_posts(db_session, campaign_id)

    edited_text = "Edited winter copy — fresh cardamom chai!"
    updated = generation_repo.update_post(
        db_session,
        post_id=post_id,
        text=edited_text,
        hashtags=["#Lahore"],
        char_count=len(edited_text) + 8,
        format_checks=[{"rule": "max_chars", "passed": True, "detail": "48/280"}],
        score={"total": 85, "status": "experimental", "dimensions": []},
    )
    assert updated is not None and updated.edited is True

    for fmt in ("txt", "md", "json"):
        res = client.get(f"/api/campaigns/{campaign_id}/export?format={fmt}")
        assert res.status_code == 200
        assert edited_text in res.content.decode("utf-8")


def test_export_urdu_text_utf8_roundtrip(client: TestClient, db_session: Session) -> None:
    urdu_text = "لاہور میں چائی جنکشن کا موسم سرما مینو — آج ہی تشریف لائیں!"
    campaign_id = _create_brand_and_campaign(client, language_mode="ur")
    _seed_run_with_posts(db_session, campaign_id, language_mode="ur", text=urdu_text)

    for fmt in ("txt", "md", "json"):
        res = client.get(f"/api/campaigns/{campaign_id}/export?format={fmt}")
        assert res.status_code == 200
        decoded = res.content.decode("utf-8")
        assert urdu_text in decoded


def test_export_specific_run_id_and_error_cases(client: TestClient, db_session: Session) -> None:
    campaign_id = _create_brand_and_campaign(client)
    t0 = datetime(2026, 11, 28, 10, 0, tzinfo=timezone.utc)
    run1_id, _ = _seed_run_with_posts(db_session, campaign_id, text="Older run copy", created_at=t0)
    _seed_run_with_posts(
        db_session, campaign_id, text="Newer run copy", created_at=t0 + timedelta(minutes=5)
    )

    res_old = client.get(f"/api/campaigns/{campaign_id}/export?format=txt&run_id={run1_id}")
    assert res_old.status_code == 200
    assert "Older run copy" in res_old.text

    res_missing_camp = client.get("/api/campaigns/999999/export?format=txt")
    assert res_missing_camp.status_code == 404
    assert res_missing_camp.json()["detail"]["code"] == "not_found"

    res_missing_run = client.get(f"/api/campaigns/{campaign_id}/export?format=txt&run_id=999999")
    assert res_missing_run.status_code == 404
    assert res_missing_run.json()["detail"]["code"] == "not_found"

    res_bad_fmt = client.get(f"/api/campaigns/{campaign_id}/export?format=pdf")
    assert res_bad_fmt.status_code == 422
