from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BACKEND_DIR = ROOT / "backend"
SCRIPTS_DIR = ROOT / "scripts"
for path in (BACKEND_DIR, SCRIPTS_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))

from sqlalchemy.orm import Session

from app.repositories.brand_repo import create_brand, list_brands
from app.schemas.brand import BrandCreate
from seed_data import SEED_BRANDS


def seed(db: Session) -> dict[str, list[str]]:
    """Insert fictional demo brands from SEED_BRANDS if not already present."""
    existing_names = {brand.name for brand, _ in list_brands(db)}
    created: list[str] = []
    skipped: list[str] = []

    for entry in SEED_BRANDS:
        payload = BrandCreate.model_validate(entry)
        if payload.name in existing_names:
            skipped.append(payload.name)
            continue
        create_brand(db, payload)
        existing_names.add(payload.name)
        created.append(payload.name)

    return {"created": created, "skipped": skipped}


if __name__ == "__main__":
    from app.core.db import SessionLocal

    db = SessionLocal()
    try:
        result = seed(db)
        print(f"Created: {result['created']}")
        print(f"Skipped: {result['skipped']}")
    finally:
        db.close()
