from unittest.mock import patch

from app.agents.writer import writer_node

from app.agents.reviewer import (
    ReviewerAgent,
    validate_sections,
)

from app.schemas.research import (
    ResearchPlan,
    ResearchSource,
    ReviewResult,
)

from app.services.citation_service import (
    extract_citation_ids,
    validate_citations,
    build_references,
)

from app.services.summarization import prepare_evidence


def sample_sources():

    return [
        ResearchSource(
            source_id=1,
            title="Research Example",
            url="https://example.com/research",
            content="AI detects unusual transactions.",
            score=0.9,
            query="AI fraud detection",
        )
    ]


def sample_plan():

    return ResearchPlan(
        topic="AI in Fintech",
        objective="Analyze AI in financial services.",
        tasks=[],
    )


def sample_report():

    return """
# Research Report

## Executive Summary
AI supports fraud detection [1].

## Key Findings
AI detects unusual transactions [1].

## Detailed Analysis
Transaction monitoring is an application of AI [1].

## Limitations
The supplied evidence is limited.

## Conclusion
AI has applications in fraud detection [1].
"""


def test_extract_citation_ids():

    result = extract_citation_ids("Finding [1]. Another finding [2, 3].")

    assert result == {1, 2, 3}


def test_valid_citations():

    issues = validate_citations(
        "AI detects fraud [1].",
        sample_sources(),
    )

    assert issues == []


def test_invalid_citations():

    issues = validate_citations(
        "AI detects fraud [99].",
        sample_sources(),
    )

    assert any("99" in issue for issue in issues)


def test_missing_citations():

    issues = validate_citations(
        "AI detects fraud.",
        sample_sources(),
    )

    assert len(issues) == 1


def test_build_references():

    result = build_references(
        "AI detects fraud [1].",
        sample_sources(),
    )

    assert "## References" in result
    assert "[1] Research Example" in result
    assert "https://example.com/research" in result


def test_required_sections():

    assert validate_sections(sample_report()) == []


def test_missing_sections():

    issues = validate_sections("## Executive Summary\nAI research.")

    assert any("Conclusion" in issue for issue in issues)


def test_prepare_evidence():

    result = prepare_evidence(
        sample_sources(),
        max_chars_per_source=10,
    )

    assert '"source_id": 1' in result
    assert '"truncated": true' in result
    assert '"content": "AI detects"' in result


@patch("app.agents.reviewer.LLMService")
def test_reviewer_approves_valid_report(mock_llm):

    service = mock_llm.return_value.__enter__.return_value

    service.generate_structured.return_value = ReviewResult(
        approved=True,
        feedback="The report meets the requirements.",
        issues=[],
    )

    result = ReviewerAgent().review_report(
        plan=sample_plan(),
        sources=sample_sources(),
        report=sample_report(),
    )

    assert result.approved is True
    assert result.issues == []


@patch("app.agents.reviewer.LLMService")
def test_reviewer_overrides_invalid_citation(mock_llm):

    service = mock_llm.return_value.__enter__.return_value

    service.generate_structured.return_value = ReviewResult(
        approved=True,
        feedback="Report approved.",
        issues=[],
    )

    invalid_report = sample_report() + "\nClaim [99]."

    result = ReviewerAgent().review_report(
        plan=sample_plan(),
        sources=sample_sources(),
        report=invalid_report,
    )

    assert result.approved is False
    assert any("99" in issue for issue in result.issues)


@patch("app.agents.writer.WriterAgent")
@patch("app.agents.writer.SummarizationService")
def test_writer_node(mock_summary, mock_writer):

    mock_summary.return_value.summarize.return_value = "AI detects fraud [1]."

    mock_writer.return_value.write_report.return_value = sample_report()

    result = writer_node(
        {
            "topic": "AI in Fintech",
            "plan": sample_plan(),
            "sources": sample_sources(),
        }
    )

    assert result["status"] == "written"
    assert result["draft_report"] == sample_report()
    assert result["summarized_evidence"]


@patch("app.agents.writer.WriterAgent")
@patch("app.agents.writer.SummarizationService")
def test_writer_reuses_summary(mock_summary, mock_writer):

    mock_writer.return_value.write_report.return_value = sample_report()

    writer_node(
        {
            "topic": "AI in Fintech",
            "plan": sample_plan(),
            "sources": sample_sources(),
            "summarized_evidence": "Existing summary [1].",
            "draft_report": "Previous draft.",
            "review": ReviewResult(
                approved=False,
                feedback="Improve the analysis.",
                issues=["Missing detail"],
            ),
        }
    )

    mock_summary.assert_not_called()

    arguments = mock_writer.return_value.write_report.call_args.kwargs

    assert "Missing detail" in arguments["feedback"]
    assert arguments["previous_draft"] == "Previous draft."
