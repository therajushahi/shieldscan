import io
from datetime import datetime, timezone

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from app.models.finding import Finding
from app.models.scan import Scan

_SEVERITY_COLORS = {
    "critical": colors.Color(0.6, 0, 0),
    "high": colors.Color(0.8, 0.2, 0),
    "medium": colors.Color(0.85, 0.55, 0),
    "low": colors.Color(0.2, 0.5, 0.8),
    "info": colors.Color(0.4, 0.4, 0.4),
}

_SCORE_COLORS = [
    (80, colors.Color(0.13, 0.55, 0.13)),  # green
    (60, colors.Color(0.85, 0.55, 0)),      # orange
    (0, colors.Color(0.8, 0.2, 0)),         # red
]


def _score_color(score: float) -> colors.Color:
    for threshold, color in _SCORE_COLORS:
        if score >= threshold:
            return color
    return colors.Color(0.8, 0.2, 0)


def generate_report(scan: Scan, findings: list[Finding]) -> bytes:
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        topMargin=20 * mm,
        bottomMargin=20 * mm,
        leftMargin=20 * mm,
        rightMargin=20 * mm,
    )

    styles = getSampleStyleSheet()
    title_style = ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=22,
        spaceAfter=4 * mm,
        textColor=colors.Color(0.1, 0.1, 0.3),
    )
    heading_style = ParagraphStyle(
        "ReportHeading",
        parent=styles["Heading2"],
        fontSize=14,
        spaceBefore=6 * mm,
        spaceAfter=3 * mm,
        textColor=colors.Color(0.15, 0.15, 0.35),
    )
    body_style = ParagraphStyle(
        "ReportBody",
        parent=styles["Normal"],
        fontSize=10,
        leading=14,
    )
    small_style = ParagraphStyle(
        "Small",
        parent=styles["Normal"],
        fontSize=8,
        textColor=colors.grey,
    )

    elements: list = []

    # Header
    elements.append(Paragraph("ShieldScan Security Report", title_style))
    scan_date = (
        scan.completed_at or scan.created_at or datetime.now(timezone.utc)
    )
    if hasattr(scan_date, "strftime"):
        date_str = scan_date.strftime("%Y-%m-%d %H:%M UTC")
    else:
        date_str = str(scan_date)
    elements.append(
        Paragraph(f"<b>Target:</b> {scan.target_url}", body_style)
    )
    elements.append(Paragraph(f"<b>Scan Date:</b> {date_str}", body_style))
    elements.append(Spacer(1, 4 * mm))

    # Score section
    score = scan.score if scan.score is not None else 0
    score_color = _score_color(score)
    elements.append(Paragraph("Security Score", heading_style))

    score_text = f'<font size="28" color="{score_color.hexval()}">{score:.0f}</font><font size="14" color="#666666"> / 100</font>'
    elements.append(Paragraph(score_text, body_style))
    elements.append(Spacer(1, 2 * mm))

    # Severity breakdown
    severity_counts: dict[str, int] = {}
    for f in findings:
        sev = f.severity.lower()
        severity_counts[sev] = severity_counts.get(sev, 0) + 1

    if severity_counts:
        breakdown_parts = []
        for sev in ["critical", "high", "medium", "low", "info"]:
            count = severity_counts.get(sev, 0)
            if count > 0:
                color = _SEVERITY_COLORS.get(sev, colors.grey)
                breakdown_parts.append(
                    f'<font color="{color.hexval()}">{sev.upper()}: {count}</font>'
                )
        if breakdown_parts:
            elements.append(
                Paragraph(" &nbsp; | &nbsp; ".join(breakdown_parts), body_style)
            )
    elements.append(Spacer(1, 4 * mm))

    # Findings table
    if findings:
        elements.append(Paragraph("Findings", heading_style))

        table_data = [["Severity", "Title", "Category"]]
        for f in sorted(
            findings,
            key=lambda x: ["critical", "high", "medium", "low", "info"].index(
                x.severity.lower()
            )
            if x.severity.lower()
            in ["critical", "high", "medium", "low", "info"]
            else 5,
        ):
            table_data.append([
                f.severity.upper(),
                Paragraph(f.title[:80], body_style),
                f.category,
            ])

        col_widths = [60, 300, 110]
        t = Table(table_data, colWidths=col_widths, repeatRows=1)
        t.setStyle(
            TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), colors.Color(0.15, 0.15, 0.35)),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 9),
                ("ALIGN", (0, 0), (0, -1), "CENTER"),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("GRID", (0, 0), (-1, -1), 0.5, colors.Color(0.8, 0.8, 0.8)),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.Color(0.96, 0.96, 0.98)]),
                ("TOPPADDING", (0, 0), (-1, -1), 4),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
            ])
        )
        elements.append(t)
        elements.append(Spacer(1, 4 * mm))

    # Top recommendations
    critical_findings = [
        f for f in findings if f.severity.lower() in ("critical", "high")
    ]
    if critical_findings:
        elements.append(Paragraph("Top Recommendations", heading_style))
        for f in critical_findings[:3]:
            elements.append(
                Paragraph(
                    f'<b>[{f.severity.upper()}]</b> {f.title}',
                    body_style,
                )
            )
            if f.risk_explanation:
                elements.append(
                    Paragraph(
                        f"<i>{f.risk_explanation}</i>", small_style
                    )
                )
            if f.fix:
                elements.append(
                    Paragraph(
                        f"<b>Fix:</b> {f.fix[:300]}", body_style
                    )
                )
            elements.append(Spacer(1, 2 * mm))

    # Footer
    elements.append(Spacer(1, 10 * mm))
    elements.append(
        Paragraph(
            "Generated by ShieldScan — shieldscan.dev",
            ParagraphStyle(
                "Footer",
                parent=styles["Normal"],
                fontSize=8,
                textColor=colors.grey,
                alignment=1,
            ),
        )
    )

    doc.build(elements)
    return buffer.getvalue()
