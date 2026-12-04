from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlalchemy import (
    Boolean,
    CheckConstraint,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    func,
)
from sqlalchemy import text as sa_text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base


class DatasetSource(Base):
    """Provenance and permission basis for a collected dataset source."""

    __tablename__ = "dataset_sources"
    __table_args__ = (
        CheckConstraint(
            "platform IS NULL OR platform IN ('linkedin','instagram','x')",
            name="ck_dataset_sources_platform",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(200), nullable=False)
    platform: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    access_method: Mapped[str] = mapped_column(String(50), nullable=False)
    terms_basis: Mapped[str] = mapped_column(Text, nullable=False)
    approved_by: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    posts: Mapped[list["DatasetPost"]] = relationship(
        back_populates="source",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class DatasetPost(Base):
    """Collected public brand post and snapshot engagement metrics."""

    __tablename__ = "dataset_posts"
    __table_args__ = (
        CheckConstraint(
            "platform IN ('linkedin','instagram','x')",
            name="ck_dataset_posts_platform",
        ),
        CheckConstraint(
            "status IN ('raw','clean','excluded')",
            name="ck_dataset_posts_status",
        ),
        UniqueConstraint("content_hash", name="uq_dataset_posts_content_hash"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    source_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("dataset_sources.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str] = mapped_column(String(20), nullable=False, index=True)
    post_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    platform_post_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    account_name: Mapped[str] = mapped_column(String(200), nullable=False)
    account_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    follower_count: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    posted_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True),
        nullable=True,
    )
    snapshot_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
    )
    likes: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    comments: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    shares: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    views: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    has_media: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=sa_text("false"),
    )
    language_detected: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    content_hash: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="raw",
        server_default=sa_text("'raw'"),
        index=True,
    )
    exclusion_reason: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    collected_by: Mapped[str] = mapped_column(String(50), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    source: Mapped["DatasetSource"] = relationship(back_populates="posts")
    annotations: Mapped[list["Annotation"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class Annotation(Base):
    """Human annotation labels for a collected dataset post."""

    __tablename__ = "annotations"
    __table_args__ = (
        UniqueConstraint(
            "dataset_post_id",
            "annotator",
            name="uq_annotations_post_annotator",
        ),
        CheckConstraint(
            "language_label IN ('en','ur','roman_ur','mixed')",
            name="ck_annotations_language_label",
        ),
        CheckConstraint(
            "content_type IN ('promotional','informational','event','engagement_question','festive','hiring_corporate','other')",
            name="ck_annotations_content_type",
        ),
        CheckConstraint(
            "sentiment IN ('positive','neutral','negative')",
            name="ck_annotations_sentiment",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    dataset_post_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("dataset_posts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    annotator: Mapped[str] = mapped_column(String(50), nullable=False)
    language_label: Mapped[str] = mapped_column(String(20), nullable=False)
    content_type: Mapped[str] = mapped_column(String(50), nullable=False)
    sentiment: Mapped[str] = mapped_column(String(20), nullable=False)
    notes: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    post: Mapped["DatasetPost"] = relationship(back_populates="annotations")
