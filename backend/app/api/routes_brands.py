from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.models.brand import Brand
from app.repositories import brand_repo
from app.schemas.brand import BrandCreate, BrandOut, BrandSummary, ExamplePostOut

router = APIRouter(prefix="/brands", tags=["brands"])


def _not_found(brand_id: int) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"code": "not_found", "message": f"Brand {brand_id} not found"},
    )


def _to_brand_out(brand: Brand) -> BrandOut:
    """Map an ORM Brand and its loaded examples into a BrandOut response."""
    examples = sorted(brand.examples, key=lambda ex: ex.id)
    return BrandOut(
        id=brand.id,
        name=brand.name,
        industry=brand.industry,
        audience=brand.audience,
        tone=list(brand.tone or []),
        language_preference=brand.language_preference,
        guidelines="" if brand.guidelines is None else brand.guidelines,
        prohibited_phrases=list(brand.prohibited_phrases or []),
        example_posts=[
            ExamplePostOut(id=ex.id, platform=ex.platform, text=ex.text)
            for ex in examples
        ],
        created_at=brand.created_at,
        updated_at=brand.updated_at,
    )


@router.post("", response_model=BrandOut, status_code=status.HTTP_201_CREATED)
def create_brand(payload: BrandCreate, db: Session = Depends(get_db)) -> BrandOut:
    """Create a new brand profile."""
    brand = brand_repo.create_brand(db, payload)
    return _to_brand_out(brand)


@router.get("", response_model=list[BrandSummary])
def list_brands(db: Session = Depends(get_db)) -> list[BrandSummary]:
    """List all brand profiles ordered newest first."""
    rows = brand_repo.list_brands(db)
    return [
        BrandSummary(
            id=brand.id,
            name=brand.name,
            industry=brand.industry,
            language_preference=brand.language_preference,
            example_count=example_count,
            created_at=brand.created_at,
        )
        for brand, example_count in rows
    ]


@router.get("/{brand_id}", response_model=BrandOut)
def get_brand(brand_id: int, db: Session = Depends(get_db)) -> BrandOut:
    """Fetch a single brand profile with its example posts."""
    brand = brand_repo.get_brand(db, brand_id)
    if brand is None:
        raise _not_found(brand_id)
    return _to_brand_out(brand)


@router.put("/{brand_id}", response_model=BrandOut)
def update_brand(
    brand_id: int,
    payload: BrandCreate,
    db: Session = Depends(get_db),
) -> BrandOut:
    """Replace an existing brand profile and its example posts."""
    brand = brand_repo.update_brand(db, brand_id, payload)
    if brand is None:
        raise _not_found(brand_id)
    return _to_brand_out(brand)
