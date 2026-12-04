from __future__ import annotations

import csv
import subprocess
import sys
import unicodedata
from datetime import date
from pathlib import Path

import pytest
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

ROOT_DIR = Path(__file__).resolve().parents[2]
SCRIPTS_DATASET_DIR = ROOT_DIR / "scripts" / "dataset"
if str(SCRIPTS_DATASET_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPTS_DATASET_DIR))

from app.models.dataset import Annotation, DatasetPost, DatasetSource
from clean import clean_dataset
from import_csv import compute_content_hash, import_csv
from report_stats import write_stats_report


def _write_fake_csv(csv_path: Path) -> None:
    """Create a FAKE TEST DATA CSV covering valid, invalid, duplicate, and Urdu rows."""
    # FAKE TEST DATA - invented test fixtures only, never real collected posts.
    fieldnames = [
        "collector",
        "platform",
        "account_name",
        "account_url",
        "post_url",
        "follower_count",
        "posted_at",
        "snapshot_at",
        "likes",
        "comments",
        "shares",
        "views",
        "text",
        "has_media",
        "notes",
    ]
    rows = [
        # 1. Valid English post with blank likes (comments present -> stays clean; likes stays NULL)
        {
            "collector": "sohaib",
            "platform": "linkedin",
            "account_name": "Fake Chai Co",
            "account_url": "https://example.invalid/fake-chai-co",
            "post_url": "https://example.invalid/posts/en-1",
            "follower_count": "1200",
            "posted_at": "2026-11-10T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "",
            "comments": "14",
            "shares": "",
            "views": "",
            "text": "Our winter blend launches across Lahore branches this Friday.",
            "has_media": "true",
            "notes": "FAKE TEST DATA: blank likes test note",
        },
        # 2. Valid Urdu-script post (older than 7 days)
        {
            "collector": "sohaib",
            "platform": "instagram",
            "account_name": "Fake Chai Co",
            "account_url": "",
            "post_url": "https://example.invalid/posts/ur-1",
            "follower_count": "1200",
            "posted_at": "2026-11-05T12:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "85",
            "comments": "9",
            "shares": "3",
            "views": "500",
            "text": "سردیوں کے نئے مشروبات اب تمام برانچز پر دستیاب ہیں۔",
            "has_media": "false",
            "notes": "",
        },
        # 3. Duplicate content_hash of row 1 (different whitespace/platform case)
        {
            "collector": "sohaib",
            "platform": "LinkedIn",
            "account_name": "Fake Chai Co",
            "account_url": "",
            "post_url": "https://example.invalid/posts/en-1-dup",
            "follower_count": "1200",
            "posted_at": "2026-11-10T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "10",
            "comments": "2",
            "shares": "",
            "views": "",
            "text": "  Our winter blend launches across Lahore branches this Friday.  ",
            "has_media": "false",
            "notes": "",
        },
        # 4. Invalid platform -> skipped & reported by import_csv
        {
            "collector": "sohaib",
            "platform": "tiktok",
            "account_name": "Fake Chai Co",
            "account_url": "",
            "post_url": "https://example.invalid/posts/bad-platform",
            "follower_count": "1200",
            "posted_at": "2026-11-10T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "5",
            "comments": "1",
            "shares": "",
            "views": "",
            "text": "FAKE TEST DATA invalid platform row",
            "has_media": "false",
            "notes": "",
        },
        # 5. Post younger than 7 days at snapshot_at -> imported raw, excluded by clean.py
        {
            "collector": "sohaib",
            "platform": "x",
            "account_name": "Fake Chai Co",
            "account_url": "",
            "post_url": "https://example.invalid/posts/too-young",
            "follower_count": "1200",
            "posted_at": "2026-11-22T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "20",
            "comments": "3",
            "shares": "1",
            "views": "",
            "text": "FAKE TEST DATA too young post for seven day window.",
            "has_media": "false",
            "notes": "",
        },
        # 6. Missing follower_count -> imported raw, excluded by clean.py
        {
            "collector": "sohaib",
            "platform": "x",
            "account_name": "Fake Bakery",
            "account_url": "",
            "post_url": "https://example.invalid/posts/no-followers",
            "follower_count": "",
            "posted_at": "2026-11-01T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "15",
            "comments": "2",
            "shares": "",
            "views": "",
            "text": "FAKE TEST DATA missing follower count row.",
            "has_media": "false",
            "notes": "",
        },
        # 7. Missing both likes and comments -> imported raw, excluded by clean.py
        {
            "collector": "sohaib",
            "platform": "linkedin",
            "account_name": "Fake Bakery",
            "account_url": "",
            "post_url": "https://example.invalid/posts/no-engagement",
            "follower_count": "900",
            "posted_at": "2026-11-01T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "",
            "comments": "",
            "shares": "4",
            "views": "",
            "text": "FAKE TEST DATA missing likes and comments row.",
            "has_media": "false",
            "notes": "",
        },
        # 8. Empty text -> imported raw, excluded by clean.py
        {
            "collector": "sohaib",
            "platform": "instagram",
            "account_name": "Fake Bakery",
            "account_url": "",
            "post_url": "https://example.invalid/posts/empty-text",
            "follower_count": "900",
            "posted_at": "2026-11-01T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "11",
            "comments": "1",
            "shares": "",
            "views": "",
            "text": "   ",
            "has_media": "true",
            "notes": "",
        },
        # 9. Distinct text but duplicate post_url of row 1 -> excluded by clean.py
        {
            "collector": "sohaib",
            "platform": "linkedin",
            "account_name": "Fake Chai Co",
            "account_url": "",
            "post_url": "https://example.invalid/posts/en-1",
            "follower_count": "1200",
            "posted_at": "2026-11-10T10:00:00Z",
            "snapshot_at": "2026-11-25T10:00:00Z",
            "likes": "30",
            "comments": "5",
            "shares": "",
            "views": "",
            "text": "FAKE TEST DATA duplicate post_url with different body text.",
            "has_media": "false",
            "notes": "",
        },
    ]

    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def test_content_hash_is_stable_and_nfc_aware() -> None:
    # FAKE TEST DATA
    nfc_urdu = unicodedata.normalize("NFC", "آج لاہور میں نئی چائے")
    nfd_urdu = unicodedata.normalize("NFD", nfc_urdu)
    assert nfc_urdu != nfd_urdu

    hash_nfc = compute_content_hash("instagram", nfc_urdu)
    hash_nfd = compute_content_hash("instagram", f"  {nfd_urdu}  ")
    assert len(hash_nfc) == 64
    assert hash_nfc == hash_nfd
    assert hash_nfc != compute_content_hash("x", nfc_urdu)


def test_dataset_pipeline_end_to_end_and_constraints(
    db_session: Session,
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
) -> None:
    # FAKE TEST DATA
    csv_path = tmp_path / "fake_dataset.csv"
    _write_fake_csv(csv_path)

    # First import
    first_import = import_csv(
        db_session,
        csv_path,
        source_name="FAKE TEST DATA Manual Source",
        access_method="manual",
        terms_basis="FAKE TEST DATA fixture",
    )
    captured = capsys.readouterr().out
    assert first_import["read"] == 9
    assert first_import["inserted"] == 7
    assert first_import["duplicates"] == 1
    assert first_import["invalid"] == 1
    assert first_import["invalid_rows"][0]["row"] == 5
    assert "tiktok" in first_import["invalid_rows"][0]["reason"]
    assert "Invalid row 5" in captured
    assert "Warning: row 2 has non-empty account_url, notes" in captured

    # Second import of the exact same file creates no duplicates
    second_import = import_csv(
        db_session,
        csv_path,
        source_name="FAKE TEST DATA Manual Source",
    )
    assert second_import["read"] == 9
    assert second_import["inserted"] == 0
    assert second_import["duplicates"] == 8
    assert second_import["invalid"] == 1
    assert second_import["source_id"] == first_import["source_id"]

    sources = db_session.scalars(select(DatasetSource)).all()
    assert len(sources) == 1

    # Verify blank metrics stayed NULL (never 0) and Urdu text round-tripped unchanged
    en_post = db_session.scalar(
        select(DatasetPost).where(
            DatasetPost.post_url == "https://example.invalid/posts/en-1",
            DatasetPost.platform == "linkedin",
            DatasetPost.text.like("%winter blend%"),
        )
    )
    assert en_post is not None
    assert en_post.status == "raw"
    assert en_post.likes is None
    assert en_post.shares is None
    assert en_post.views is None
    assert en_post.comments == 14

    urdu_expected = "سردیوں کے نئے مشروبات اب تمام برانچز پر دستیاب ہیں۔"
    ur_post = db_session.scalar(
        select(DatasetPost).where(
            DatasetPost.post_url == "https://example.invalid/posts/ur-1"
        )
    )
    assert ur_post is not None
    assert ur_post.text == urdu_expected

    # Clean dataset
    clean_first = clean_dataset(db_session)
    assert clean_first["processed"] == 7
    assert clean_first["clean"] == 2
    assert clean_first["excluded"] == 5
    assert clean_first["language_detect_used"] is True
    assert clean_first["exclusion_reasons"] == {
        "duplicate_post_url": 1,
        "empty_text": 1,
        "missing_follower_count": 1,
        "missing_likes_and_comments": 1,
        "post_younger_than_7_days": 1,
    }

    # Idempotency check
    clean_second = clean_dataset(db_session)
    assert clean_second["processed"] == 0
    assert clean_second["clean"] == 0
    assert clean_second["excluded"] == 0

    db_session.expire_all()
    en_post = db_session.get(DatasetPost, en_post.id)
    ur_post = db_session.get(DatasetPost, ur_post.id)
    assert en_post is not None and ur_post is not None
    assert en_post.status == "clean"
    assert en_post.language_detected == "en"
    assert en_post.likes is None
    assert ur_post.status == "clean"
    assert ur_post.language_detected == "ur"
    assert ur_post.text == urdu_expected

    # Write stats report to tmp_path (never docs/evidence)
    report_path = write_stats_report(
        db_session,
        output_dir=tmp_path,
        report_date=date(2026, 12, 5),
    )
    assert report_path.name == "dataset_stats_2026-12-05.md"
    assert report_path.parent == tmp_path
    report_text = report_path.read_text(encoding="utf-8")

    assert "**Total posts:** 7" in report_text
    assert "| clean | 2 |" in report_text
    assert "| excluded | 5 |" in report_text
    assert "| Fake Chai Co | linkedin |" in report_text
    assert "LOW (<10 clean)" in report_text
    assert "post_younger_than_7_days" in report_text
    # Ensure no post text or post URLs appear in report
    assert "winter blend" not in report_text
    assert urdu_expected not in report_text
    assert "example.invalid" not in report_text

    # Bad annotation label raises IntegrityError and session remains usable afterwards
    bad_annotation = Annotation(
        dataset_post_id=en_post.id,
        annotator="sohaib",
        language_label="klingon",
        content_type="promotional",
        sentiment="positive",
    )
    db_session.add(bad_annotation)
    with pytest.raises(IntegrityError):
        db_session.flush()
    db_session.rollback()

    # Session still works afterwards: can query and insert valid annotation
    reloaded = db_session.get(DatasetPost, en_post.id)
    assert reloaded is not None
    valid_annotation = Annotation(
        dataset_post_id=reloaded.id,
        annotator="sohaib",
        language_label="en",
        content_type="promotional",
        sentiment="positive",
    )
    db_session.add(valid_annotation)
    db_session.commit()
    assert valid_annotation.id is not None


def test_dataset_scripts_cli_help_from_backend_dir() -> None:
    backend_dir = ROOT_DIR / "backend"
    for script_name in ("import_csv.py", "clean.py", "report_stats.py"):
        proc = subprocess.run(
            [sys.executable, f"../scripts/dataset/{script_name}", "--help"],
            cwd=backend_dir,
            capture_output=True,
            text=True,
            check=False,
        )
        assert proc.returncode == 0, proc.stderr
