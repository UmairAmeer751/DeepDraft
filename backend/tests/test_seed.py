from __future__ import annotations

import re
import sys
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

SCRIPTS_DIR = Path(__file__).resolve().parents[2] / "scripts"
if str(SCRIPTS_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DIR))

from app.models.brand import Brand, BrandExample
from app.repositories.brand_repo import get_brand, list_brands
from seed import seed
from seed_data import SEED_BRANDS

URDU_SCRIPT_RE = re.compile(r"[\u0600-\u06FF]")


def test_seed_is_idempotent_and_preserves_seed_data(db_session: Session) -> None:
    expected_names = [entry["name"] for entry in SEED_BRANDS]
    expected_texts_by_name = {
        entry["name"]: [ex["text"] for ex in entry["example_posts"]]
        for entry in SEED_BRANDS
    }

    first_result = seed(db_session)
    assert first_result["created"] == expected_names
    assert first_result["skipped"] == []

    second_result = seed(db_session)
    assert second_result["created"] == []
    assert second_result["skipped"] == expected_names

    brands = db_session.scalars(select(Brand)).all()
    examples = db_session.scalars(select(BrandExample)).all()
    assert len(brands) == 2
    assert len(examples) == 10

    brand_counts = list_brands(db_session)
    assert len(brand_counts) == 2
    assert all(count == 5 for _, count in brand_counts)

    roman_ur_brands = [b for b in brands if b.language_preference == "roman_ur"]
    assert len(roman_ur_brands) == 1

    for brand in brands:
        assert "(fictional demo)" in brand.name
        loaded = get_brand(db_session, brand.id)
        assert loaded is not None
        assert len(loaded.examples) == 5
        stored_texts = [ex.text for ex in loaded.examples]
        assert stored_texts == expected_texts_by_name[brand.name]

        if brand.language_preference == "roman_ur":
            for ex in loaded.examples:
                assert not URDU_SCRIPT_RE.search(ex.text)
