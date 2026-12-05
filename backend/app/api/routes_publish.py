from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.repositories import generation_repo
from app.services.publishing.base import PublishResult
from app.services.publishing.mock_publisher import MockPublisher

router = APIRouter(prefix="/posts", tags=["publishing"])

_mock_publisher = MockPublisher()


def get_publisher() -> MockPublisher:
    """Return the shared MockPublisher instance."""
    return _mock_publisher


@router.post("/{post_id}/publish", response_model=PublishResult)
def simulate_publish_post(
    post_id: int,
    db: Session = Depends(get_db),
    publisher: MockPublisher = Depends(get_publisher),
) -> PublishResult:
    """Simulate publishing a generated post via MockPublisher (never contacts real APIs)."""
    post = generation_repo.get_post(db, post_id)
    if post is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": f"Post {post_id} not found"},
        )

    # Handle idempotency even if the in-memory MockPublisher cache was reset.
    if post.publish_status == "simulated" and post_id not in publisher._cache:
        return PublishResult(
            status="simulated",
            provider=publisher.name,
            external_id=None,
            message=f"Already simulated — not posted to {post.platform}",
            created_at=post.updated_at,
        )

    result = publisher.publish(post.id, post.platform, post.text)
    if result.status == "simulated" and post.publish_status != "simulated":
        generation_repo.set_publish_status(db, post.id, "simulated")
    return result
