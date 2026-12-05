from __future__ import annotations

from sqlalchemy import exists, func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models.dataset import Annotation, DatasetPost
from app.schemas.dataset import AnnotationCreate, DatasetPostStatus


class DatasetPostNotFoundError(Exception):
    """Raised when a target dataset post does not exist."""


class DuplicateAnnotationError(Exception):
    """Raised when an annotator attempts to annotate the same post twice."""


def list_unlabelled_posts(
    db: Session,
    *,
    annotator: str,
    status: DatasetPostStatus = "clean",
    limit: int = 20,
) -> list[DatasetPost]:
    """Return posts matching status not yet annotated by annotator, ordered by id."""
    already_annotated = exists(
        select(Annotation.id).where(
            Annotation.dataset_post_id == DatasetPost.id,
            Annotation.annotator == annotator,
        )
    )
    stmt = (
        select(DatasetPost)
        .where(DatasetPost.status == status, ~already_annotated)
        .order_by(DatasetPost.id.asc())
        .limit(limit)
    )
    return list(db.scalars(stmt).all())


def create_annotation(
    db: Session,
    post_id: int,
    payload: AnnotationCreate,
) -> Annotation:
    """Create and persist an annotation, raising on missing post or duplicate pair."""
    post = db.get(DatasetPost, post_id)
    if post is None:
        raise DatasetPostNotFoundError(f"Dataset post {post_id} not found")

    annotation = Annotation(
        dataset_post_id=post_id,
        annotator=payload.annotator,
        language_label=payload.language_label,
        content_type=payload.content_type,
        sentiment=payload.sentiment,
        notes=payload.notes,
    )
    db.add(annotation)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        orig = getattr(exc, "orig", None)
        sqlstate = getattr(orig, "sqlstate", None) or getattr(orig, "pgcode", None)
        diag = getattr(orig, "diag", None)
        constraint_name = getattr(diag, "constraint_name", None)
        if (
            sqlstate == "23505"
            or constraint_name == "uq_annotations_post_annotator"
            or "uq_annotations_post_annotator" in str(exc)
        ):
            raise DuplicateAnnotationError(
                f"Post {post_id} already annotated by {payload.annotator}"
            ) from exc
        raise

    db.refresh(annotation)
    return annotation


def get_dataset_stats(db: Session) -> dict[str, object]:
    """Compute post status counts and annotation progress metrics."""
    totals_by_status: dict[str, int] = {"raw": 0, "clean": 0, "excluded": 0}
    status_rows = db.execute(
        select(DatasetPost.status, func.count(DatasetPost.id)).group_by(
            DatasetPost.status
        )
    ).all()
    for post_status, count in status_rows:
        totals_by_status[post_status] = int(count)

    total_annotations = int(
        db.scalar(select(func.count(Annotation.id))) or 0
    )

    per_annotator_counts: dict[str, int] = {}
    annotator_rows = db.execute(
        select(Annotation.annotator, func.count(Annotation.id))
        .group_by(Annotation.annotator)
        .order_by(Annotation.annotator.asc())
    ).all()
    for annotator_name, count in annotator_rows:
        per_annotator_counts[annotator_name] = int(count)

    multi_annotated_clean_subq = (
        select(DatasetPost.id)
        .join(Annotation, Annotation.dataset_post_id == DatasetPost.id)
        .where(DatasetPost.status == "clean")
        .group_by(DatasetPost.id)
        .having(func.count(func.distinct(Annotation.annotator)) >= 2)
        .subquery()
    )
    clean_posts_with_two_or_more_annotators = int(
        db.scalar(select(func.count()).select_from(multi_annotated_clean_subq)) or 0
    )

    return {
        "totals_by_status": totals_by_status,
        "total_clean_posts": totals_by_status["clean"],
        "total_annotations": total_annotations,
        "per_annotator_counts": per_annotator_counts,
        "clean_posts_with_two_or_more_annotators": clean_posts_with_two_or_more_annotators,
    }
