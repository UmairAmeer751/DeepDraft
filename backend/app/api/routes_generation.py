from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.routes_campaigns import _to_generation_run
from app.core.config import settings
from app.core.db import get_db
from app.schemas.generation import GenerateRequest, GenerationRun
from app.services.generation_service import (
    CampaignNotFound,
    GenerationFailed,
    generate_for_campaign,
)
from app.services.llm.base import ProviderError
from app.services.llm.factory import get_provider

router = APIRouter(prefix="/campaigns", tags=["generation"])


def get_llm_provider():
    """Return the configured LLM provider, or a deferred-error stub if unconfigured."""
    try:
        return get_provider()
    except ProviderError as exc:
        error = exc
    except ValueError:
        error = ProviderError(
            "unavailable",
            f"Unknown LLM_PROVIDER '{settings.LLM_PROVIDER}'",
        )

    class _FailingProvider:
        name = settings.LLM_PROVIDER
        model = settings.LLM_MODEL or "unset"

        def generate(self, prompt: str, response_schema: dict | None = None) -> str:
            raise error

    return _FailingProvider()


@router.post("/{campaign_id}/generate", response_model=GenerationRun)
def generate_campaign_posts(
    campaign_id: int,
    body: GenerateRequest | None = None,
    db: Session = Depends(get_db),
    provider=Depends(get_llm_provider),
):
    """Generate and persist platform-specific posts for a campaign."""
    language_mode = body.language_mode if body is not None else None
    try:
        run = generate_for_campaign(db, campaign_id, provider, language_mode=language_mode)
    except CampaignNotFound:
        raise HTTPException(
            status_code=404,
            detail={"code": "not_found", "message": f"Campaign {campaign_id} not found"},
        )
    except GenerationFailed as exc:
        raise HTTPException(
            status_code=502,
            detail={"code": exc.error.code, "message": exc.error.message},
        )
    return _to_generation_run(run)
