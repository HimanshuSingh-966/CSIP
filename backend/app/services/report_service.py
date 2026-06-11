from __future__ import annotations

import io
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from app.schemas.soil import AnalyzeResponse


class ReportService:
    def generate_pdf(self, analysis: AnalyzeResponse) -> bytes:
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "Title",
            parent=styles["Heading1"],
            fontSize=18,
            textColor=colors.HexColor("#166534"),
            spaceAfter=12,
        )
        story: list = []

        story.append(Paragraph("CSIP Report", title_style))
        story.append(
            Paragraph(
                f"Generated: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')}",
                styles["Normal"],
            )
        )
        story.append(Spacer(1, 0.25 * inch))

        soil = analysis.soil_input
        story.append(Paragraph("Soil & Environment Inputs", styles["Heading2"]))
        input_data = [
            ["Parameter", "Value"],
            ["Nitrogen (N)", f"{soil.nitrogen:.1f}"],
            ["Phosphorus (P)", f"{soil.phosphorus:.1f}"],
            ["Potassium (K)", f"{soil.potassium:.1f}"],
            ["pH", f"{soil.ph:.2f}"],
            ["Humidity (%)", f"{soil.humidity:.1f}"],
            ["Temperature (°C)", f"{soil.temperature:.1f}"],
            ["Rainfall (mm)", f"{soil.rainfall:.1f}"],
        ]
        story.append(self._table(input_data))
        story.append(Spacer(1, 0.2 * inch))

        story.append(Paragraph("Soil Health Assessment", styles["Heading2"]))
        health = analysis.soil_health
        story.append(Paragraph(f"<b>Health Score:</b> {health.score}/100", styles["Normal"]))
        story.append(Paragraph(f"<b>Fertility:</b> {health.fertility_analysis.detail}", styles["Normal"]))
        if health.strengths:
            story.append(Paragraph("<b>Strengths:</b>", styles["Normal"]))
            for s in health.strengths[:3]:
                story.append(Paragraph(f"• {s}", styles["Normal"]))
        if health.weaknesses:
            story.append(Paragraph("<b>Weaknesses:</b>", styles["Normal"]))
            for w in health.weaknesses[:3]:
                story.append(Paragraph(f"• {w}", styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))

        story.append(Paragraph("Crop Recommendations", styles["Heading2"]))
        crop_data = [["Crop", "Confidence"]]
        for p in analysis.crop_prediction.predictions:
            crop_data.append([p.crop, f"{p.confidence * 100:.1f}%"])
        story.append(self._table(crop_data))
        story.append(Paragraph(analysis.crop_prediction.explanation, styles["Normal"]))
        story.append(Spacer(1, 0.2 * inch))

        story.append(Paragraph("Fertilizer Recommendations", styles["Heading2"]))
        for rec in analysis.fertilizer.recommendations[:4]:
            story.append(Paragraph(f"<b>{rec.product}</b> ({rec.type})", styles["Normal"]))
            story.append(Paragraph(f"Reason: {rec.reason}", styles["Normal"]))
            story.append(Paragraph(f"Expected: {rec.expected_improvement}", styles["Normal"]))
            story.append(Spacer(1, 0.1 * inch))

        story.append(Paragraph("Crop Rotation Suggestions", styles["Heading2"]))
        rot_data = [["Priority", "Crop", "Rationale"]]
        for s in analysis.crop_rotation.suggestions[:3]:
            rot_data.append([str(s.priority), s.crop, s.rationale[:80] + "..."])
        story.append(self._table(rot_data))

        doc.build(story)
        return buffer.getvalue()

    def _table(self, data: list[list[str]]) -> Table:
        t = Table(data, colWidths=[2.5 * inch, 4 * inch])
        t.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#166534")),
                    ("TEXTCOLOR", (0, 0), (-1, 0), colors.whitesmoke),
                    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 8),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f0fdf4")]),
                ]
            )
        )
        return t
