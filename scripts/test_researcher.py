import logging

from app.agents.planner import planner_node
from app.agents.researcher import researcher_node
from app.workflows.state import ResearchState

logging.basicConfig(
    level=logging.INFO,
    format="%(levelname)s: %(message)s",
)


def main():

    topic = input("Enter your research topic: ").strip()

    state: ResearchState = {
        "topic": topic,
    }

    print("\nPHASE 1: RESEARCH PLANNING\n")

    state.update(planner_node(state))

    plan = state["plan"]

    for index, task in enumerate(
        plan.tasks,
        start=1,
    ):

        print(f"Task {index}: {task.title}")
        print(f"Query: {task.query}")
        print()

    print("\nPHASE 2: WEB RESEARCH\n")

    state.update(researcher_node(state))

    sources = state["sources"]

    print("\nCOLLECTED RESEARCH SOURCES")
    print("=" * 70)

    for source in sources:

        print(f"[{source.source_id}] {source.title}")

        print(f"URL: {source.url}")
        print(f"Domain: {source.domain}")

        print(f"Relevance: {source.score:.4f}")

        print(f"Quality score: " f"{source.quality_score:.4f}")

        print(f"Matched queries: " f"{len(source.matched_queries)}")

        print(f"Content preview: " f"{source.content[:250]}")

        print("-" * 70)

    print("\nRESEARCH SUMMARY")
    print("=" * 70)

    print(f"Research topic: {topic}")

    print(f"Research tasks: {len(plan.tasks)}")

    print(f"Unique sources: {len(sources)}")

    print(f"Errors: {len(state.get('errors', []))}")

    print(f"Workflow status: {state['status']}")

    for error in state.get("errors", []):

        print(f"Warning: {error}")


if __name__ == "__main__":
    main()
