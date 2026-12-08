
from io import BytesIO
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    HRFlowable
)

from backend.services.completeness import calculate_completeness


def generate_brief_pdf(brief: dict) -> bytes:
    """Generate a professional PDF from a project brief."""

    buffer = BytesIO()

    document = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=22 * mm,
        bottomMargin=20 * mm,
        title=brief.get("project_title", "Project Brief"),
        author="BriefReady"
    )

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="DocumentTitle",
        parent=styles["Title"],
        fontName="Helvetica-Bold",
        fontSize=23,
        leading=29,
        textColor=colors.HexColor("#17365D"),
        alignment=TA_CENTER,
        spaceAfter=8
    ))

    styles.add(ParagraphStyle(
        name="SectionHeading",
        parent=styles["Heading2"],
        fontName="Helvetica-Bold",
        fontSize=13,
        leading=18,
        textColor=colors.HexColor("#17365D"),
        spaceBefore=14,
        spaceAfter=7
    ))

    styles.add(ParagraphStyle(
        name="BodyTextCustom",
        parent=styles["BodyText"],
        fontName="Helvetica",
        fontSize=9.5,
        leading=15,
        textColor=colors.HexColor("#263445"),
        spaceAfter=6
    ))

    styles.add(ParagraphStyle(
        name="EvidenceText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#64748B"),
        leftIndent=8,
        spaceAfter=5
    ))

    styles.add(ParagraphStyle(
        name="SmallText",
        parent=styles["BodyText"],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor("#64748B")
    ))

    story = []

    def safe_text(value):
        return escape(str(value or ""))

    def add_heading(text):
        story.append(Paragraph(
            safe_text(text),
            styles["SectionHeading"]
        ))

    def add_text(text):
        story.append(Paragraph(
            safe_text(text).replace("\n", "<br/>"),
            styles["BodyTextCustom"]
        ))

    def add_bullet(text):
        story.append(Paragraph(
            "&#8226; " + safe_text(text),
            styles["BodyTextCustom"]
        ))

    def add_requirement(item, status_color):
        text = safe_text(item.get("text", ""))
        evidence = safe_text(item.get("evidence", ""))

        table = Table(
            [[Paragraph(
                f'<font color="{status_color}"><b>{text}</b></font>',
                styles["BodyTextCustom"]
            )]],
            colWidths=[165 * mm]
        )

        table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#F8FAFC")),
            ("BOX", (0, 0), (-1, -1), 0.5, colors.HexColor("#E2E8F0")),
            ("LEFTPADDING", (0, 0), (-1, -1), 9),
            ("RIGHTPADDING", (0, 0), (-1, -1), 9),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
        ]))

        story.append(table)

        story.append(Paragraph(
            f"Evidence: &quot;{evidence}&quot;",
            styles["EvidenceText"]
        ))

    # Document heading
    story.append(Paragraph(
        "BRIEFREADY",
        ParagraphStyle(
            "Brand",
            parent=styles["Normal"],
            fontName="Helvetica-Bold",
            fontSize=11,
            textColor=colors.HexColor("#0F766E"),
            alignment=TA_CENTER,
            spaceAfter=12
        )
    ))

    story.append(Paragraph(
        safe_text(brief.get("project_title", "Project Brief")),
        styles["DocumentTitle"]
    ))

    story.append(Paragraph(
        "PROFESSIONAL PROJECT BRIEF",
        ParagraphStyle(
            "Subtitle",
            parent=styles["Normal"],
            fontSize=9,
            textColor=colors.HexColor("#64748B"),
            alignment=TA_CENTER,
            spaceAfter=15
        )
    ))

    story.append(HRFlowable(
        width="100%",
        thickness=1,
        color=colors.HexColor("#CBD5E1"),
        spaceAfter=12
    ))

    # 1. Completeness summary
    completeness = calculate_completeness(brief)

    add_heading("1. Project Completeness")

    score_text = (
        f'{completeness["score"]}% - {completeness["label"]} '
        f'({completeness["completed"]} of '
        f'{completeness["total"]} checks complete)'
    )
    add_text(score_text)

    score_table = Table(
        [[
            Paragraph(
                f'<b>{completeness["score"]}%</b>',
                ParagraphStyle(
                    "ScoreNumber",
                    parent=styles["BodyTextCustom"],
                    fontSize=20,
                    textColor=colors.HexColor("#17365D"),
                    alignment=TA_CENTER
                )
            )
        ]],
        colWidths=[165 * mm]
    )

    score_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#EFF6FF")),
        ("BOX", (0, 0), (-1, -1), 0.7, colors.HexColor("#BFDBFE")),
        ("TOPPADDING", (0, 0), (-1, -1), 10),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 10),
    ]))
    story.append(score_table)
    story.append(Spacer(1, 5))

    for check in completeness["checks"]:
        status = "Complete" if check["complete"] else "Needs attention"
        add_bullet(f'{check["label"]}: {status}')

    add_text(
        "Scoring method: nine information checks are evaluated equally. "
        "This is a rule-based completeness indicator, not a measure "
        "of project quality or delivery readiness."
    )

    # 2. Project overview
    add_heading("2. Project Overview")
    add_text(brief.get("project_overview", ""))

    # 3. Original request
    add_heading("3. Original Client Request")
    add_text(brief.get("original_request", ""))

    # 4. Confirmed scope
    add_heading("4. Confirmed Project Scope")
    confirmed = brief.get("confirmed_scope", [])

    if confirmed:
        for item in confirmed:
            add_requirement(item, "#15803D")
    else:
        add_text("No confirmed requirements identified.")

    # 5. Unclear requirements and warnings
    add_heading("5. Unclear Requirements and Warnings")
    unclear = brief.get("unclear_requirements", [])

    if unclear:
        for item in unclear:
            add_requirement(item, "#B45309")
    else:
        add_text("No unclear requirements identified.")

    # 6. Missing information
    add_heading("6. Missing Information")
    missing = brief.get("missing_information", [])

    if missing:
        for item in missing:
            add_bullet(item)
    else:
        add_text("No missing information identified.")

    # 7. Clarification questions
    add_heading("7. Questions for the Client")
    questions = brief.get("clarification_questions", [])

    if questions:
        for index, question in enumerate(questions, start=1):
            add_text(f"{index}. {question}")
    else:
        add_text("No clarification questions available.")

    # 8. Timeline
    add_heading("8. Project Timeline")
    add_text(brief.get("timeline", "To be confirmed"))

    # 9. Responsibilities
    add_heading("9. Responsibilities")
    add_text(brief.get("responsibilities", "To be confirmed"))

    # 10. Acceptance criteria
    add_heading("10. Acceptance Criteria")
    criteria = brief.get("acceptance_criteria", [])

    if criteria:
        for criterion in criteria:
            add_bullet(criterion)
    else:
        add_text("To be confirmed with the client.")

    def add_page_footer(canvas, doc):
        canvas.saveState()

        canvas.setStrokeColor(colors.HexColor("#E2E8F0"))
        canvas.line(
            20 * mm,
            15 * mm,
            A4[0] - 20 * mm,
            15 * mm
        )

        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.HexColor("#64748B"))

        canvas.drawString(
            20 * mm,
            10 * mm,
            "Generated with BriefReady"
        )

        canvas.drawRightString(
            A4[0] - 20 * mm,
            10 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()

    document.build(
        story,
        onFirstPage=add_page_footer,
        onLaterPages=add_page_footer
    )

    pdf_bytes = buffer.getvalue()
    buffer.close()

    return pdf_bytes
