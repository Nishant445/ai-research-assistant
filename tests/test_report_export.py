import json

from pathlib import Path
from unittest.mock import patch

import pytest

from app.services.report_export import ReportExportService
from app.workflows.research_graph import run_and_export_research
from app.schemas.research import ReviewResult

SAMPLE_REPORT = """
# Research Report

## Executive Summary
AI research example [1].

## Key Findings
- **Finding:** Example evidence [1].

## Detailed Analysis
Example analysis.

## Limitations
Synthetic test data.

## Conclusion
Example conclusion.

## References
[1] Example — https://example.com
"""


def test_markdown_export(tmp_path):

    service = ReportExportService(tmp_path)

    path = tmp_path / "report.md"

    service.export_markdown(
        SAMPLE_REPORT,
        path,
    )

    assert path.exists()

    assert path.read_text(encoding="utf-8").strip() == SAMPLE_REPORT.strip()


def test_pdf_export(tmp_path):

    service = ReportExportService(tmp_path)

    path = tmp_path / "report.pdf"

    service.export_pdf(
        topic="AI Research",
        report=SAMPLE_REPORT,
        created_at="2026-12-13T00:00:00+00:00",
        output_path=path,
    )

    assert path.exists()
    assert path.stat().st_size > 0
    assert path.read_bytes().startswith(b"%PDF")


def test_complete_export(tmp_path):

    service = ReportExportService(tmp_path)

    result = service.export_report(
        "AI Research",
        SAMPLE_REPORT,
    )

    folder = tmp_path / result.report_id

    assert Path(result.markdown_path).exists()
    assert Path(result.pdf_path).exists()

    metadata = json.loads((folder / "metadata.json").read_text(encoding="utf-8"))

    assert metadata["report_id"] == result.report_id
    assert metadata["topic"] == "AI Research"
    assert metadata["status"] == "completed"


def test_unique_report_ids(tmp_path):

    service = ReportExportService(tmp_path)

    first = service.export_report(
        "AI Research",
        SAMPLE_REPORT,
    )

    second = service.export_report(
        "AI Research",
        SAMPLE_REPORT,
    )

    assert first.report_id != second.report_id
    assert first.pdf_path != second.pdf_path


def test_failed_export_cleanup(tmp_path):

    service = ReportExportService(tmp_path)

    with patch.object(
        service,
        "export_pdf",
        side_effect=RuntimeError("PDF export failed"),
    ):

        with pytest.raises(RuntimeError):

            service.export_report(
                "AI Research",
                SAMPLE_REPORT,
            )

    assert list(tmp_path.iterdir()) == []


def test_unapproved_report_not_exported():

    mocked_result = {
        "topic": "AI Research",
        "status": "unapproved",
        "review": ReviewResult(
            approved=False,
            feedback="Improve the evidence.",
            issues=["Insufficient evidence"],
        ),
    }

    with (
        patch(
            "app.workflows.research_graph.run_research",
            return_value=mocked_result,
        ),
        patch("app.workflows.research_graph.ReportExportService") as mock_export,
    ):

        result, exported = run_and_export_research("AI Research")

    assert result["status"] == "unapproved"
    assert exported is None
    mock_export.assert_not_called()
