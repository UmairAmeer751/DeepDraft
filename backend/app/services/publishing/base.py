"""Domain types for the publishing sub-system (U10)."""
from __future__ import annotations

from datetime import datetime
from typing import Literal, Protocol, runtime_checkable

from pydantic import BaseModel


class PublishResult(BaseModel):
    status: Literal["simulated", "failed"]
    provider: str
    external_id: str | None = None
    message: str
    created_at: datetime


@runtime_checkable
class Publisher(Protocol):
    name: str

    def publish(self, post_id: int, platform: str, text: str) -> PublishResult:
        ...
