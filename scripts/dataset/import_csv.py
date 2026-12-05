from __future__ import annotations

import argparse
import csv
import hashlib
import sys
import unicodedata
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.dataset import DatasetPost, DatasetSource

VALID_PLATFORMS = frozenset({"linkedin", "instagram", "x"})
REQUIRED_COLUMNS = frozenset(
    {
        "collector",
        "platform",
        "account_name",
        "post_url",
        "follower_count",
        "posted_at",
        "snapshot_at",
        "text",
    }
)
IGNORED_OPTIONAL_COLUMNS = ("account_url", "notes")


def normalize_text(text: str) -> str:
    """Return NFC-normalised, whitespace-trimmed text."""
    return unicodedata.normalize("NFC", text).strip()


def compute_content_hash(platform: str, text: str) -> str:
    """Compute SHA-256 hex digest of 'platform|NFC-normalised-trimmed-text'."""
    normalized_platform = platform.strip().lower()
    normalized_text = normalize_text(text)
    payload = f"{normalized_platform}|{normalized_text}".encode("utf-8")
    return hashlib.sha256(payload).hexdigest()


def _parse_datetime(raw: str, *, field_name: str, required: bool) -> datetime | None:
    value = raw.strip()
    if not value:
        if required:
            raise ValueError(f"missing {field_name}")
        return None

    iso_candidate = value[:-1] + "+00:00" if value.endswith("Z") else value
    try:
        dt = datetime.fromisoformat(iso_candidate)
    except ValueError:
        parsed = None
        for fmt in (
            "%Y-%m-%d %H:%M:%S",
            "%Y-%m-%d %H:%M",
            "%Y-%m-%d",
            "%d/%m/%Y %H:%M",
            "%d/%m/%Y",
            "%m/%d/%Y %H:%M",
            "%m/%d/%Y",
        ):
            try:
                parsed = datetime.strptime(value, fmt)
                break
            except ValueError:
                continue
        if parsed is None:
            raise ValueError(f"invalid {field_name}: {value!r}")
        dt = parsed

    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt


def _parse_optional_int(raw: str | None, *, field_name: str) -> int | None:
    if raw is None:
        return None
    value = raw.strip()
    if not value:
        return None
    cleaned = value.replace(",", "")
    try:
        parsed = int(cleaned)
    except ValueError as exc:
        raise ValueError(f"invalid integer for {field_name}: {value!r}") from exc
    if parsed < 0:
        raise ValueError(f"negative integer for {field_name}: {value!r}")
    return parsed


def _parse_bool(raw: str | None, *, field_name: str = "has_media") -> bool:
    if raw is None:
        return False
    value = raw.strip().lower()
    if not value or value in {"false", "0", "no", "n"}:
        return False
    if value in {"true", "1", "yes", "y"}:
        return True
    raise ValueError(f"invalid boolean for {field_name}: {raw!r}")


def get_or_create_source(
    db: Session,
    *,
    source_name: str,
    access_method: str = "manual",
    terms_basis: str = "Manual public brand collection for academic research",
) -> DatasetSource:
    """Return existing DatasetSource by name or create a new one."""
    source = db.scalar(select(DatasetSource).where(DatasetSource.name == source_name))
    if source is not None:
        return source

    source = DatasetSource(
        name=source_name,
        platform=None,
        access_method=access_method,
        terms_basis=terms_basis,
    )
    db.add(source)
    db.flush()
    return source


def import_csv(
    db: Session,
    csv_path: str | Path,
    *,
    source_name: str,
    access_method: str = "manual",
    terms_basis: str = "Manual public brand collection for academic research",
) -> dict[str, Any]:
    """Import a collected CSV file into dataset_posts as status='raw'."""
    path = Path(csv_path)
    if not path.is_file():
        raise FileNotFoundError(f"CSV file not found: {path}")

    source = get_or_create_source(
        db,
        source_name=source_name,
        access_method=access_method,
        terms_basis=terms_basis,
    )

    existing_hashes: set[str] = set(db.scalars(select(DatasetPost.content_hash)).all())

    counts: dict[str, Any] = {
        "read": 0,
        "inserted": 0,
        "duplicates": 0,
        "invalid": 0,
        "invalid_rows": [],
        "warnings": [],
        "source_id": source.id,
    }

    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if reader.fieldnames is None:
            raise ValueError("CSV file has no header row")

        field_set = {col.strip() for col in reader.fieldnames if col is not None}
        missing = sorted(REQUIRED_COLUMNS - field_set)
        if missing:
            raise ValueError(f"CSV missing required columns: {', '.join(missing)}")

        for row_num, raw_row in enumerate(reader, start=2):
            counts["read"] += 1
            row = {
                (k.strip() if k is not None else ""): (v if v is not None else "")
                for k, v in raw_row.items()
            }

            ignored_present = [
                col for col in IGNORED_OPTIONAL_COLUMNS if row.get(col, "").strip()
            ]
            if ignored_present:
                warning_msg = (
                    f"Warning: row {row_num} has non-empty {', '.join(ignored_present)} "
                    "value(s) that are ignored (not stored in dataset_posts)"
                )
                counts["warnings"].append(warning_msg)
                print(warning_msg)

            try:
                platform = row["platform"].strip().lower()
                if platform not in VALID_PLATFORMS:
                    raise ValueError(f"invalid platform: {row['platform']!r}")

                collector = row["collector"].strip()
                if not collector:
                    raise ValueError("missing collector")

                account_name = row["account_name"].strip()
                if not account_name:
                    raise ValueError("missing account_name")

                snapshot_at = _parse_datetime(
                    row["snapshot_at"], field_name="snapshot_at", required=True
                )
                assert snapshot_at is not None
                posted_at = _parse_datetime(
                    row["posted_at"], field_name="posted_at", required=False
                )

                follower_count = _parse_optional_int(
                    row.get("follower_count"), field_name="follower_count"
                )
                likes = _parse_optional_int(row.get("likes"), field_name="likes")
                comments = _parse_optional_int(
                    row.get("comments"), field_name="comments"
                )
                shares = _parse_optional_int(row.get("shares"), field_name="shares")
                views = _parse_optional_int(row.get("views"), field_name="views")
                has_media = _parse_bool(row.get("has_media"))
            except ValueError as exc:
                counts["invalid"] += 1
                reason = str(exc)
                counts["invalid_rows"].append({"row": row_num, "reason": reason})
                print(f"Invalid row {row_num}: {reason}")
                continue

            raw_text = row["text"]
            nfc_text = unicodedata.normalize("NFC", raw_text)
            content_hash = compute_content_hash(platform, nfc_text)

            if content_hash in existing_hashes:
                counts["duplicates"] += 1
                continue

            post_url = row["post_url"].strip() or None
            account_type = row.get("account_type", "").strip() or None
            platform_post_id = row.get("platform_post_id", "").strip() or None

            post = DatasetPost(
                source_id=source.id,
                platform=platform,
                post_url=post_url,
                platform_post_id=platform_post_id,
                account_name=account_name,
                account_type=account_type,
                follower_count=follower_count,
                posted_at=posted_at,
                snapshot_at=snapshot_at,
                likes=likes,
                comments=comments,
                shares=shares,
                views=views,
                text=nfc_text,
                has_media=has_media,
                content_hash=content_hash,
                status="raw",
                collected_by=collector,
            )
            db.add(post)
            existing_hashes.add(content_hash)
            counts["inserted"] += 1

    db.commit()
    return counts


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Import collected dataset CSV into dataset_posts as status='raw'."
    )
    parser.add_argument("csv_file", help="Path to the CSV file to import.")
    parser.add_argument(
        "--source-name",
        required=True,
        help="Name of the DatasetSource record to use or create.",
    )
    parser.add_argument(
        "--access-method",
        default="manual",
        help="Access method for DatasetSource if created (default: manual).",
    )
    parser.add_argument(
        "--terms-basis",
        default="Manual public brand collection for academic research",
        help="Permission/terms basis for DatasetSource if created.",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    from app.core.db import SessionLocal

    parser = _build_parser()
    args = parser.parse_args(argv)

    db = SessionLocal()
    try:
        result = import_csv(
            db,
            args.csv_file,
            source_name=args.source_name,
            access_method=args.access_method,
            terms_basis=args.terms_basis,
        )
    finally:
        db.close()

    print(
        "Import summary: "
        f"read={result['read']} "
        f"inserted={result['inserted']} "
        f"duplicates={result['duplicates']} "
        f"invalid={result['invalid']}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
