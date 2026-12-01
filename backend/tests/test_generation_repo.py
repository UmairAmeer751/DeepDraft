from __future__ import annotations

from datetime import datetime, timezone
from typing import Any

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.brand import Brand
from app.models.generation import Campaign, GeneratedPost, GenerationRun, PostRevision
from app.repositories import generation_repo
from app.schemas.generation import (
    FormatCheck,
    GeneratedPost as GeneratedPostSchema,
    Score,
    ScoreDimension,
)


def _create_campaign(db_session: Session) -> Campaign:
    brand = Brand(
        name="Chai & Co",
        industry="Food & Beverage",
        audience="Young professionals in Lahore",
        tone=["warm", "witty"],
        language_preference="en",
        guidelines="Keep copy concise.",
        prohibited_phrases=["guaranteed"],
    )
    db_session.add(brand)
    db_session.flush()

    campaign = Campaign(
        brand_id=brand.id,
        topic="Winter Espresso Launch",
        objective="launch",
        audience="Coffee lovers",
        key_message="Freshly roasted winter blends now pouring.",
        cta="Visit us today",
        platforms=["x", "linkedin"],
        language_mode="en",
    )
    db_session.add(campaign)
    db_session.commit()
    db_session.refresh(campaign)
    return campaign


def _sample_format_checks() -> list[dict[str, Any]]:
    return [
        {"rule": "not_empty", "passed": True, "detail": "ok"},
        {"rule": "max_chars", "passed": True, "detail": "45/280"},
    ]


def _sample_score() -> dict[str, Any]:
    return {
        "total": 82.5,
        "status": "experimental",
        "dimensions": [
            {
                "name": "prohibited_phrases",
                "score": 20.0,
                "max": 20.0,
                "explanation": "No prohibited phrases found",
            },
            {
                "name": "platform_format",
                "score": 20.0,
                "max": 20.0,
                "explanation": "All hard checks passed",
            },
        ],
    }


def _sample_post_dict(
    platform: str = "x",
    language_mode: str = "en",
    text: str = "Warm winter brews are here.",
    hashtags: list[str] | None = None,
    score: dict[str, Any] | None = None,
) -> dict[str, Any]:
    tags = hashtags if hashtags is not None else ["#Lahore", "#WinterMenu"]
    return {
        "platform": platform,
        "language_mode": language_mode,
        "text": text,
        "hashtags": tags,
        "char_count": len(text) + sum(len(tag) for tag in tags),
        "format_checks": _sample_format_checks(),
        "score": score,
    }


def test_create_run_success_partial_and_failed(db_session: Session) -> None:
    campaign = _create_campaign(db_session)

    success_run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="gemini",
        model="gemini-2.5-flash",
        prompt_version="generate_v1",
        status="success",
        latency_ms=1250,
    )
    assert success_run.id is not None
    assert success_run.campaign_id == campaign.id
    assert success_run.status == "success"
    assert success_run.error_code is None
    assert success_run.error_message is None
    assert success_run.latency_ms == 1250
    assert success_run.created_at is not None

    partial_run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="roman_ur",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="partial",
        latency_ms=420,
    )
    assert partial_run.status == "partial"
    assert partial_run.language_mode == "roman_ur"

    failed_run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="gemini",
        model="gemini-2.5-flash",
        prompt_version="generate_v1",
        status="failed",
        error_code="rate_limited",
        error_message="Provider quota exceeded",
        latency_ms=300,
    )
    assert failed_run.status == "failed"
    assert failed_run.error_code == "rate_limited"
    assert failed_run.error_message == "Provider quota exceeded"

    db_session.expire_all()
    stored_failed = db_session.get(GenerationRun, failed_run.id)
    assert stored_failed is not None
    assert stored_failed.generated_posts == []


def test_add_posts_persists_ordered_posts_and_handles_empty(db_session: Session) -> None:
    campaign = _create_campaign(db_session)
    run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )

    assert generation_repo.add_posts(db_session, run.id, []) == []

    posts = generation_repo.add_posts(
        db_session,
        run.id,
        [
            _sample_post_dict(platform="x", score=_sample_score()),
            _sample_post_dict(platform="linkedin", text="Longer LinkedIn story.", score=None),
        ],
    )
    assert len(posts) == 2
    assert [p.id for p in posts] == sorted(p.id for p in posts)
    assert [p.platform for p in posts] == ["x", "linkedin"]
    assert posts[0].edited is False
    assert posts[0].publish_status == "draft"
    assert posts[0].format_checks == _sample_format_checks()
    assert posts[0].score == _sample_score()
    assert posts[1].score is None


def test_add_posts_pydantic_and_dict_produce_identical_stored_data(
    db_session: Session,
) -> None:
    campaign = _create_campaign(db_session)
    run_dict = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )
    run_pydantic = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )

    dict_input = _sample_post_dict(platform="instagram", score=_sample_score())
    now = datetime.now(timezone.utc)
    pydantic_input = GeneratedPostSchema(
        id=999,
        run_id=999,
        platform="instagram",
        language_mode="en",
        text=dict_input["text"],
        hashtags=dict_input["hashtags"],
        char_count=dict_input["char_count"],
        format_checks=[FormatCheck(**item) for item in dict_input["format_checks"]],
        score=Score(
            total=dict_input["score"]["total"],
            status=dict_input["score"]["status"],
            dimensions=[
                ScoreDimension(**dim) for dim in dict_input["score"]["dimensions"]
            ],
        ),
        edited=False,
        publish_status="draft",
        created_at=now,
        updated_at=now,
    )

    [from_dict] = generation_repo.add_posts(db_session, run_dict.id, [dict_input])
    [from_pydantic] = generation_repo.add_posts(
        db_session, run_pydantic.id, [pydantic_input]
    )

    for attr in (
        "platform",
        "language_mode",
        "text",
        "hashtags",
        "char_count",
        "format_checks",
        "score",
        "edited",
        "publish_status",
    ):
        assert getattr(from_pydantic, attr) == getattr(from_dict, attr)


def test_get_post_and_update_post_and_urdu_roundtrip(db_session: Session) -> None:
    campaign = _create_campaign(db_session)
    run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="ur",
        provider="gemini",
        model="gemini-2.5-flash",
        prompt_version="generate_v1",
        status="success",
    )

    urdu_initial = "لاہور کی سردیوں میں گرما گرم کافی کا مزہ لیں!"
    urdu_hashtags_initial = ["#لاہور", "#سردیاں"]
    [created] = generation_repo.add_posts(
        db_session,
        run.id,
        [
            _sample_post_dict(
                platform="linkedin",
                language_mode="ur",
                text=urdu_initial,
                hashtags=urdu_hashtags_initial,
                score=_sample_score(),
            )
        ],
    )

    fetched = generation_repo.get_post(db_session, created.id)
    assert fetched is not None
    assert fetched.text == urdu_initial
    assert fetched.hashtags == urdu_hashtags_initial
    assert generation_repo.get_post(db_session, 999999) is None

    urdu_updated = "نئی وِنٹر اسپریسو سیریز اب دستیاب ہے — آج ہی تشریف لائیں۔"
    urdu_hashtags_updated = ["#کافی", "#لاہور", "#نیاذائقہ"]
    updated_checks = [{"rule": "not_empty", "passed": True, "detail": "ok"}]
    updated_score = {
        "total": 91.0,
        "status": "experimental",
        "dimensions": [
            {
                "name": "language_mode_match",
                "score": 15.0,
                "max": 15.0,
                "explanation": "Detected Urdu script",
            }
        ],
    }

    updated = generation_repo.update_post(
        db_session,
        post_id=created.id,
        text=urdu_updated,
        hashtags=urdu_hashtags_updated,
        char_count=len(urdu_updated),
        format_checks=updated_checks,
        score=updated_score,
    )
    assert updated is not None
    assert updated.edited is True
    assert updated.text == urdu_updated
    assert updated.hashtags == urdu_hashtags_updated
    assert updated.char_count == len(urdu_updated)
    assert updated.format_checks == updated_checks
    assert updated.score == updated_score

    db_session.expire_all()
    reloaded = generation_repo.get_post(db_session, created.id)
    assert reloaded is not None
    assert reloaded.text == urdu_updated
    assert reloaded.hashtags == urdu_hashtags_updated
    assert reloaded.edited is True

    assert (
        generation_repo.update_post(
            db_session,
            post_id=999999,
            text="missing",
            hashtags=[],
            char_count=7,
            format_checks=[],
            score=None,
        )
        is None
    )


def test_add_revision_keeps_multiple_snapshots_in_order(db_session: Session) -> None:
    campaign = _create_campaign(db_session)
    run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )
    [post] = generation_repo.add_posts(
        db_session,
        run.id,
        [_sample_post_dict(text="Draft v1", hashtags=["#One"])],
    )

    rev1 = generation_repo.add_revision(
        db_session,
        post_id=post.id,
        previous_text="Draft v1",
        previous_hashtags=["#One"],
    )
    rev2 = generation_repo.add_revision(
        db_session,
        post_id=post.id,
        previous_text="Draft v2",
        previous_hashtags=["#One", "#Two"],
    )
    rev3 = generation_repo.add_revision(
        db_session,
        post_id=post.id,
        previous_text="Draft v3",
        previous_hashtags=["#Three"],
    )

    revisions = list(
        db_session.scalars(
            select(PostRevision)
            .where(PostRevision.post_id == post.id)
            .order_by(PostRevision.id.asc())
        ).all()
    )
    assert [r.id for r in revisions] == [rev1.id, rev2.id, rev3.id]
    assert [r.previous_text for r in revisions] == ["Draft v1", "Draft v2", "Draft v3"]
    assert [r.previous_hashtags for r in revisions] == [
        ["#One"],
        ["#One", "#Two"],
        ["#Three"],
    ]
    assert all(r.edited_at is not None for r in revisions)


def test_delete_campaign_cascades_to_runs_posts_and_revisions(
    db_session: Session,
) -> None:
    campaign = _create_campaign(db_session)
    run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )
    [post] = generation_repo.add_posts(
        db_session,
        run.id,
        [_sample_post_dict()],
    )
    revision = generation_repo.add_revision(
        db_session,
        post_id=post.id,
        previous_text="Old text",
        previous_hashtags=["#Old"],
    )

    campaign_id = campaign.id
    run_id = run.id
    post_id = post.id
    revision_id = revision.id

    db_session.delete(campaign)
    db_session.commit()
    db_session.expire_all()

    assert db_session.get(Campaign, campaign_id) is None
    assert db_session.get(GenerationRun, run_id) is None
    assert db_session.get(GeneratedPost, post_id) is None
    assert db_session.get(PostRevision, revision_id) is None


def test_add_posts_invalid_constraints_rollback_and_session_remains_usable(
    db_session: Session,
) -> None:
    campaign = _create_campaign(db_session)
    run = generation_repo.create_run(
        db_session,
        campaign_id=campaign.id,
        language_mode="en",
        provider="mock",
        model="mock-v1",
        prompt_version="generate_v1",
        status="success",
    )

    with pytest.raises(IntegrityError):
        generation_repo.add_posts(
            db_session,
            run.id,
            [_sample_post_dict(platform="facebook")],
        )

    assert db_session.get(GenerationRun, run.id) is not None

    with pytest.raises(IntegrityError):
        generation_repo.add_posts(
            db_session,
            run.id,
            [_sample_post_dict(language_mode="fr")],
        )

    reloaded_run = db_session.get(GenerationRun, run.id)
    assert reloaded_run is not None
    assert reloaded_run.id == run.id
