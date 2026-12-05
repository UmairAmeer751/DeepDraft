from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.models.generation import GeneratedPost, GenerationRun, PostRevision


def _to_plain_dict(value: dict[str, Any] | BaseModel) -> dict[str, Any]:
    """Convert a dict or Pydantic BaseModel into a plain dictionary."""
    if isinstance(value, BaseModel):
        return value.model_dump()
    return dict(value)


def _normalize_format_checks(
    format_checks: Sequence[dict[str, Any] | BaseModel],
) -> list[dict[str, Any]]:
    """Serialize format check items into plain JSON-compatible dicts."""
    return [_to_plain_dict(item) for item in format_checks]


def _normalize_score(
    score: dict[str, Any] | BaseModel | None,
) -> dict[str, Any] | None:
    """Serialize an optional score object into a plain JSON-compatible dict."""
    if score is None:
        return None
    return _to_plain_dict(score)


def create_run(
    db: Session,
    campaign_id: int,
    language_mode: str,
    provider: str,
    model: str,
    prompt_version: str,
    status: str,
    error_code: str | None = None,
    error_message: str | None = None,
    latency_ms: int | None = None,
) -> GenerationRun:
    """Persist a generation run for a campaign and return the refreshed ORM row."""
    run = GenerationRun(
        campaign_id=campaign_id,
        language_mode=language_mode,
        provider=provider,
        model=model,
        prompt_version=prompt_version,
        status=status,
        error_code=error_code,
        error_message=error_message,
        latency_ms=latency_ms,
    )
    try:
        db.add(run)
        db.commit()
        db.refresh(run)
        return run
    except Exception:
        db.rollback()
        raise


def add_posts(
    db: Session,
    run_id: int,
    posts: Sequence[dict[str, Any] | BaseModel],
) -> list[GeneratedPost]:
    """Persist generated posts for a run and return them ordered by id."""
    if not posts:
        return []

    created: list[GeneratedPost] = []
    for item in posts:
        data = _to_plain_dict(item)
        created.append(
            GeneratedPost(
                run_id=run_id,
                platform=data["platform"],
                language_mode=data["language_mode"],
                text=data["text"],
                hashtags=list(data.get("hashtags", [])),
                char_count=data["char_count"],
                format_checks=_normalize_format_checks(data.get("format_checks", [])),
                score=_normalize_score(data.get("score")),
            )
        )

    try:
        db.add_all(created)
        db.commit()
        for post in created:
            db.refresh(post)
        created.sort(key=lambda post: post.id)
        return created
    except Exception:
        db.rollback()
        raise


def get_post(db: Session, post_id: int) -> GeneratedPost | None:
    """Return a single generated post by id, or None if missing."""
    try:
        return db.get(GeneratedPost, post_id)
    except Exception:
        db.rollback()
        raise


def update_post(
    db: Session,
    post_id: int,
    text: str,
    hashtags: list[str],
    char_count: int,
    format_checks: list[dict[str, Any]],
    score: dict[str, Any] | None,
) -> GeneratedPost | None:
    """Update a generated post's content and computed metadata, marking edited=True."""
    try:
        post = db.get(GeneratedPost, post_id)
        if post is None:
            return None

        post.text = text
        post.hashtags = list(hashtags)
        post.char_count = char_count
        post.format_checks = _normalize_format_checks(format_checks)
        post.score = _normalize_score(score)
        post.edited = True

        db.commit()
        db.refresh(post)
        return post
    except Exception:
        db.rollback()
        raise


def add_revision(
    db: Session,
    post_id: int,
    previous_text: str,
    previous_hashtags: list[str],
) -> PostRevision:
    """Persist a pre-edit text/hashtags snapshot for a generated post."""
    revision = PostRevision(
        post_id=post_id,
        previous_text=previous_text,
        previous_hashtags=list(previous_hashtags),
    )
    try:
        db.add(revision)
        db.commit()
        db.refresh(revision)
        return revision
    except Exception:
        db.rollback()
        raise


_ALLOWED_PUBLISH_STATUSES = {"draft", "simulated"}


def set_publish_status(
    db: Session,
    post_id: int,
    publish_status: str,
) -> GeneratedPost | None:
    """Update a generated post's publish_status ('draft' or 'simulated') without altering edited."""
    if publish_status not in _ALLOWED_PUBLISH_STATUSES:
        raise ValueError(
            f"Unsupported publish_status {publish_status!r}; expected one of {sorted(_ALLOWED_PUBLISH_STATUSES)}"
        )
    try:
        post = db.get(GeneratedPost, post_id)
        if post is None:
            return None

        post.publish_status = publish_status
        db.commit()
        db.refresh(post)
        return post
    except Exception:
        db.rollback()
        raise
