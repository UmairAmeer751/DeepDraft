from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.routes_campaigns import _to_generated_post
from app.core.db import get_db
from app.schemas.generation import GeneratedPost, PostUpdate
from app.services.post_service import PostNotFound, edit_post

router = APIRouter(prefix="/posts", tags=["posts"])


@router.patch("/{post_id}", response_model=GeneratedPost)
def patch_post(
    post_id: int,
    body: PostUpdate,
    db: Session = Depends(get_db),
):
    """Edit a generated post's text and/or hashtags and rescore it."""
    try:
        post = edit_post(db, post_id, body)
    except PostNotFound:
        raise HTTPException(
            status_code=404,
            detail={"code": "not_found", "message": f"Post {post_id} not found"},
        )
    return _to_generated_post(post)
