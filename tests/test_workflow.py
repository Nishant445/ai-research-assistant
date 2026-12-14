from unittest.mock import patch

import pytest

from app.config import settings

from app.schemas.research import (
    ResearchPlan,
    ResearchSource,
    ReviewResult,
)

from app.workflows.research_graph import (
    build_research_graph,
    route_after_review,
    revision_node,
    finalize_node,
    unapproved_node,
)


def sample_plan():

    return ResearchPlan(
        topic="AI in Finance",
        objective="Research AI in financial services.",
        tasks=[],
    )


def sample_sources():

    return [
        ResearchSource(
            source_id=1,
            title="AI Research",
            url="https://example.com/research",
            content="AI supports fraud detection.",
            score=0.9,
            query="AI in Finance",
        )
    ]


def sample_review(approved=True):

    return ReviewResult(
        approved=approved,
        feedback="Approved" if approved else "Improve report.",
        issues=[] if approved else ["Missing details"],
    )


def test_route_approved():

    state = {
        "review": sample_review(True),
        "revision_count": 0,
    }

    assert route_after_review(state) == "finalize"


def test_route_revision(monkeypatch):

    monkeypatch.setattr(
        settings,
        "max_review_retries",
        2,
    )

    state = {
        "review": sample_review(False),
        "revision_count": 0,
    }

    assert route_after_review(state) == "revise"


def test_route_unapproved(monkeypatch):

    monkeypatch.setattr(
        settings,
        "max_review_retries",
        2,
    )

    state = {
        "review": sample_review(False),
        "revision_count": 2,
    }

    assert route_after_review(state) == "unapproved"


def test_revision_node():

    result = revision_node(
        {
            "revision_count": 1,
        }
    )

    assert result["revision_count"] == 2
    assert result["status"] == "revising"


def test_finalize_node():

    state = {
        "review": sample_review(True),
        "draft_report": "AI detects fraud [1].",
        "sources": sample_sources(),
    }

    result = finalize_node(state)

    assert result["status"] == "completed"
    assert "## References" in result["final_report"]

    assert "https://example.com/research" in result["final_report"]


def test_finalize_rejects_unapproved_report():

    with pytest.raises(ValueError):

        finalize_node(
            {
                "review": sample_review(False),
            }
        )


def test_unapproved_node():

    result = unapproved_node({})

    assert result["status"] == "unapproved"


def execute_mocked_graph(review_results):

    review_iterator = iter(review_results)

    def fake_planner(state):

        return {
            "plan": sample_plan(),
            "revision_count": 0,
            "status": "planned",
        }

    def fake_researcher(state):

        return {
            "sources": sample_sources(),
            "status": "researched",
        }

    def fake_writer(state):

        return {
            "draft_report": "AI detects fraud [1].",
            "summarized_evidence": "AI supports finance.",
            "status": "written",
        }

    def fake_reviewer(state):

        review = next(review_iterator)

        return {
            "review": review,
            "status": ("approved" if review.approved else "revision_required"),
        }

    module = "app.workflows.research_graph"

    with (
        patch(f"{module}.planner_node", fake_planner),
        patch(f"{module}.researcher_node", fake_researcher),
        patch(f"{module}.writer_node", fake_writer),
        patch(f"{module}.reviewer_node", fake_reviewer),
    ):

        graph = build_research_graph()

        return graph.invoke(
            {
                "topic": "AI in Finance",
                "revision_count": 0,
                "errors": [],
            },
            config={"recursion_limit": 30},
        )


def test_complete_workflow():

    result = execute_mocked_graph(
        [
            sample_review(True),
        ]
    )

    assert result["status"] == "completed"
    assert result["revision_count"] == 0
    assert result["review"].approved
    assert "## References" in result["final_report"]


def test_workflow_with_revision(monkeypatch):

    monkeypatch.setattr(
        settings,
        "max_review_retries",
        2,
    )

    result = execute_mocked_graph(
        [
            sample_review(False),
            sample_review(True),
        ]
    )

    assert result["status"] == "completed"
    assert result["revision_count"] == 1
    assert result["review"].approved


def test_workflow_revision_limit(monkeypatch):

    monkeypatch.setattr(
        settings,
        "max_review_retries",
        1,
    )

    result = execute_mocked_graph(
        [
            sample_review(False),
            sample_review(False),
        ]
    )

    assert result["status"] == "unapproved"
    assert result["revision_count"] == 1
    assert not result["review"].approved
    assert not result.get("final_report")
