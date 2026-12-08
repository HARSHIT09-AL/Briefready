
import logging

from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import Response
from pydantic import BaseModel, ConfigDict, Field

from backend.auth import get_current_user
from backend.models.database_models import User
from backend.models.schemas import (
    AnalysisRequest,
    AnalysisResponse,
    ProjectBrief
)
from backend.services.ai_analyzer import analyze_with_ai
from backend.services.brief_generator import generate_project_brief
from backend.services.pdf_generator import generate_brief_pdf


router = APIRouter()
logger = logging.getLogger(__name__)


class BriefRequest(BaseModel):
    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )

    project_title: str = Field(min_length=1, max_length=255)
    client_request: str = Field(min_length=10, max_length=10000)


@router.post("/analyze", response_model=AnalysisResponse)
def analyze(
    data: AnalysisRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        return analyze_with_ai(data.client_request)

    except Exception:
        logger.exception("Requirement analysis failed.")
        raise HTTPException(
            status_code=500,
            detail="Requirement analysis failed. Please try again."
        )


@router.post("/generate-brief", response_model=ProjectBrief)
def generate_brief(
    data: BriefRequest,
    current_user: User = Depends(get_current_user)
):
    try:
        analysis = analyze_with_ai(data.client_request)

        return generate_project_brief(
            project_title=data.project_title,
            original_request=data.client_request,
            analysis=analysis
        )

    except Exception:
        logger.exception("Brief generation failed.")
        raise HTTPException(
            status_code=500,
            detail="Brief generation failed. Please try again."
        )


@router.post("/export-pdf")
def export_pdf(
    data: ProjectBrief,
    current_user: User = Depends(get_current_user)
):
    try:
        pdf_bytes = generate_brief_pdf(data.model_dump())

        return Response(
            content=pdf_bytes,
            media_type="application/pdf",
            headers={
                "Content-Disposition": (
                    'attachment; filename="BriefReady_Project_Brief.pdf"'
                )
            }
        )

    except Exception:
        logger.exception("PDF generation failed.")
        raise HTTPException(
            status_code=500,
            detail="PDF generation failed. Please try again."
        )
