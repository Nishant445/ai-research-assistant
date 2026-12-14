from unittest.mock import patch

import pytest
from pydantic import ValidationError

from app.agents.planner import PlannerAgent, planner_node
from app.config import settings
from app.schemas.research import ResearchPlan, ResearchTask


def sample_plan():
    return ResearchPlan(
        topic="Artificial Intelligence",
        objective="Analyze AI applications.",
        tasks=[
            ResearchTask(
                title="AI Applications",
                query="Applications of AI",
                objective="Identify practical uses.",
            ),
            ResearchTask(
                title="AI Challenges",
                query="Challenges of AI",
                objective="Identify limitations.",
            ),
        ],
    )


@patch("app.agents.planner.LLMService")
def test_create_plan(mock_llm):
    service = mock_llm.return_value.__enter__.return_value
    service.generate_structured.return_value = sample_plan()

    result = PlannerAgent().create_plan("Artificial Intelligence")

    assert result.topic == "Artificial Intelligence"
    assert len(result.tasks) == 2
    assert result.tasks[0].title == "AI Applications"


@patch("app.agents.planner.LLMService")
def test_duplicate_queries_removed(mock_llm):
    plan = sample_plan()

    plan.tasks.append(
        ResearchTask(
            title="Duplicate Task",
            query="  APPLICATIONS OF AI  ",
            objective="Duplicate research task.",
        )
    )

    service = mock_llm.return_value.__enter__.return_value
    service.generate_structured.return_value = plan

    result = PlannerAgent().create_plan("Artificial Intelligence")

    assert len(result.tasks) == 2


@patch("app.agents.planner.LLMService")
def test_task_limit(mock_llm, monkeypatch):
    monkeypatch.setattr(settings, "max_research_tasks", 1)

    service = mock_llm.return_value.__enter__.return_value
    service.generate_structured.return_value = sample_plan()

    result = PlannerAgent().create_plan("Artificial Intelligence")

    assert len(result.tasks) == 1


def test_empty_topic():
    with pytest.raises(ValidationError):
        PlannerAgent().create_plan("   ")


@patch("app.agents.planner.LLMService")
def test_empty_research_plan(mock_llm):
    service = mock_llm.return_value.__enter__.return_value

    service.generate_structured.return_value = ResearchPlan(
        topic="Artificial Intelligence",
        objective="Analyze AI.",
        tasks=[],
    )

    with pytest.raises(RuntimeError, match="no valid tasks"):
        PlannerAgent().create_plan("Artificial Intelligence")


@patch("app.agents.planner.LLMService")
def test_planner_node(mock_llm):
    service = mock_llm.return_value.__enter__.return_value
    service.generate_structured.return_value = sample_plan()

    result = planner_node({"topic": "Artificial Intelligence"})

    assert result["status"] == "planned"
    assert result["revision_count"] == 0
    assert len(result["plan"].tasks) == 2
