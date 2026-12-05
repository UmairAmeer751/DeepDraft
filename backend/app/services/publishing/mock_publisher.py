"""MockPublisher — simulates without contacting any real platform (U10)."""
from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from app.services.publishing.base import PublishResult

_ALLOWED_PLATFORMS = {"linkedin", "instagram", "x"}


class MockPublisher:
    """Always returns status='simulated'. Never contacts any real service."""

    name: str = "mock"

    def __init__(self) -> None:
        self._cache: dict[int, PublishResult] = {}

    def publish(self, post_id: int, platform: str, text: str) -> PublishResult:
        if platform not in _ALLOWED_PLATFORMS:
            raise ValueError(
                f"Platform {platform!r} is not supported. "
                f"Allowed: {sorted(_ALLOWED_PLATFORMS)}"
            )
        if post_id in self._cache:
            return self._cache[post_id]

        result = PublishResult(
            status="simulated",
            provider=self.name,
            external_id=str(uuid4()),
            message=f"Simulated — not posted to {platform}",
            created_at=datetime.now(tz=timezone.utc),
        )
        self._cache[post_id] = result
        return result
