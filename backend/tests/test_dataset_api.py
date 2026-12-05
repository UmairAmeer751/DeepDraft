from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from app.models.dataset import Annotation, DatasetPost, DatasetSource

EXPECTED_POST_KEYS = {
    "id",
    "platform",
    "account_name",
    "post_url",
    "text",
    "has_media",
    "language_detected",
}
HIDDEN_METRIC_KEYS = {"likes", "comments", "shares", "views", "follower_count"}


def _create_fake_source(db_session: Session) -> DatasetSource:
    source = DatasetSource(
        name="Synthetic Brand Feed",
        platform="instagram",
        access_method="synthetic_test",
        terms_basis="test_fixture",
        approved_by="test_suite",
    )
    db_session.add(source)
    db_session.flush()
    return source


def _create_fake_post(
    db_session: Session,
    source_id: int,
    *,
    platform: str = "instagram",
    account_name: str = "fake_brand_pk",
    text: str = "Synthetic promotional post for testing.",
    status: str = "clean",
    has_media: bool = True,
    language_detected: str | None = "en",
) -> DatasetPost:
    now = datetime(2026, 12, 1, 12, 0, tzinfo=timezone.utc)
    post = DatasetPost(
        source_id=source_id,
        platform=platform,
        post_url=f"https://example.invalid/{uuid4().hex}",
        platform_post_id=uuid4().hex[:12],
        account_name=account_name,
        account_type="brand",
        follower_count=45000,
        posted_at=now,
        snapshot_at=now,
        likes=320,
        comments=24,
        shares=15,
        views=1200,
        text=text,
        has_media=has_media,
        language_detected=language_detected,
        content_hash=uuid4().hex + uuid4().hex,
        status=status,
        collected_by="test_fixture",
    )
    db_session.add(post)
    db_session.flush()
    return post


def test_list_posts_hides_engagement_metrics_and_orders_by_id(
    client: TestClient,
    db_session: Session,
) -> None:
    source = _create_fake_source(db_session)
    post_a = _create_fake_post(db_session, source.id, text="First clean post", status="clean")
    _create_fake_post(db_session, source.id, text="Raw post excluded from clean", status="raw")
    post_b = _create_fake_post(db_session, source.id, text="Second clean post", status="clean")
    db_session.commit()

    resp = client.get("/api/dataset/posts", params={"status": "clean", "annotator": "sohaib", "limit": 20})
    assert resp.status_code == 200
    items = resp.json()
    assert [item["id"] for item in items] == [post_a.id, post_b.id]

    for item in items:
        assert set(item.keys()) == EXPECTED_POST_KEYS
        assert HIDDEN_METRIC_KEYS.isdisjoint(item.keys())


def test_list_posts_limit_bounds_and_per_annotator_filtering(
    client: TestClient,
    db_session: Session,
) -> None:
    source = _create_fake_source(db_session)
    post_1 = _create_fake_post(db_session, source.id, text="Post one")
    post_2 = _create_fake_post(db_session, source.id, text="Post two")
    db_session.commit()

    annotate_resp = client.post(
        f"/api/dataset/posts/{post_1.id}/annotations",
        json={
            "annotator": "sohaib",
            "language_label": "en",
            "content_type": "informational",
            "sentiment": "neutral",
        },
    )
    assert annotate_resp.status_code == 201

    sohaib_resp = client.get(
        "/api/dataset/posts",
        params={"status": "clean", "annotator": "sohaib", "limit": 20},
    )
    assert sohaib_resp.status_code == 200
    assert [item["id"] for item in sohaib_resp.json()] == [post_2.id]

    ayesha_resp = client.get(
        "/api/dataset/posts",
        params={"status": "clean", "annotator": "ayesha", "limit": 20},
    )
    assert ayesha_resp.status_code == 200
    assert [item["id"] for item in ayesha_resp.json()] == [post_1.id, post_2.id]

    limited_resp = client.get(
        "/api/dataset/posts",
        params={"status": "clean", "annotator": "ayesha", "limit": 1},
    )
    assert limited_resp.status_code == 200
    assert [item["id"] for item in limited_resp.json()] == [post_1.id]

    assert client.get("/api/dataset/posts", params={"annotator": "sohaib", "limit": 0}).status_code == 422
    assert client.get("/api/dataset/posts", params={"annotator": "sohaib", "limit": 101}).status_code == 422


def test_list_posts_requires_valid_annotator(client: TestClient) -> None:
    assert client.get("/api/dataset/posts").status_code == 422
    for bad_annotator in ["Sohaib", "a", "bad-name", "x" * 31]:
        resp = client.get("/api/dataset/posts", params={"annotator": bad_annotator})
        assert resp.status_code == 422, f"Expected 422 for annotator={bad_annotator!r}"


def test_create_annotation_duplicate_returns_409(
    client: TestClient,
    db_session: Session,
) -> None:
    source = _create_fake_source(db_session)
    post = _create_fake_post(db_session, source.id, text="Duplicate test post")
    db_session.commit()

    payload = {
        "annotator": "annotator_1",
        "language_label": "roman_ur",
        "content_type": "promotional",
        "sentiment": "positive",
        "notes": "First submission",
    }
    first = client.post(f"/api/dataset/posts/{post.id}/annotations", json=payload)
    assert first.status_code == 201
    created = first.json()
    assert created["dataset_post_id"] == post.id
    assert created["annotator"] == "annotator_1"
    assert created["notes"] == "First submission"

    second = client.post(f"/api/dataset/posts/{post.id}/annotations", json=payload)
    assert second.status_code == 409
    assert second.json()["detail"]["code"] == "already_annotated"


def test_create_annotation_unknown_post_returns_404(client: TestClient) -> None:
    resp = client.post(
        "/api/dataset/posts/99999999/annotations",
        json={
            "annotator": "sohaib",
            "language_label": "en",
            "content_type": "other",
            "sentiment": "neutral",
        },
    )
    assert resp.status_code == 404
    assert resp.json()["detail"]["code"] == "not_found"


def test_create_annotation_invalid_labels_return_422(
    client: TestClient,
    db_session: Session,
) -> None:
    source = _create_fake_source(db_session)
    post = _create_fake_post(db_session, source.id, text="Validation test post")
    db_session.commit()

    base = {
        "annotator": "sohaib",
        "language_label": "en",
        "content_type": "promotional",
        "sentiment": "positive",
    }

    for field, bad_value in [
        ("language_label", "urdu"),
        ("content_type", "spam"),
        ("sentiment", "angry"),
        ("annotator", "Sohaib"),
        ("annotator", "a"),
        ("annotator", "bad-name"),
    ]:
        bad_payload = dict(base, **{field: bad_value})
        resp = client.post(f"/api/dataset/posts/{post.id}/annotations", json=bad_payload)
        assert resp.status_code == 422, f"Expected 422 for {field}={bad_value!r}"


def test_urdu_text_round_trips(
    client: TestClient,
    db_session: Session,
) -> None:
    urdu_text = "سردیوں کے نئے مشروبات یکم دسمبر سے دستیاب ہیں۔"
    urdu_note = "خالص اردو تحریر"
    source = _create_fake_source(db_session)
    post = _create_fake_post(
        db_session,
        source.id,
        text=urdu_text,
        language_detected="ur",
    )
    db_session.commit()

    get_resp = client.get("/api/dataset/posts", params={"annotator": "sohaib"})
    assert get_resp.status_code == 200
    items = get_resp.json()
    assert len(items) == 1
    assert items[0]["text"] == urdu_text

    post_resp = client.post(
        f"/api/dataset/posts/{post.id}/annotations",
        json={
            "annotator": "sohaib",
            "language_label": "ur",
            "content_type": "informational",
            "sentiment": "positive",
            "notes": urdu_note,
        },
    )
    assert post_resp.status_code == 201
    assert post_resp.json()["notes"] == urdu_note


def test_dataset_stats_counts_are_accurate(
    client: TestClient,
    db_session: Session,
) -> None:
    source = _create_fake_source(db_session)
    raw_post = _create_fake_post(db_session, source.id, text="Raw", status="raw")
    clean_1 = _create_fake_post(db_session, source.id, text="Clean 1", status="clean")
    clean_2 = _create_fake_post(db_session, source.id, text="Clean 2", status="clean")
    _create_fake_post(db_session, source.id, text="Clean 3", status="clean")
    _create_fake_post(db_session, source.id, text="Excluded", status="excluded")

    db_session.add_all(
        [
            Annotation(
                dataset_post_id=clean_1.id,
                annotator="sohaib",
                language_label="en",
                content_type="promotional",
                sentiment="positive",
                notes="",
            ),
            Annotation(
                dataset_post_id=clean_1.id,
                annotator="ayesha",
                language_label="en",
                content_type="promotional",
                sentiment="positive",
                notes="",
            ),
            Annotation(
                dataset_post_id=clean_2.id,
                annotator="sohaib",
                language_label="roman_ur",
                content_type="event",
                sentiment="neutral",
                notes="",
            ),
            # Raw post with 2 annotators must not count as a multi-annotated clean post.
            Annotation(
                dataset_post_id=raw_post.id,
                annotator="sohaib",
                language_label="mixed",
                content_type="other",
                sentiment="neutral",
                notes="",
            ),
            Annotation(
                dataset_post_id=raw_post.id,
                annotator="ayesha",
                language_label="mixed",
                content_type="other",
                sentiment="neutral",
                notes="",
            ),
        ]
    )
    db_session.commit()

    resp = client.get("/api/dataset/stats")
    assert resp.status_code == 200
    assert resp.json() == {
        "totals_by_status": {"raw": 1, "clean": 3, "excluded": 1},
        "total_clean_posts": 3,
        "total_annotations": 5,
        "per_annotator_counts": {"ayesha": 2, "sohaib": 3},
        "clean_posts_with_two_or_more_annotators": 1,
    }
