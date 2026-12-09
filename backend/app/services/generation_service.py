import time
from types import SimpleNamespace
from typing import Literal

from pydantic import BaseModel, Field, ValidationError
from sqlalchemy.orm import Session

from app.repositories.campaign_repo import get_campaign_with_brand
from app.repositories.generation_repo import add_posts, create_run
from app.services.brand_context import PROMPT_VERSION, build_context, render_prompt
from app.services.format_rules import (
    char_count,
    failure_reasons,
    has_hard_failure,
    normalize_post,
    run_checks,
)
from app.services.language_detect import detect_language
from app.services.llm.base import POSTS_RESPONSE_SCHEMA, ProviderError
from app.services.scoring import score_post


class CampaignNotFound(Exception):
    """Raised when the target campaign does not exist."""


class GenerationFailed(Exception):
    """Raised when generation fails and a failed run record has been persisted."""

    def __init__(self, run, error: ProviderError) -> None:
        super().__init__(error.message)
        self.run = run
        self.error = error


class _LLMPost(BaseModel):
    platform: Literal["linkedin", "instagram", "x"]
    text: str
    hashtags: list[str] = Field(default_factory=list)


class _LLMOutput(BaseModel):
    posts: list[_LLMPost]


def _brand_view(brand) -> SimpleNamespace:
    return SimpleNamespace(
        name=brand.name,
        industry=brand.industry,
        audience=brand.audience,
        tone=brand.tone or [],
        guidelines=brand.guidelines or "",
        prohibited_phrases=brand.prohibited_phrases or [],
        example_posts=list(brand.examples),
    )


def _campaign_view(campaign, platforms: list[str] | None = None) -> SimpleNamespace:
    return SimpleNamespace(
        topic=campaign.topic,
        objective=campaign.objective,
        audience=campaign.audience or "",
        key_message=campaign.key_message,
        cta=campaign.cta or "",
        platforms=platforms or campaign.platforms,
        language_mode=campaign.language_mode,
    )


def _call(provider, prompt: str) -> dict[str, _LLMPost]:
    try:
        raw = provider.generate(prompt, POSTS_RESPONSE_SCHEMA)
    except ProviderError:
        raise
    except Exception as exc:
        raise ProviderError(
            "unavailable",
            f"Unexpected provider error: {type(exc).__name__}",
        ) from exc
    try:
        parsed = _LLMOutput.model_validate_json(raw)
    except (ValidationError, ValueError) as exc:
        raise ProviderError(
            "invalid_response",
            "LLM output did not match the expected JSON shape",
        ) from exc

    by_platform: dict[str, _LLMPost] = {}
    for post in parsed.posts:
        if post.platform not in by_platform:
            by_platform[post.platform] = post
    return by_platform


def _persist_failure(
    db: Session,
    campaign_id: int,
    mode: str,
    provider,
    error: ProviderError,
    start: float,
) -> None:
    latency_ms = int((time.perf_counter() - start) * 1000)
    run = create_run(
        db,
        campaign_id=campaign_id,
        language_mode=mode,
        provider=provider.name,
        model=provider.model,
        prompt_version=PROMPT_VERSION,
        status="failed",
        error_code=error.code,
        error_message=error.message,
        latency_ms=latency_ms,
    )
    raise GenerationFailed(run, error)


def generate_for_campaign(
    db: Session,
    campaign_id: int,
    provider,
    language_mode: str | None = None,
):
    """Generate, validate, and persist platform posts for a campaign."""
    campaign = get_campaign_with_brand(db, campaign_id)
    if campaign is None:
        raise CampaignNotFound(f"Campaign {campaign_id} not found")

    mode = language_mode or campaign.language_mode
    brand = campaign.brand
    brand_view = _brand_view(brand)
    prohibited = brand.prohibited_phrases or []
    cta = campaign.cta or ""

    prompt = render_prompt(build_context(brand_view, _campaign_view(campaign), mode))
    start = time.perf_counter()

    try:
        first_results = _call(provider, prompt)
    except ProviderError as err:
        _persist_failure(db, campaign.id, mode, provider, err, start)

    posts_to_save: list[dict] = []
    is_partial = False

    for platform in campaign.platforms:
        candidate = first_results.get(platform)
        checks = []
        text = ""
        hashtags: list[str] = []

        if candidate is not None:
            text, hashtags = normalize_post(candidate.text, candidate.hashtags)
            checks = run_checks(
                platform,
                text,
                hashtags,
                prohibited,
                cta,
                detected_mode=detect_language(text),
                requested_mode=mode,
            )

        if candidate is None or has_hard_failure(checks):
            reasons = failure_reasons(checks) if candidate is not None else ""
            reasons = reasons or "post missing from output"
            retry_prompt = (
                render_prompt(
                    build_context(brand_view, _campaign_view(campaign, [platform]), mode)
                )
                + f"\n\nYour previous {platform} post failed these checks: {reasons}. "
                "Write it again and fix them."
            )
            try:
                retry_results = _call(provider, retry_prompt)
            except ProviderError:
                retry_results = {}

            retry_candidate = retry_results.get(platform)
            if retry_candidate is not None:
                text, hashtags = normalize_post(
                    retry_candidate.text, retry_candidate.hashtags
                )
                checks = run_checks(
                    platform,
                    text,
                    hashtags,
                    prohibited,
                    cta,
                    detected_mode=detect_language(text),
                    requested_mode=mode,
                )
                candidate = retry_candidate

        if candidate is None:
            is_partial = True
            continue

        if has_hard_failure(checks):
            is_partial = True

        posts_to_save.append(
            {
                "platform": platform,
                "language_mode": mode,
                "text": text,
                "hashtags": hashtags,
                "char_count": char_count(text, hashtags),
                "format_checks": checks,
                "score": score_post(
                    text,
                    hashtags,
                    checks,
                    mode,
                    detect_language(text),
                    cta,
                    campaign.key_message,
                    [ex.text for ex in campaign.brand.examples],
                ),
            }
        )

    if not posts_to_save:
        _persist_failure(
            db,
            campaign.id,
            mode,
            provider,
            ProviderError("invalid_response", "No usable posts returned"),
            start,
        )

    latency_ms = int((time.perf_counter() - start) * 1000)
    status = "partial" if is_partial else "success"
    run = create_run(
        db,
        campaign_id=campaign.id,
        language_mode=mode,
        provider=provider.name,
        model=provider.model,
        prompt_version=PROMPT_VERSION,
        status=status,
        latency_ms=latency_ms,
    )
    add_posts(db, run.id, posts_to_save)
    db.refresh(run)
    return run
