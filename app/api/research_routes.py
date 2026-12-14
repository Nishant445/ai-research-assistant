import logging

from typing import Literal

from fastapi import APIRouter, HTTPException
from fastapi.responses import FileResponse

from google.genai.errors import APIError
from pydantic import ValidationError

from app.database.repository import ReportRepository

from app.schemas.research import (
    ResearchRequest,
    ResearchResponse,
    SourceResponse,
    ReportMetadata,
    ReportDetail,
)

from app.workflows.research_graph import (
    run_and_export_research,
)

logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/api/v1",
    tags=["Research"],
)


@router.post(
    "/research",
    response_model=ResearchResponse,
)
def generate_research(request: ResearchRequest):

    topic = request.topic.strip()

    if len(topic) < 5:
        raise HTTPException(
            status_code=422,
            detail="Research topic is too short.",
        )

    try:

        state, exported = run_and_export_research(topic)

    except APIError as exc:

        logger.warning(
            "Gemini API request failed: %s",
            exc.code,
        )

        if exc.code == 429:

            raise HTTPException(
                status_code=429,
                detail=(
                    "AI service quota exceeded. "
                    "Please check the configured API quota."
                ),
            ) from exc

        if exc.code in {500, 502, 503, 504}:

            raise HTTPException(
                status_code=503,
                detail=("The AI service is temporarily unavailable."),
            ) from exc

        raise HTTPException(
            status_code=502,
            detail="The AI provider rejected the request.",
        ) from exc

    except Exception as exc:

        logger.error(
            "Research execution failed: %s",
            type(exc).__name__,
        )

        raise HTTPException(
            status_code=500,
            detail="Research execution failed.",
        ) from exc

    sources = [
        SourceResponse(
            source_id=source.source_id,
            title=source.title,
            url=source.url,
            domain=source.domain,
            relevance_score=source.score,
            quality_score=source.quality_score,
        )
        for source in state["sources"]
    ]

    response = ResearchResponse(
        topic=state["topic"],
        status=state["status"],
        plan=state["plan"],
        sources=sources,
        review=state["review"],
        revision_count=state.get("revision_count", 0),
        warnings=state.get("errors", []),
        report=(state.get("final_report") or state.get("draft_report", "")),
    )

    if exported is not None:

        report_id = exported.report_id

        response.report_id = report_id
        response.created_at = exported.created_at

        response.markdown_download_url = f"/api/v1/reports/{report_id}/download/md"

        response.pdf_download_url = f"/api/v1/reports/{report_id}/download/pdf"

    return response


@router.get(
    "/reports",
    response_model=list[ReportMetadata],
)
def list_reports():

    return ReportRepository().list_reports()


@router.get(
    "/reports/{report_id}",
    response_model=ReportDetail,
)
def get_report(report_id: str):

    repository = ReportRepository()

    try:

        metadata = repository.get_metadata(report_id)

        content = repository.get_content(report_id)

    except FileNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail="Report not found.",
        ) from exc

    except (OSError, ValueError, ValidationError) as exc:

        raise HTTPException(
            status_code=500,
            detail="Unable to read the stored report.",
        ) from exc

    return ReportDetail(
        **metadata.model_dump(),
        content=content,
        markdown_download_url=(f"/api/v1/reports/{report_id}/download/md"),
        pdf_download_url=(f"/api/v1/reports/{report_id}/download/pdf"),
    )


@router.get("/reports/{report_id}/download/{file_format}")
def download_report(
    report_id: str,
    file_format: Literal["md", "pdf"],
):

    repository = ReportRepository()

    try:

        path = repository.get_download_path(
            report_id=report_id,
            file_format=file_format,
        )

    except FileNotFoundError as exc:

        raise HTTPException(
            status_code=404,
            detail="Report file not found.",
        ) from exc

    media_type = "application/pdf" if file_format == "pdf" else "text/markdown"

    return FileResponse(
        path=path,
        media_type=media_type,
        filename=f"research-{report_id}.{file_format}",
    )
