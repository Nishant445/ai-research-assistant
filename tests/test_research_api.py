from unittest.mock import patch

import pytest

from fastapi.testclient import TestClient

from app.main import app
from app.config import settings

from app.schemas.research import (
    ResearchPlan,
    ResearchSource,
    ReviewResult,
    ReportExportResult,
)

from app.services.report_export import ReportExportService

SAMPLE_REPORT = """
# Research Report

## Executive Summary
Synthetic API test report [1].

## Key Findings
Example finding [1].

## Detailed Analysis
Example analysis.

## Limitations
Synthetic test evidence.

## Conclusion
Example conclusion.

## References
[1] Example source — https://example.com
"""


@pytest.fixture
def client(tmp_path, monkeypatch):

    monkeypatch.setattr(
        settings,
        "reports_dir",
        tmp_path,
    )

    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture
def saved_report(tmp_path):

    return ReportExportService(tmp_path).export_report(
        topic="AI in Finance",
        report=SAMPLE_REPORT,
    )


def sample_state(approved=True):

    return {
        "topic": "AI in Finance",
        "status": ("completed" if approved else "unapproved"),
        "plan": ResearchPlan(
            topic="AI in Finance",
            objective="Analyze financial applications.",
            tasks=[],
        ),
        "sources": [
            ResearchSource(
                source_id=1,
                title="Example source",
                url="https://example.com",
                content="Synthetic test evidence.",
                score=0.9,
                query="AI in Finance",
            )
        ],
        "review": ReviewResult(
            approved=approved,
            feedback=("Approved" if approved else "Needs improvement"),
            issues=[] if approved else ["Evidence gap"],
        ),
        "revision_count": 0,
        "final_report": SAMPLE_REPORT if approved else "",
        "draft_report": SAMPLE_REPORT,
        "errors": [],
    }


def test_generate_research(client):

    report_id = "a" * 32

    exported = ReportExportResult(
        report_id=report_id,
        topic="AI in Finance",
        created_at="2026-12-13T00:00:00+00:00",
        markdown_path="reports/example/report.md",
        pdf_path="reports/example/report.pdf",
    )

    with patch(
        "app.api.research_routes.run_and_export_research",
        return_value=(sample_state(), exported),
    ):

        response = client.post(
            "/api/v1/research",
            json={"topic": "AI in Finance"},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "completed"
    assert data["report_id"] == report_id
    assert data["review"]["approved"] is True
    assert data["pdf_download_url"].endswith("/pdf")


def test_unapproved_research(client):

    with patch(
        "app.api.research_routes.run_and_export_research",
        return_value=(sample_state(False), None),
    ):

        response = client.post(
            "/api/v1/research",
            json={"topic": "AI in Finance"},
        )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "unapproved"
    assert data["report_id"] is None
    assert data["pdf_download_url"] is None


def test_invalid_research_topic(client):

    response = client.post(
        "/api/v1/research",
        json={"topic": "AI"},
    )

    assert response.status_code == 422


def test_list_reports(client, saved_report):

    response = client.get("/api/v1/reports")

    assert response.status_code == 200

    assert any(
        report["report_id"] == saved_report.report_id for report in response.json()
    )


def test_get_report(client, saved_report):

    response = client.get(f"/api/v1/reports/{saved_report.report_id}")

    assert response.status_code == 200
    assert "Executive Summary" in response.json()["content"]


def test_report_not_found(client):

    response = client.get("/api/v1/reports/nonexistent")

    assert response.status_code == 404


def test_download_markdown(client, saved_report):

    response = client.get(f"/api/v1/reports/" f"{saved_report.report_id}/download/md")

    assert response.status_code == 200
    assert "Executive Summary" in response.text


def test_download_pdf(client, saved_report):

    response = client.get(f"/api/v1/reports/" f"{saved_report.report_id}/download/pdf")

    assert response.status_code == 200

    assert response.headers["content-type"] == "application/pdf"

    assert response.content.startswith(b"%PDF")


def test_invalid_download_format(client, saved_report):

    response = client.get(f"/api/v1/reports/" f"{saved_report.report_id}/download/exe")

    assert response.status_code == 422


def test_research_failure(client):

    with patch(
        "app.api.research_routes.run_and_export_research",
        side_effect=RuntimeError("Synthetic failure"),
    ):

        response = client.post(
            "/api/v1/research",
            json={"topic": "AI in Finance"},
        )

    assert response.status_code == 500
    assert response.json()["detail"] == ("Research execution failed.")
