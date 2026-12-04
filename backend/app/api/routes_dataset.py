from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi import status as http_status
from sqlalchemy.orm import Session

from app.core.db import get_db
from app.repositories import dataset_repo
from app.repositories.dataset_repo import (
    DatasetPostNotFoundError,
    DuplicateAnnotationError,
)
from app.schemas.dataset import (
    AnnotationCreate,
    AnnotationOut,
    DatasetPostPublicOut,
    DatasetPostStatus,
    DatasetStatsOut,
)

router = APIRouter(prefix="/dataset", tags=["dataset"])


@router.get("/posts", response_model=list[DatasetPostPublicOut])
def list_dataset_posts(
    annotator: str = Query(min_length=2, max_length=30, pattern=r"^[a-z0-9_]{2,30}$"),
    status: DatasetPostStatus = Query(default="clean"),
    limit: int = Query(default=20, ge=1, le=100),
    db: Session = Depends(get_db),
) -> list[DatasetPostPublicOut]:
    """List posts matching status not yet annotated by the given annotator."""
    posts = dataset_repo.list_unlabelled_posts(
        db,
        status=status,
        annotator=annotator,
        limit=limit,
    )
    return [
        DatasetPostPublicOut(
            id=post.id,
            platform=post.platform,
            account_name=post.account_name,
            post_url=post.post_url,
            text=post.text,
            has_media=post.has_media,
            language_detected=post.language_detected,
        )
        for post in posts
    ]


@router.post(
    "/posts/{post_id}/annotations",
    response_model=AnnotationOut,
    status_code=http_status.HTTP_201_CREATED,
)
def create_post_annotation(
    post_id: int,
    payload: AnnotationCreate,
    db: Session = Depends(get_db),
) -> AnnotationOut:
    """Record a human annotation for a dataset post."""
    try:
        annotation = dataset_repo.create_annotation(db, post_id, payload)
    except DatasetPostNotFoundError as exc:
        raise HTTPException(
            status_code=http_status.HTTP_404_NOT_FOUND,
            detail={"code": "not_found", "message": str(exc)},
        ) from exc
    except DuplicateAnnotationError as exc:
        raise HTTPException(
            status_code=http_status.HTTP_409_CONFLICT,
            detail={"code": "already_annotated", "message": str(exc)},
        ) from exc

    return AnnotationOut(
        id=annotation.id,
        dataset_post_id=annotation.dataset_post_id,
        annotator=annotation.annotator,
        language_label=annotation.language_label,
        content_type=annotation.content_type,
        sentiment=annotation.sentiment,
        notes="" if annotation.notes is None else annotation.notes,
        created_at=annotation.created_at,
    )


@router.get("/stats", response_model=DatasetStatsOut)
def get_dataset_stats(db: Session = Depends(get_db)) -> DatasetStatsOut:
    """Return dataset counts by status and annotation progress statistics."""
    stats = dataset_repo.get_dataset_stats(db)
    return DatasetStatsOut(**stats)
