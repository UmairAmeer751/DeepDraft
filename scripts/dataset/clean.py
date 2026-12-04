from __future__ import annotations

import argparse
import sys
import unicodedata
from collections import Counter
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.dataset import DatasetPost

VALID_DETECTED_LANGUAGES = frozenset({"en", "ur", "roman_ur", "mixed"})
MIN_POST_AGE_DAYS = 7


def _load_language_detector() -> tuple[Callable[[str], str] | None, str]:
    """Load app.services.language_detect.detect_language if present and working."""
    try:
        from app.services.language_detect import detect_language
    except Exception as exc:  # noqa: BLE001 - intentional graceful fallback
        return None, f"services/language_detect.py unavailable ({exc}); language_detected left NULL"
    return detect_language, "services/language_detect.py loaded"


def _ensure_utc(dt: datetime) -> datetime:
    if dt.tzinfo is None:
        return dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(timezone.utc)


def clean_dataset(db: Session) -> dict[str, Any]:
    """Clean all status='raw' DatasetPost rows idempotently."""
    detector, detector_note = _load_language_detector()
    detector_failed = False

    kept_urls: set[str] = {
        url.strip()
        for url in db.scalars(
            select(DatasetPost.post_url).where(
                DatasetPost.status == "clean",
                DatasetPost.post_url.is_not(None),
            )
        ).all()
        if url and url.strip()
    }

    raw_posts = db.scalars(
        select(DatasetPost)
        .where(DatasetPost.status == "raw")
        .order_by(DatasetPost.id.asc())
    ).all()

    exclusion_counts: Counter[str] = Counter()
    clean_count = 0
    excluded_count = 0

    for post in raw_posts:
        normalized_text = unicodedata.normalize("NFC", post.text or "").strip()
        post.text = normalized_text

        normalized_url = post.post_url.strip() if post.post_url else ""

        reason: str | None = None
        if not normalized_text:
            reason = "empty_text"
        elif post.follower_count is None:
            reason = "missing_follower_count"
        elif post.likes is None and post.comments is None:
            reason = "missing_likes_and_comments"
        elif post.posted_at is not None and (
            _ensure_utc(post.snapshot_at) - _ensure_utc(post.posted_at)
        ) < timedelta(days=MIN_POST_AGE_DAYS):
            reason = "post_younger_than_7_days"
        elif normalized_url and normalized_url in kept_urls:
            reason = "duplicate_post_url"

        if reason is not None:
            post.status = "excluded"
            post.exclusion_reason = reason
            excluded_count += 1
            exclusion_counts[reason] += 1
            continue

        if normalized_url:
            kept_urls.add(normalized_url)

        if detector is not None and not detector_failed:
            try:
                detected = detector(normalized_text)
                post.language_detected = (
                    detected if detected in VALID_DETECTED_LANGUAGES else None
                )
            except Exception as exc:  # noqa: BLE001 - fall back to NULL on failure
                detector_failed = True
                detector_note = (
                    f"services/language_detect.py failed ({exc}); language_detected left NULL"
                )
                post.language_detected = None
        else:
            post.language_detected = None

        post.status = "clean"
        post.exclusion_reason = None
        clean_count += 1

    db.commit()

    return {
        "processed": len(raw_posts),
        "clean": clean_count,
        "excluded": excluded_count,
        "exclusion_reasons": dict(sorted(exclusion_counts.items())),
        "language_detect_used": detector is not None and not detector_failed,
        "language_detect_note": detector_note,
    }


def main(argv: list[str] | None = None) -> int:
    from app.core.db import SessionLocal

    parser = argparse.ArgumentParser(
        description="Clean status='raw' DatasetPost rows and detect language."
    )
    parser.parse_args(argv)

    db = SessionLocal()
    try:
        result = clean_dataset(db)
    finally:
        db.close()

    print(
        "Clean summary: "
        f"processed={result['processed']} "
        f"clean={result['clean']} "
        f"excluded={result['excluded']}"
    )
    print(f"Language detection: {result['language_detect_note']}")
    if result["exclusion_reasons"]:
        for reason, count in result["exclusion_reasons"].items():
            print(f"  excluded[{reason}]={count}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
