from __future__ import annotations

from datetime import datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field

DatasetPostStatus = Literal["raw", "clean", "excluded"]
LanguageLabel = Literal["en", "ur", "roman_ur", "mixed"]
ContentTypeLabel = Literal[
    "promotional",
    "informational",
    "event",
    "engagement_question",
    "festive",
    "hiring_corporate",
    "other",
]
SentimentLabel = Literal["positive", "neutral", "negative"]


class DatasetPostPublicOut(BaseModel):
    """Public post view for annotators, intentionally omitting engagement metrics."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    platform: str
    account_name: str
    post_url: Optional[str] = None
    text: str
    has_media: bool
    language_detected: Optional[str] = None


class AnnotationCreate(BaseModel):
    """Payload to record a human annotation for a dataset post."""

    annotator: str = Field(min_length=2, max_length=30, pattern=r"^[a-z0-9_]{2,30}$")
    language_label: LanguageLabel
    content_type: ContentTypeLabel
    sentiment: SentimentLabel
    notes: str = ""


class AnnotationOut(BaseModel):
    """Saved human annotation returned after creation."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    dataset_post_id: int
    annotator: str
    language_label: LanguageLabel
    content_type: ContentTypeLabel
    sentiment: SentimentLabel
    notes: str
    created_at: datetime


class DatasetStatsOut(BaseModel):
    """Aggregate dataset and annotation progress statistics."""

    totals_by_status: dict[str, int]
    total_clean_posts: int
    total_annotations: int
    per_annotator_counts: dict[str, int]
    clean_posts_with_two_or_more_annotators: int
