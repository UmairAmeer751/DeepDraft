from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
BACKEND_DIR = ROOT / "backend"
if str(BACKEND_DIR) not in sys.path:
    sys.path.insert(0, str(BACKEND_DIR))

from sqlalchemy import case, func, select
from sqlalchemy.orm import Session

from app.models.dataset import DatasetPost, DatasetSource

DEFAULT_OUTPUT_DIR = ROOT / "docs" / "evidence"
MIN_CLEAN_POSTS_PER_ACCOUNT = 10


def collect_stats(db: Session) -> dict[str, Any]:
    """Compute aggregate-only dataset counts (never post text or URLs)."""
    total_posts = int(db.scalar(select(func.count(DatasetPost.id))) or 0)

    by_status = [
        {"status": status, "count": int(count)}
        for status, count in db.execute(
            select(DatasetPost.status, func.count(DatasetPost.id))
            .group_by(DatasetPost.status)
            .order_by(DatasetPost.status.asc())
        ).all()
    ]

    by_platform = [
        {"platform": platform, "count": int(count)}
        for platform, count in db.execute(
            select(DatasetPost.platform, func.count(DatasetPost.id))
            .group_by(DatasetPost.platform)
            .order_by(DatasetPost.platform.asc())
        ).all()
    ]

    by_language = [
        {"language_detected": lang or "NULL", "count": int(count)}
        for lang, count in db.execute(
            select(DatasetPost.language_detected, func.count(DatasetPost.id))
            .group_by(DatasetPost.language_detected)
            .order_by(DatasetPost.language_detected.asc())
        ).all()
    ]

    by_source = [
        {
            "source_name": name,
            "access_method": access_method,
            "count": int(count),
        }
        for name, access_method, count in db.execute(
            select(
                DatasetSource.name,
                DatasetSource.access_method,
                func.count(DatasetPost.id),
            )
            .outerjoin(DatasetPost, DatasetPost.source_id == DatasetSource.id)
            .group_by(DatasetSource.id, DatasetSource.name, DatasetSource.access_method)
            .order_by(DatasetSource.name.asc())
        ).all()
    ]

    by_exclusion_reason = [
        {"exclusion_reason": reason or "unspecified", "count": int(count)}
        for reason, count in db.execute(
            select(DatasetPost.exclusion_reason, func.count(DatasetPost.id))
            .where(DatasetPost.status == "excluded")
            .group_by(DatasetPost.exclusion_reason)
            .order_by(DatasetPost.exclusion_reason.asc())
        ).all()
    ]

    clean_sum = func.sum(case((DatasetPost.status == "clean", 1), else_=0))
    excluded_sum = func.sum(case((DatasetPost.status == "excluded", 1), else_=0))
    raw_sum = func.sum(case((DatasetPost.status == "raw", 1), else_=0))

    by_account = [
        {
            "account_name": account_name,
            "platform": platform,
            "total": int(total or 0),
            "clean": int(clean or 0),
            "excluded": int(excluded or 0),
            "raw": int(raw or 0),
            "below_min_clean": int(clean or 0) < MIN_CLEAN_POSTS_PER_ACCOUNT,
        }
        for account_name, platform, total, clean, excluded, raw in db.execute(
            select(
                DatasetPost.account_name,
                DatasetPost.platform,
                func.count(DatasetPost.id),
                clean_sum,
                excluded_sum,
                raw_sum,
            )
            .group_by(DatasetPost.account_name, DatasetPost.platform)
            .order_by(DatasetPost.account_name.asc(), DatasetPost.platform.asc())
        ).all()
    ]

    return {
        "total_posts": total_posts,
        "by_status": by_status,
        "by_platform": by_platform,
        "by_language": by_language,
        "by_source": by_source,
        "by_exclusion_reason": by_exclusion_reason,
        "by_account": by_account,
    }


def render_stats_markdown(
    stats: dict[str, Any], *, report_date: date | None = None
) -> str:
    """Render aggregate dataset statistics to Markdown without post text or URLs."""
    day = report_date or date.today()
    lines: list[str] = [
        f"# DeepDraft Dataset Statistics ({day.isoformat()})",
        "",
        "Aggregate counts only. No post text or URLs are included.",
        "",
        f"- **Total posts:** {stats['total_posts']}",
        "",
        "## Counts by status",
        "| Status | Count |",
        "|---|---:|",
    ]
    if stats["by_status"]:
        for row in stats["by_status"]:
            lines.append(f"| {row['status']} | {row['count']} |")
    else:
        lines.append("| (none) | 0 |")

    lines.extend(
        [
            "",
            "## Counts by platform",
            "| Platform | Count |",
            "|---|---:|",
        ]
    )
    if stats["by_platform"]:
        for row in stats["by_platform"]:
            lines.append(f"| {row['platform']} | {row['count']} |")
    else:
        lines.append("| (none) | 0 |")

    lines.extend(
        [
            "",
            "## Counts by language_detected",
            "| language_detected | Count |",
            "|---|---:|",
        ]
    )
    if stats["by_language"]:
        for row in stats["by_language"]:
            lines.append(f"| {row['language_detected']} | {row['count']} |")
    else:
        lines.append("| (none) | 0 |")

    lines.extend(
        [
            "",
            "## Counts by source",
            "| Source | Access method | Posts |",
            "|---|---|---:|",
        ]
    )
    if stats["by_source"]:
        for row in stats["by_source"]:
            lines.append(
                f"| {row['source_name']} | {row['access_method']} | {row['count']} |"
            )
    else:
        lines.append("| (none) | - | 0 |")

    lines.extend(
        [
            "",
            "## Exclusion reasons",
            "| Exclusion reason | Count |",
            "|---|---:|",
        ]
    )
    if stats["by_exclusion_reason"]:
        for row in stats["by_exclusion_reason"]:
            lines.append(f"| {row['exclusion_reason']} | {row['count']} |")
    else:
        lines.append("| (none) | 0 |")

    lines.extend(
        [
            "",
            f"## Per-account post counts (flag if < {MIN_CLEAN_POSTS_PER_ACCOUNT} clean posts)",
            "| Account | Platform | Total | Clean | Excluded | Raw | Flag |",
            "|---|---|---:|---:|---:|---:|---|",
        ]
    )
    if stats["by_account"]:
        for row in stats["by_account"]:
            flag = (
                f"LOW (<{MIN_CLEAN_POSTS_PER_ACCOUNT} clean)"
                if row["below_min_clean"]
                else "OK"
            )
            lines.append(
                f"| {row['account_name']} | {row['platform']} | {row['total']} | "
                f"{row['clean']} | {row['excluded']} | {row['raw']} | {flag} |"
            )
    else:
        lines.append("| (none) | - | 0 | 0 | 0 | 0 | - |")

    lines.append("")
    return "\n".join(lines)


def write_stats_report(
    db: Session,
    *,
    output_dir: Path | None = None,
    report_date: date | None = None,
) -> Path:
    """Write dataset_stats_<YYYY-MM-DD>.md into output_dir and return its path."""
    day = report_date or date.today()
    target_dir = output_dir or DEFAULT_OUTPUT_DIR
    target_dir.mkdir(parents=True, exist_ok=True)
    out_path = target_dir / f"dataset_stats_{day.isoformat()}.md"

    stats = collect_stats(db)
    markdown = render_stats_markdown(stats, report_date=day)
    out_path.write_text(markdown, encoding="utf-8")
    return out_path


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Write aggregate dataset statistics Markdown report."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=DEFAULT_OUTPUT_DIR,
        help="Directory to write dataset_stats_<YYYY-MM-DD>.md (default: docs/evidence).",
    )
    parser.add_argument(
        "--date",
        type=date.fromisoformat,
        default=None,
        help="Report date in YYYY-MM-DD format (default: today).",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    from app.core.db import SessionLocal

    parser = _build_parser()
    args = parser.parse_args(argv)

    db = SessionLocal()
    try:
        out_path = write_stats_report(
            db, output_dir=args.output_dir, report_date=args.date
        )
    finally:
        db.close()

    print(f"Wrote dataset stats report: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
