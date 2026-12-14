import logging
from typing import Literal

from langgraph.graph import StateGraph, START, END

from app.config import settings

from app.agents.planner import planner_node
from app.agents.researcher import researcher_node
from app.agents.writer import writer_node
from app.agents.reviewer import reviewer_node

from app.schemas.research import ResearchRequest
from app.services.citation_service import build_references
from app.workflows.state import ResearchState

from app.services.report_export import ReportExportService
from app.schemas.research import ReportExportResult

logger = logging.getLogger(__name__)


def route_after_review(
    state: ResearchState,
) -> Literal["finalize", "revise", "unapproved"]:

    review = state["review"]

    if review.approved:
        return "finalize"

    if state.get("revision_count", 0) < settings.max_review_retries:
        return "revise"

    return "unapproved"


def revision_node(state: ResearchState) -> dict:

    revision_count = state.get("revision_count", 0) + 1

    logger.info(
        "Starting report revision %d",
        revision_count,
    )

    return {
        "revision_count": revision_count,
        "status": "revising",
    }


def finalize_node(state: ResearchState) -> dict:

    if not state["review"].approved:
        raise ValueError("Cannot finalize an unapproved report.")

    report = state["draft_report"]

    references = build_references(
        report,
        state["sources"],
    )

    final_report = report.strip() + "\n\n" + references.strip()

    logger.info("Research report finalized")

    return {
        "final_report": final_report,
        "status": "completed",
    }


def unapproved_node(state: ResearchState) -> dict:

    logger.warning("Report revision limit reached.")

    return {
        "status": "unapproved",
    }


def build_research_graph():

    workflow = StateGraph(ResearchState)

    # Register workflow nodes.
    workflow.add_node("planner", planner_node)
    workflow.add_node("researcher", researcher_node)
    workflow.add_node("writer", writer_node)
    workflow.add_node("reviewer", reviewer_node)

    workflow.add_node("revise", revision_node)
    workflow.add_node("finalize", finalize_node)
    workflow.add_node("unapproved", unapproved_node)

    # Define the main execution sequence.
    workflow.add_edge(START, "planner")
    workflow.add_edge("planner", "researcher")
    workflow.add_edge("researcher", "writer")
    workflow.add_edge("writer", "reviewer")

    # Route according to the review decision.
    workflow.add_conditional_edges(
        "reviewer",
        route_after_review,
        {
            "finalize": "finalize",
            "revise": "revise",
            "unapproved": "unapproved",
        },
    )

    # Revision loop.
    workflow.add_edge("revise", "writer")

    # Termination points.
    workflow.add_edge("finalize", END)
    workflow.add_edge("unapproved", END)

    return workflow.compile()


research_graph = build_research_graph()


def run_research(topic: str) -> ResearchState:

    request = ResearchRequest(topic=topic.strip())

    initial_state: ResearchState = {
        "topic": request.topic,
        "status": "started",
        "revision_count": 0,
        "errors": [],
    }

    result = research_graph.invoke(
        initial_state,
        config={
            "recursion_limit": (10 + 3 * settings.max_review_retries),
        },
    )

    return result


def run_and_export_research(
    topic: str,
) -> tuple[ResearchState, ReportExportResult | None]:

    result = run_research(topic)

    if result.get("status") != "completed":
        return result, None

    if not result.get("review") or not result["review"].approved:
        return result, None

    export_result = ReportExportService().export_report(
        topic=result["topic"],
        report=result["final_report"],
    )

    return result, export_result
