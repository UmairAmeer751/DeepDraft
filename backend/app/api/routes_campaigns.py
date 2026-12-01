from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.generation import Campaign, GeneratedPost, GenerationRun
from app.repositories import campaign_repo
from app.schemas.campaign import CampaignCreate, CampaignOut, CampaignSummary, RunSummary
from app.schemas.common import ErrorInfo
from app.schemas.generation import FormatCheck, Score
from app.schemas.generation import GeneratedPost as GeneratedPostSchema
from app.schemas.generation import GenerationRun as GenerationRunSchema

router = APIRouter(prefix="/campaigns", tags=["campaigns"])


def _not_found(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"code": "not_found", "message": message},
    )


def _to_generated_post(post: GeneratedPost) -> GeneratedPostSchema:
    """Map an ORM GeneratedPost into a GeneratedPost response schema."""
    return GeneratedPostSchema(
        id=post.id,
        run_id=post.run_id,
        platform=post.platform,
        language_mode=post.language_mode,
        text=post.text,
        hashtags=list(post.hashtags or []),
        char_count=post.char_count,
        format_checks=[FormatCheck.model_validate(item) for item in (post.format_checks or [])],
        score=Score.model_validate(post.score) if post.score is not None else None,
        edited=post.edited,
        publish_status=post.publish_status,
        created_at=post.created_at,
        updated_at=post.updated_at,
    )


def _to_generation_run(run: GenerationRun) -> GenerationRunSchema:
    """Map an ORM GenerationRun and its posts into a GenerationRun response schema."""
    error = (
        ErrorInfo(
            code=run.error_code or "unknown_error",
            message="" if run.error_message is None else run.error_message,
        )
        if run.error_code is not None or run.error_message is not None
        else None
    )
    posts = sorted(run.generated_posts, key=lambda post: post.id)
    return GenerationRunSchema(
        id=run.id,
        campaign_id=run.campaign_id,
        language_mode=run.language_mode,
        status=run.status,
        provider=run.provider,
        model=run.model,
        prompt_version=run.prompt_version,
        error=error,
        latency_ms=run.latency_ms,
        created_at=run.created_at,
        posts=[_to_generated_post(post) for post in posts],
    )


def _to_campaign_out(
    campaign: Campaign,
    selected_run: GenerationRun | None = None,
) -> CampaignOut:
    """Map an ORM Campaign, its brand, and runs into a CampaignOut response."""
    runs_sorted = sorted(campaign.generation_runs, key=lambda run: (run.created_at, run.id))
    run_for_latest = selected_run if selected_run is not None else (runs_sorted[-1] if runs_sorted else None)
    return CampaignOut(
        id=campaign.id,
        brand_id=campaign.brand_id,
        brand_name=campaign.brand.name,
        topic=campaign.topic,
        key_message=campaign.key_message,
        objective=campaign.objective,
        audience="" if campaign.audience is None else campaign.audience,
        cta="" if campaign.cta is None else campaign.cta,
        platforms=list(campaign.platforms or []),
        language_mode=campaign.language_mode,
        created_at=campaign.created_at,
        latest_run=_to_generation_run(run_for_latest) if run_for_latest is not None else None,
        runs=[
            RunSummary(
                id=run.id,
                language_mode=run.language_mode,
                status=run.status,
                created_at=run.created_at,
            )
            for run in runs_sorted
        ],
    )


@router.post("", response_model=CampaignOut, status_code=status.HTTP_201_CREATED)
def create_campaign(payload: CampaignCreate, db: Session = Depends(get_db)) -> CampaignOut:
    """Create a new campaign brief for an existing brand."""
    campaign = campaign_repo.create_campaign(db, payload)
    if campaign is None:
        raise _not_found(f"Brand {payload.brand_id} not found")
    return _to_campaign_out(campaign)


@router.get("", response_model=list[CampaignSummary])
def list_campaigns(
    brand_id: int | None = None,
    db: Session = Depends(get_db),
) -> list[CampaignSummary]:
    """List campaigns ordered newest first, optionally filtered by brand_id."""
    rows = campaign_repo.list_campaigns(db, brand_id=brand_id)
    return [
        CampaignSummary(
            id=campaign.id,
            brand_id=campaign.brand_id,
            brand_name=campaign.brand.name,
            topic=campaign.topic,
            language_mode=campaign.language_mode,
            latest_run_status=latest_status,
            created_at=campaign.created_at,
        )
        for campaign, latest_status in rows
    ]


@router.get("/{campaign_id}", response_model=CampaignOut)
def get_campaign(
    campaign_id: int,
    run_id: int | None = None,
    db: Session = Depends(get_db),
) -> CampaignOut:
    """Fetch a campaign with its runs summary and latest (or requested) run detail."""
    campaign = campaign_repo.get_campaign_detail(db, campaign_id, run_id=run_id)
    if campaign is None:
        raise _not_found(f"Campaign {campaign_id} not found")

    selected_run: GenerationRun | None = None
    if run_id is not None:
        selected_run = next((run for run in campaign.generation_runs if run.id == run_id), None)
        if selected_run is None:
            raise _not_found(f"Run {run_id} not found for campaign {campaign_id}")

    return _to_campaign_out(campaign, selected_run=selected_run)
