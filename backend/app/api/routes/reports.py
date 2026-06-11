from fastapi import APIRouter
from fastapi.responses import Response

from app.schemas.soil import AnalyzeResponse, SoilInput
from app.services.analysis_service import AnalysisService
from app.services.report_service import ReportService

router = APIRouter(tags=["reports"])


@router.post("/reports/generate")
def generate_report(soil: SoilInput) -> Response:
    analysis = AnalysisService().analyze(soil, db=None)
    pdf_bytes = ReportService().generate_pdf(analysis)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="soil-intelligence-report.pdf"'
        },
    )


@router.post("/reports/generate-from-analysis")
def generate_report_from_analysis(analysis: AnalyzeResponse) -> Response:
    pdf_bytes = ReportService().generate_pdf(analysis)
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={
            "Content-Disposition": 'attachment; filename="soil-intelligence-report.pdf"'
        },
    )
