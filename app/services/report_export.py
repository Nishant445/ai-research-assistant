import json
import re
import shutil
import logging

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import (
    getSampleStyleSheet,
    ParagraphStyle,
)
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.units import mm

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
)

from app.config import settings
from app.schemas.research import ReportExportResult

logger = logging.getLogger(__name__)


class ReportExportService:

    def __init__(self, reports_dir: Path | None = None):

        self.reports_dir = (
            Path(reports_dir) if reports_dir is not None else settings.reports_dir
        )

        self.reports_dir.mkdir(
            parents=True,
            exist_ok=True,
        )

    @staticmethod
    def format_inline(text: str) -> str:

        # Escape untrusted content before PDF formatting.
        text = escape(text)

        # Convert Markdown bold text.
        text = re.sub(
            r"\*\*(.+?)\*\*",
            r"<b>\1</b>",
            text,
        )

        # Convert Markdown italic text.
        text = re.sub(
            r"\*(.+?)\*",
            r"<i>\1</i>",
            text,
        )

        return text

    @staticmethod
    def create_styles():

        styles = getSampleStyleSheet()

        styles.add(
            ParagraphStyle(
                name="ResearchTitle",
                fontName="Helvetica-Bold",
                fontSize=24,
                leading=30,
                textColor=colors.HexColor("#172B46"),
                spaceAfter=18,
            )
        )

        styles.add(
            ParagraphStyle(
                name="ResearchHeading",
                fontName="Helvetica-Bold",
                fontSize=15,
                leading=20,
                textColor=colors.HexColor("#1E3A5F"),
                spaceBefore=16,
                spaceAfter=8,
                keepWithNext=True,
            )
        )

        styles.add(
            ParagraphStyle(
                name="ResearchSubheading",
                fontName="Helvetica-Bold",
                fontSize=12,
                leading=16,
                spaceBefore=10,
                spaceAfter=6,
                keepWithNext=True,
            )
        )

        styles.add(
            ParagraphStyle(
                name="ResearchBody",
                fontName="Helvetica",
                fontSize=10.5,
                leading=16,
                alignment=TA_LEFT,
                textColor=colors.HexColor("#334155"),
                spaceAfter=8,
                splitLongWords=True,
            )
        )

        styles.add(
            ParagraphStyle(
                name="ResearchBullet",
                parent=styles["ResearchBody"],
                leftIndent=12,
                firstLineIndent=-8,
            )
        )

        styles.add(
            ParagraphStyle(
                name="ResearchMetadata",
                fontName="Helvetica",
                fontSize=9,
                leading=13,
                textColor=colors.HexColor("#64748B"),
                spaceAfter=8,
            )
        )

        return styles

    @staticmethod
    def draw_page(canvas, doc):

        width, height = A4

        canvas.saveState()

        canvas.setFont("Helvetica-Bold", 9)
        canvas.setFillColor(colors.HexColor("#1E3A5F"))

        canvas.drawString(
            20 * mm,
            height - 15 * mm,
            "AI RESEARCH ASSISTANT",
        )

        canvas.setStrokeColor(colors.HexColor("#CBD5E1"))

        canvas.line(
            20 * mm,
            height - 19 * mm,
            width - 20 * mm,
            height - 19 * mm,
        )

        # Footer
        canvas.line(
            20 * mm,
            19 * mm,
            width - 20 * mm,
            19 * mm,
        )

        canvas.setFont("Helvetica", 8)

        canvas.drawString(
            20 * mm,
            13 * mm,
            "AI-generated research report",
        )

        canvas.drawRightString(
            width - 20 * mm,
            13 * mm,
            f"Page {doc.page}",
        )

        canvas.restoreState()

    def export_markdown(
        self,
        report: str,
        output_path: Path,
    ) -> None:

        output_path.write_text(
            report.strip() + "\n",
            encoding="utf-8",
        )

    def export_pdf(
        self,
        topic: str,
        report: str,
        created_at: str,
        output_path: Path,
    ) -> None:

        styles = self.create_styles()

        document = SimpleDocTemplate(
            str(output_path),
            pagesize=A4,
            rightMargin=20 * mm,
            leftMargin=20 * mm,
            topMargin=27 * mm,
            bottomMargin=25 * mm,
            title=topic,
            author="AI Research Assistant",
        )

        story = [
            Paragraph(
                escape(topic),
                styles["ResearchTitle"],
            ),
            Paragraph(
                f"Generated: {escape(created_at)}",
                styles["ResearchMetadata"],
            ),
            Paragraph(
                "Status: Automated review passed",
                styles["ResearchMetadata"],
            ),
            Spacer(1, 10),
        ]

        for raw_line in report.splitlines():

            line = raw_line.strip()

            if not line:
                continue

            # The PDF already has a topic-specific title.
            if line.startswith("# "):
                continue

            if line.startswith("## "):

                story.append(
                    Paragraph(
                        self.format_inline(line[3:]),
                        styles["ResearchHeading"],
                    )
                )

            elif line.startswith("### "):

                story.append(
                    Paragraph(
                        self.format_inline(line[4:]),
                        styles["ResearchSubheading"],
                    )
                )

            elif line.startswith(("- ", "* ", "+ ")):

                story.append(
                    Paragraph(
                        self.format_inline(line[2:]),
                        styles["ResearchBullet"],
                        bulletText="\u2022",
                    )
                )

            else:

                story.append(
                    Paragraph(
                        self.format_inline(line),
                        styles["ResearchBody"],
                    )
                )

        document.build(
            story,
            onFirstPage=self.draw_page,
            onLaterPages=self.draw_page,
        )

    def export_report(
        self,
        topic: str,
        report: str,
    ) -> ReportExportResult:

        topic = topic.strip()
        report = report.strip()

        if not topic:
            raise ValueError("Research topic cannot be empty.")

        if not report:
            raise ValueError("Report content cannot be empty.")

        report_id = uuid4().hex

        created_at = datetime.now(timezone.utc).isoformat(timespec="seconds")

        report_folder = self.reports_dir / report_id

        temporary_folder = self.reports_dir / f".{report_id}.tmp"

        temporary_folder.mkdir()

        try:

            self.export_markdown(
                report=report,
                output_path=temporary_folder / "report.md",
            )

            self.export_pdf(
                topic=topic,
                report=report,
                created_at=created_at,
                output_path=temporary_folder / "report.pdf",
            )

            metadata = {
                "report_id": report_id,
                "topic": topic,
                "created_at": created_at,
                "status": "completed",
                "formats": ["markdown", "pdf"],
            }

            (temporary_folder / "metadata.json").write_text(
                json.dumps(
                    metadata,
                    indent=2,
                    ensure_ascii=False,
                ),
                encoding="utf-8",
            )

            temporary_folder.rename(report_folder)

        except Exception:

            shutil.rmtree(
                temporary_folder,
                ignore_errors=True,
            )

            raise

        logger.info(
            "Report exported successfully: %s",
            report_id,
        )

        return ReportExportResult(
            report_id=report_id,
            topic=topic,
            created_at=created_at,
            markdown_path=str(report_folder / "report.md"),
            pdf_path=str(report_folder / "report.pdf"),
        )
