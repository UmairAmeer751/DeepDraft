from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.brand import Brand
from app.models.generation import Campaign, GenerationRun
from app.schemas.campaign import CampaignCreate


def create_campaign(db: Session, payload: CampaignCreate) -> Campaign | None:
    """Persist a new campaign if its brand exists, or return None if brand is missing."""
    brand = db.get(Brand, payload.brand_id)
    if brand is None:
        return None

    campaign = Campaign(
        brand_id=payload.brand_id,
        topic=payload.topic,
        objective=payload.objective,
        audience=payload.audience,
        key_message=payload.key_message,
        cta=payload.cta,
        platforms=list(payload.platforms),
        language_mode=payload.language_mode,
    )
    db.add(campaign)
    db.commit()
    loaded = get_campaign_detail(db, campaign.id)
    assert loaded is not None
    return loaded


def get_campaign_with_brand(db: Session, campaign_id: int) -> Campaign | None:
    """Return a campaign with its Brand and ordered Brand.examples eager-loaded, or None."""
    stmt = (
        select(Campaign)
        .options(selectinload(Campaign.brand).selectinload(Brand.examples))
        .where(Campaign.id == campaign_id)
    )
    campaign = db.scalar(stmt)
    if campaign is None:
        return None
    campaign.brand.examples.sort(key=lambda ex: ex.id)
    return campaign


def get_campaign_detail(
    db: Session,
    campaign_id: int,
    run_id: int | None = None,
) -> Campaign | None:
    """Return a campaign with its brand, ordered generation runs, and ordered posts, or None."""
    stmt = (
        select(Campaign)
        .options(
            selectinload(Campaign.brand),
            selectinload(Campaign.generation_runs).selectinload(GenerationRun.generated_posts),
        )
        .where(Campaign.id == campaign_id)
    )
    campaign = db.scalar(stmt)
    if campaign is None:
        return None

    campaign.generation_runs.sort(key=lambda run: (run.created_at, run.id))
    for run in campaign.generation_runs:
        run.generated_posts.sort(key=lambda post: post.id)
    return campaign


def list_campaigns(
    db: Session,
    brand_id: int | None = None,
) -> list[tuple[Campaign, str | None]]:
    """Return campaigns paired with their latest generation run status, newest first."""
    latest_status_subq = (
        select(GenerationRun.status)
        .where(GenerationRun.campaign_id == Campaign.id)
        .order_by(GenerationRun.created_at.desc(), GenerationRun.id.desc())
        .limit(1)
        .correlate(Campaign)
        .scalar_subquery()
    )
    stmt = (
        select(Campaign, latest_status_subq.label("latest_run_status"))
        .options(selectinload(Campaign.brand))
        .order_by(Campaign.id.desc())
    )
    if brand_id is not None:
        stmt = stmt.where(Campaign.brand_id == brand_id)

    rows = db.execute(stmt).all()
    return [(campaign, latest_status) for campaign, latest_status in rows]
