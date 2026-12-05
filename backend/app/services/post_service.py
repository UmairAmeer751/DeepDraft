from sqlalchemy.orm import Session

from app.repositories.generation_repo import add_revision, get_post, update_post
from app.schemas.generation import PostUpdate
from app.services.format_rules import char_count, normalize_post, run_checks
from app.services.language_detect import detect_language
from app.services.scoring import score_post


class PostNotFound(Exception):
    """Raised when the target generated post does not exist."""


def edit_post(db: Session, post_id: int, update: PostUpdate):
    """Update a generated post, record a revision, and recompute checks and score."""
    post = get_post(db, post_id)
    if post is None:
        raise PostNotFound(f"Post {post_id} not found")

    new_text = update.text if update.text is not None else post.text
    new_tags = (
        update.hashtags if update.hashtags is not None else list(post.hashtags or [])
    )
    text, tags = normalize_post(new_text, new_tags)

    add_revision(db, post.id, post.text, list(post.hashtags or []))

    campaign = post.run.campaign
    brand = campaign.brand
    mode = post.language_mode
    cta = campaign.cta or ""
    detected = detect_language(text)

    checks = run_checks(
        post.platform,
        text,
        tags,
        brand.prohibited_phrases or [],
        cta,
        detected_mode=detected,
        requested_mode=mode,
    )
    score = score_post(
        text,
        tags,
        checks,
        mode,
        detected,
        cta,
        campaign.key_message,
        [ex.text for ex in brand.examples],
    )
    return update_post(
        db,
        post.id,
        text,
        tags,
        char_count(text, tags),
        checks,
        score,
    )
