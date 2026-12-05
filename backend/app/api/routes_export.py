from __future__ import annotations

from typing import Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response, status
from sqlalchemy.orm import Session

from app.api.routes_campaigns import _to_campaign_out
from app.core.db import get_db
from app.models.generation import GenerationRun
from app.repositories import campaign_repo
from app.services.export_service import (
    build_json,
    build_md,
    build_txt,
    content_type,
    export_filename,
)

router = APIRouter(prefix="/campaigns", tags=["export"])

_BUILDERS = {
    "txt": build_txt,
    "md": build_md,
    "json": build_json,
}


def _not_found(message: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail={"code": "not_found", "message": message},
    )


@router.get("/{campaign_id}/export")
def export_campaign(
    campaign_id: int,
    format: Literal["txt", "md", "json"] = Query(...),
    run_id: int | None = Query(default=None),
    db: Session = Depends(get_db),
) -> Response:
    """Download a campaign's latest (or specified) run in TXT, Markdown, or JSON."""
    campaign = campaign_repo.get_campaign_detail(db, campaign_id, run_id=run_id)
    if campaign is None:
        raise _not_found(f"Campaign {campaign_id} not found")

    selected_run: GenerationRun | None = None
    if run_id is not None:
        selected_run = next((run for run in campaign.generation_runs if run.id == run_id), None)
        if selected_run is None:
            raise _not_found(f"Run {run_id} not found for campaign {campaign_id}")
    else:
        runs_sorted = sorted(campaign.generation_runs, key=lambda run: (run.created_at, run.id))
        selected_run = runs_sorted[-1] if runs_sorted else None

    campaign_payload = _to_campaign_out(campaign, selected_run=selected_run).model_dump(mode="json")
    builder = _BUILDERS[format]
    rendered = builder(
        campaign_payload,
        campaign_payload.get("brand_name"),
        campaign_payload.get("latest_run"),
    )

    return Response(
        content=rendered.encode("utf-8"),
        media_type=content_type(format),
        headers={
            "Content-Disposition": f"attachment; filename={export_filename(campaign_id, format)}"
        },
    )
