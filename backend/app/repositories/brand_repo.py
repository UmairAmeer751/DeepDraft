from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, selectinload

from app.models.brand import Brand, BrandExample
from app.schemas.brand import BrandCreate


def create_brand(db: Session, payload: BrandCreate) -> Brand:
    """Persist a new brand profile along with any initial example posts."""
    brand = Brand(
        name=payload.name,
        industry=payload.industry,
        audience=payload.audience,
        tone=list(payload.tone),
        language_preference=payload.language_preference,
        guidelines=payload.guidelines,
        prohibited_phrases=list(payload.prohibited_phrases),
        examples=[
            BrandExample(platform=ex.platform, text=ex.text)
            for ex in payload.example_posts
        ],
    )
    db.add(brand)
    db.commit()
    loaded = get_brand(db, brand.id)
    assert loaded is not None
    return loaded


def list_brands(db: Session) -> list[tuple[Brand, int]]:
    """Return all brands paired with their example counts, newest first."""
    example_count = func.count(BrandExample.id).label("example_count")
    stmt = (
        select(Brand, example_count)
        .outerjoin(BrandExample, BrandExample.brand_id == Brand.id)
        .group_by(Brand.id)
        .order_by(Brand.id.desc())
    )
    rows = db.execute(stmt).all()
    return [(brand, int(count)) for brand, count in rows]


def get_brand(db: Session, brand_id: int) -> Brand | None:
    """Return a single brand with its example posts ordered by id, or None."""
    stmt = (
        select(Brand)
        .options(selectinload(Brand.examples))
        .where(Brand.id == brand_id)
    )
    brand = db.scalar(stmt)
    if brand is None:
        return None
    brand.examples.sort(key=lambda ex: ex.id)
    return brand


def update_brand(db: Session, brand_id: int, payload: BrandCreate) -> Brand | None:
    """Replace a brand profile and its example posts, or return None if missing."""
    brand = get_brand(db, brand_id)
    if brand is None:
        return None

    brand.name = payload.name
    brand.industry = payload.industry
    brand.audience = payload.audience
    brand.tone = list(payload.tone)
    brand.language_preference = payload.language_preference
    brand.guidelines = payload.guidelines
    brand.prohibited_phrases = list(payload.prohibited_phrases)

    brand.examples.clear()
    db.flush()
    brand.examples.extend(
        BrandExample(platform=ex.platform, text=ex.text)
        for ex in payload.example_posts
    )

    db.commit()
    db.expire(brand)
    return get_brand(db, brand.id)
