from __future__ import annotations

from datetime import datetime
from typing import TYPE_CHECKING, Any, Optional

from sqlalchemy import Boolean, CheckConstraint, DateTime, ForeignKey, Integer, String, Text, func
from sqlalchemy import text as sa_text
from sqlalchemy.dialects.postgresql import JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.db import Base

if TYPE_CHECKING:
    from app.models.brand import Brand


class Campaign(Base):
    """Campaign brief submitted for a brand."""

    __tablename__ = "campaigns"
    __table_args__ = (
        CheckConstraint(
            "language_mode IN ('en','ur','roman_ur')",
            name="ck_campaigns_language_mode",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    brand_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("brands.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    topic: Mapped[str] = mapped_column(String(500), nullable=False)
    objective: Mapped[str] = mapped_column(String(50), nullable=False)
    audience: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    key_message: Mapped[str] = mapped_column(Text, nullable=False)
    cta: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    platforms: Mapped[list[str]] = mapped_column(JSONB, nullable=False)
    language_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    brand: Mapped["Brand"] = relationship(back_populates="campaigns")
    generation_runs: Mapped[list["GenerationRun"]] = relationship(
        back_populates="campaign",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class GenerationRun(Base):
    """Single execution of post generation for a campaign."""

    __tablename__ = "generation_runs"
    __table_args__ = (
        CheckConstraint(
            "language_mode IN ('en','ur','roman_ur')",
            name="ck_generation_runs_language_mode",
        ),
        CheckConstraint(
            "status IN ('success','partial','failed')",
            name="ck_generation_runs_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    campaign_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("campaigns.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    language_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    provider: Mapped[str] = mapped_column(String(50), nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    prompt_version: Mapped[str] = mapped_column(String(50), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False)
    error_code: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    latency_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    campaign: Mapped["Campaign"] = relationship(back_populates="generation_runs")
    generated_posts: Mapped[list["GeneratedPost"]] = relationship(
        back_populates="run",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class GeneratedPost(Base):
    """Platform-specific post produced by a generation run."""

    __tablename__ = "generated_posts"
    __table_args__ = (
        CheckConstraint(
            "platform IN ('linkedin','instagram','x')",
            name="ck_generated_posts_platform",
        ),
        CheckConstraint(
            "language_mode IN ('en','ur','roman_ur')",
            name="ck_generated_posts_language_mode",
        ),
        CheckConstraint(
            "publish_status IN ('draft','simulated')",
            name="ck_generated_posts_publish_status",
        ),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    run_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("generation_runs.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    platform: Mapped[str] = mapped_column(String(20), nullable=False)
    language_mode: Mapped[str] = mapped_column(String(20), nullable=False)
    text: Mapped[str] = mapped_column(Text, nullable=False)
    hashtags: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=sa_text("'[]'::jsonb"),
    )
    char_count: Mapped[int] = mapped_column(Integer, nullable=False)
    format_checks: Mapped[list[dict[str, Any]]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=sa_text("'[]'::jsonb"),
    )
    score: Mapped[Optional[dict[str, Any]]] = mapped_column(JSONB, nullable=True)
    edited: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        server_default=sa_text("false"),
    )
    publish_status: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        default="draft",
        server_default=sa_text("'draft'"),
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
        onupdate=func.now(),
    )

    run: Mapped["GenerationRun"] = relationship(back_populates="generated_posts")
    revisions: Mapped[list["PostRevision"]] = relationship(
        back_populates="post",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )


class PostRevision(Base):
    """Historical snapshot of a generated post prior to an edit."""

    __tablename__ = "post_revisions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    post_id: Mapped[int] = mapped_column(
        Integer,
        ForeignKey("generated_posts.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    previous_text: Mapped[str] = mapped_column(Text, nullable=False)
    previous_hashtags: Mapped[list[str]] = mapped_column(
        JSONB,
        nullable=False,
        default=list,
        server_default=sa_text("'[]'::jsonb"),
    )
    edited_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    post: Mapped["GeneratedPost"] = relationship(back_populates="revisions")
