from unittest.mock import patch

import pytest

from app.agents.researcher import ResearchAgent, researcher_node

from app.schemas.research import (
    ResearchSource,
    ResearchPlan,
    ResearchTask,
)

from app.services.deduplication import (
    remove_duplicates,
    normalize_url,
)

from app.services.source_quality import assess_source


def make_source(
    url="https://example.com/article",
    content="Artificial intelligence detects financial fraud.",
    score=0.9,
):
    return ResearchSource(
        title="Research Article",
        url=url,
        content=content,
        score=score,
        query="AI in Fintech",
    )


def make_plan():
    return ResearchPlan(
        topic="AI in Fintech",
        objective="Study AI applications in finance.",
        tasks=[
            ResearchTask(
                title="Fraud Detection",
                query="AI financial fraud detection",
                objective="Analyze fraud detection.",
            ),
            ResearchTask(
                title="Credit Scoring",
                query="AI credit scoring",
                objective="Analyze credit scoring.",
            ),
        ],
    )


def test_normalize_url():
    result = normalize_url("https://example.com/article?utm_source=test#section")

    assert result == "https://example.com/article"


def test_duplicate_urls_removed():
    sources = [
        make_source(),
        make_source(url="https://example.com/article?utm_medium=email"),
    ]

    assert len(remove_duplicates(sources)) == 1


def test_duplicate_content_removed():
    sources = [
        make_source(url="https://example.com/article1"),
        make_source(url="https://example.com/article2"),
    ]

    assert len(remove_duplicates(sources)) == 1


def test_distinct_content_retained():
    sources = [
        make_source(
            url="https://example.com/article1",
            content="AI detects financial fraud.",
        ),
        make_source(
            url="https://example.com/article2",
            content="Neural networks classify medical images.",
        ),
    ]

    assert len(remove_duplicates(sources)) == 2


def test_empty_sources():
    assert remove_duplicates([]) == []


def test_source_quality():
    government_source = assess_source(make_source(url="https://www.nih.gov/research"))

    presentation_source = assess_source(
        make_source(url="https://slideshare.net/example")
    )

    assert government_source.quality_score > presentation_source.quality_score


@patch("app.agents.researcher.SearchService")
def test_research_agent(mock_search):
    mock_search.return_value.search.side_effect = [
        [
            make_source(
                url="https://example.com/fraud",
                content="Fraud detection uses anomaly detection.",
            )
        ],
        [
            make_source(
                url="https://example.com/credit",
                content="Credit scoring estimates borrower risk.",
            )
        ],
    ]

    sources, errors = ResearchAgent().collect_sources(make_plan())

    assert len(sources) == 2
    assert errors == []
    assert [s.source_id for s in sources] == [1, 2]

    assert mock_search.return_value.search.call_count == 2


@patch("app.agents.researcher.SearchService")
def test_partial_search_failure(mock_search):
    mock_search.return_value.search.side_effect = [
        RuntimeError("Temporary search failure"),
        [make_source()],
    ]

    sources, errors = ResearchAgent().collect_sources(make_plan())

    assert len(sources) == 1
    assert len(errors) == 1


@patch("app.agents.researcher.SearchService")
def test_all_searches_fail(mock_search):
    mock_search.return_value.search.side_effect = RuntimeError("Search unavailable")

    with pytest.raises(RuntimeError, match="any usable sources"):
        ResearchAgent().collect_sources(make_plan())


def test_missing_research_plan():
    with pytest.raises(
        ValueError,
        match="research plan is required",
    ):
        researcher_node({"topic": "AI in Fintech"})
